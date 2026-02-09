import machine
import time
import math

# --- 設定: モーターごとの(DIR, STEP)ピン配置 ---
MOTOR_CONFIGS = [
    {"dir": 14, "step": 15}, # モーター1
    {"dir": 11, "step": 12}, # モーター2
    {"dir": 3,  "step": 4},  # モーター3
    {"dir": 0,  "step": 1},  # モーター4
]

# --- 音階データの自動生成 (オクターブ2～7) ---
def generate_notes():
    names = ["C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B"]
    notes_dict = {}
    for octave in range(2, 8):
        for i, name in enumerate(names):
            # A4 (オクターブ4のA) を 440Hz とした計算
            # A4からの半音ステップ数 n を求める
            n = (octave - 4) * 12 + (i - 9)
            freq = int(440 * math.pow(2, n / 12) + 0.5)
            notes_dict[f"{name}{octave}"] = freq
    notes_dict["REST"] = 0
    return notes_dict

notes = generate_notes()

# --- 初期化 ---
motors_step = []
motors_dir = []

for config in MOTOR_CONFIGS:
    d_pin = machine.Pin(config["dir"], machine.Pin.OUT)
    d_pin.value(1)
    motors_dir.append(d_pin)
    
    s_pwm = machine.PWM(machine.Pin(config["step"]))
    s_pwm.duty_u16(0)
    motors_step.append(s_pwm)

led = machine.Pin('LED', machine.Pin.OUT)

def play_chord(note_list, duration):
    """
    4つの音を同時に鳴らす
    note_list: ["C4", "E4", "G4", "REST"] 等。シャープは "Cs4" のように表記。
    """
    for i in range(len(MOTOR_CONFIGS)):
        note_name = note_list[i]
        freq = notes.get(note_name, 0)
        
        if freq > 0:
            motors_step[i].freq(freq)
            motors_step[i].duty_u16(32768) # 50%パルス
        else:
            motors_step[i].duty_u16(0)
            
    time.sleep(duration)

# --- 楽曲データ例 (半音を含む4和音) ---
# (M1, M2, M3, M4, 長さ)
# 試しにジャジーな響きや半音階を入れてみてください。
melody = [
    ("C4", "E4", "G4", "C3", 0.5),   # C Major
    ("Cs4", "F4", "Gs4", "Cs3", 0.5), # Cs Major (半音上げ)
    ("D4", "Fs4", "A4", "D3", 0.5),   # D Major
    ("REST", "REST", "REST", "REST", 0.2),
]

# --- 実行 ---
for _ in range(6):
    led.toggle()
    time.sleep(0.1)

try:
    tempo = 1.0
    for n1, n2, n3, n4, dur in melody:
        play_chord([n1, n2, n3, n4], dur * tempo)
        led.toggle()
finally:
    for pwm in motors_step:
        pwm.duty_u16(0)
    led.value(0)