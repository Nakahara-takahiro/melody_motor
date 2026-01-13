from mido import MidiFile

# ===== 設定 =====
INPUT_FILE = "input.mid"
OUTPUT_FILE = "output.py"
BPM = 90

# 四分音符の秒数
quarter_sec = 60 / BPM

# MIDIノート番号 → 音名
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

def midi_note_to_name(note):
    octave = (note // 12) - 1
    name = NOTE_NAMES[note % 12]
    return f"{name}{octave}"

# 秒数 → 音価（最も近いものに丸める）
def duration_to_length(duration):
    candidates = {
        "1": quarter_sec * 4,
        "2": quarter_sec * 2,
        "2.": quarter_sec * 3,
        "4": quarter_sec,
        "4.": quarter_sec * 1.5,
        "8": quarter_sec / 2,
        "8.": quarter_sec * 0.75,
    }
    return min(candidates, key=lambda k: abs(candidates[k] - duration))

# ===== MIDI 読み込み =====
mid = MidiFile(INPUT_FILE)
ticks_per_beat = mid.ticks_per_beat

melodies = []

for track in mid.tracks:
    current_time = 0
    note_on_time = {}
    melody = []

    for msg in track:
        current_time += msg.time

        if msg.type == "note_on" and msg.velocity > 0:
            note_on_time[msg.note] = current_time

        elif msg.type in ("note_off", "note_on") and msg.note in note_on_time:
            start = note_on_time.pop(msg.note)
            duration_ticks = current_time - start
            duration_sec = (duration_ticks / ticks_per_beat) * quarter_sec

            note_name = midi_note_to_name(msg.note)
            length = duration_to_length(duration_sec)

            melody.append((note_name, length))

    if melody:
        melodies.append(melody)

# ===== Pythonコードとして書き出し =====
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write("# Auto-generated from MIDI\n\n")

    for i, melody in enumerate(melodies):
        f.write(f"melody_{i+1} = [\n")
        for note, length in melody:
            f.write(f'    ("{note}", "{length}"),\n')
        f.write("]\n\n")

print("output.py を生成しました")
