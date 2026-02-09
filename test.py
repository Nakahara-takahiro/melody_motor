import machine
import time
from notes import notes
import melody_test

DIR_PIN = 18
STEP_PIN = 19

dir_pin = machine.Pin(DIR_PIN, machine.Pin.OUT)
step_pin = machine.Pin(STEP_PIN, machine.Pin.OUT)

dir_pin.value(1)
'''
notes = {
    # --- C3（1オクターブ下）---
    "C3": 131,
    "D3": 147,
    "E3": 165,
    "F3": 175,
    "G3": 196,
    "A3": 220,
    "B3": 247,

    # --- C4（基準）---
    "C4": 262,
    "D4": 294,
    "E4": 330,
    "F4": 349,
    "G4": 392,
    "A4": 440,
    "A#4": 466, "Bb4": 466,
    "B4": 494,

    # --- C5（1オクターブ上）---
    "C5": 523,
    "D5": 587,
    "E5": 659,
    "F5": 698,
    "G5": 784,
    "A5": 880,
    "A#5": 932, "Bb5": 932,
    "B5": 988,

    # --- 休符 ---
    "REST": 0
}
'''

BPM = 90
quarter = 60 / BPM

note_len = {
    "1": quarter * 4,        # 全音符
    "2": quarter * 2,        # 二分音符
    "4": quarter,            # 四分音符
    "8": quarter / 2,        # 八分音符

    # --- 付点音符 ---
    "4.": quarter * 1.5,     # 付点四分
    "8.": quarter * 0.75,    # 付点八分
    "2.": quarter * 3,       # 付点二分
}

def play_note(freq, duration):
    if freq == 0:
        # 休符：そのまま待つ
        time.sleep(duration)
        return

    period_us = int(1_000_000 / freq)
    half_us = period_us // 2
    steps = int((duration * 1_000_000) / period_us)

    for _ in range(steps):
        step_pin.value(1)
        time.sleep_us(5)          # STEP HIGH 幅
        step_pin.value(0)
        time.sleep_us(half_us)

for note, length in melody_test.melody:
    print(note, length)
    play_note(notes[note], note_len[length])

