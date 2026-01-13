# notes.py
# 音階・周波数定義（C1〜C7）
# A4 = 440Hz, 12平均律

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

notes = {}

def midi_to_freq(note_number):
    return int(round(440 * (2 ** ((note_number - 69) / 12))))

# C1 (MIDI 24) ～ B7 (MIDI 107)
for midi_note in range(24, 108):
    name = NOTE_NAMES[midi_note % 12]
    octave = (midi_note // 12) - 1
    note_name = f"{name}{octave}"

    freq = midi_to_freq(midi_note)
    notes[note_name] = freq

    # フラット表記も追加
    if "#" in name:
        flat_name = NOTE_NAMES[(midi_note - 1) % 12] + str(octave)
        notes[flat_name] = freq

# 休符
notes["REST"] = 0
