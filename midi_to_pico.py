import mido
import tkinter as tk
from tkinter import filedialog
import os

# --- 設定: 音名変換マップ ---
NOTE_NAMES = ["C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B"]

def midi_to_note_str(midi_note):
    if midi_note is None: return "REST"
    octave = (midi_note // 12) - 1
    if not (2 <= octave <= 7): return "REST" # 2-7オクターブ外は休符扱い
    return f"{NOTE_NAMES[midi_note % 12]}{octave}"

def get_duration_key(delta_ticks, ticks_per_beat):
    """
    MIDIのティック数を音楽的表記("4", "8."など)に変換
    """
    ratio = delta_ticks / ticks_per_beat
    # 許容誤差範囲内で最も近い音符を探す
    possible_durs = {
        4.0: "1", 3.0: "2.", 2.0: "2", 1.5: "4.", 1.0: "4",
        0.75: "8.", 0.5: "8", 0.375: "16.", 0.25: "16"
    }
    closest_key = min(possible_durs.keys(), key=lambda x: abs(x - ratio))
    return possible_durs[closest_key]

def convert_midi():
    # 1. ファイル選択
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(title="MIDIファイルを選択", filetypes=[("MIDI files", "*.mid")])
    if not file_path: return

    mid = mido.MidiFile(file_path)
    ticks_per_beat = mid.ticks_per_beat

    # 2. 全トラックのイベントを統合（タイムライン同期のため）
    all_events = []
    for i, track in enumerate(mid.tracks):
        current_tick = 0
        for msg in track:
            current_tick += msg.time
            if msg.type == 'note_on' or msg.type == 'note_off':
                all_events.append({
                    'tick': current_tick,
                    'track': i,
                    'note': msg.note if msg.type == 'note_on' and msg.velocity > 0 else None
                })
    
    # 時間順にソート
    all_events.sort(key=lambda x: x['tick'])

    # 3. タイムスライスごとの状態を記録
    unique_ticks = sorted(list(set([e['tick'] for e in all_events])))
    
    # 2次元配列 [時間スライス][トラック番号] = 現在の音
    max_tracks = len(mid.tracks)
    timeline = []
    
    active_notes = [None] * max_tracks
    
    for i in range(len(unique_ticks)):
        current_tick = unique_ticks[i]
        # この瞬間に更新された音を反映
        events_at_this_tick = [e for e in all_events if e['tick'] == current_tick]
        for e in events_at_this_tick:
            active_notes[e['track']] = e['note']
        
        # 次のイベントまでの時間を計算
        if i < len(unique_ticks) - 1:
            duration_ticks = unique_ticks[i+1] - current_tick
            if duration_ticks > 0:
                duration_key = get_duration_key(duration_ticks, ticks_per_beat)
                # 全音を保存
                all_voices = tuple(midi_to_note_str(n) for n in active_notes)
                timeline.append((all_voices, duration_key))

    # 4. ファイル出力
    output_name = os.path.splitext(os.path.basename(file_path))[0] + "_data.py"
    with open(output_name, "w", encoding="utf-8") as f:
        f.write("# MIDIから変換されたデータ\n")
        f.write("full_orchestra = [\n")
        for voices, dur in timeline:
            f.write(f"    ({voices}, \"{dur}\"),\n")
        f.write("]\n\n")
        
        f.write("# 4音に制限したデータ（上位4トラック分）\n")
        f.write("song1 = [\n")
        for voices, dur in timeline:
            # 5音以上ある場合はカット、足りない場合はRESTで埋める
            v4 = list(voices[:4])
            while len(v4) < 4: v4.append("REST")
            f.write(f"    ({tuple(v4)}, \"{dur}\"),\n")
        f.write("]\n")

    print(f"変換完了: {output_name}")

if __name__ == "__main__":
    convert_midi()