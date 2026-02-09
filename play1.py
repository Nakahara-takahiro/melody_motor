import machine
import time

DIR_PIN = 14
STEP_PIN = 15

dir_pin = machine.Pin(DIR_PIN, machine.Pin.OUT)
step_pin = machine.Pin(STEP_PIN, machine.Pin.OUT)
led = machine.Pin('LED', machine.Pin.OUT)

dir_pin.value(1)

led.value(1)
time.sleep(1)

'''
notes = {
    "do": 262,
    "re": 294,
    "mi": 330,
    "fa": 349,
    "so": 392,
    "la": 440,
    "si": 494,
    "Do": 523
}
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
    "B4": 494,

    # --- C5（1オクターブ上）---
    "C5": 523,
    "D5": 587,
    "E5": 659,
    "F5": 698,
    "G5": 784,
    "A5": 880,
    "B5": 988,

    # --- 休符 ---
    "REST": 0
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


#melody = ["do", "re", "mi", "fa", "so", "la", "si", "Do"]

melody = [
    ("C4", 0.4), ("C4", 0.4), ("C4", 0.4), ("D4", 0.6), ("E4", 0.2), ("D4", 0.4),
    ("E4", 0.4), ("E4", 0.4), ("F4", 0.4), ("G4", 0.8), ("REST", 0.2),
    
    #ファ4 ソ4 ラ4 ミ4 (ミ2) ファ2 ミ4 レ4 レ4 シ4 ド8 休4
    ("F4", 0.4), ("G4", 0.4), ("A4", 0.4), ("E4", 0.6),("F4", 0.2),("E4", 0.4),
    ("D4", 0.4), ("D4", 0.4), ("B3", 0.4),("C4", 0.8),("REST", 0.2),
    
    #レ2 ド2 レ4 ソ4 ド2 レ2 ミ4 ミ4 ファ2 ミ2 ファ4 (ファ2) ラ2 ソ2 ファ2 ミ4 休4
    ("D4", 0.2), ("C4", 0.2), ("D4", 0.4), ("G3", 0.4), ("C4", 0.2), ("D4", 0.2), ("E4", 0.4), ("E4", 0.4),
    ("F4", 0.2), ("E4", 0.2), ("F4", 0.6), ("A4", 0.2), ("G4", 0.2), ("F4", 0.2), ("E4", 0.4), ("REST", 0.2),    
    #ソ4 ソ4 ソ4 ド6 レ2 ミ4 ファ4 ファ4 レ4 ド8
    ("G4", 0.4), ("G4", 0.4), ("G4", 0.4), ("C4", 0.6), ("D4", 0.2), ("E4", 0.4), ("F4", 0.4), ("F4", 0.4),
    ("D4", 0.4), ("C4", 0.8),
]

for i in range(6):
    led.toggle()
    time.sleep(0.2)
    
tempo = 3
for note, dur in melody:
    print(note, dur*tempo)
    play_note(notes[note], dur*tempo)
    led.toggle()

