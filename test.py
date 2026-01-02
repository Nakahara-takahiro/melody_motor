import machine
import time

# ピン設定
DIR_PIN = 19
STEP_PIN = 18

dir_pin = machine.Pin(DIR_PIN, machine.Pin.OUT)
step_pin = machine.Pin(STEP_PIN, machine.Pin.OUT)

# 音階と周波数の対応 (Hz)
# A4=440Hzを基準とした中央ハ（C4）からの周波数
notes = {
    "do": 261.63,
    "re": 293.66,
    "mi": 329.63,
    "fa": 349.23,
    "so": 392.00,
    "la": 440.00,
    "si": 493.88,
    "Do": 523.25
}

def play_note(frequency, duration):
    # ステッピングモーターを特定の周波数で駆動
    # 周期 (秒) = 1 / 周波数
    # パルス間隔 (秒) = 周期 / 2
    if frequency == 0:
        time.sleep(duration)
        return

    interval = (1 / frequency) / 2
    steps = int(duration / (interval * 2)) # 再生時間内のステップ数

    for _ in range(steps):
        step_pin.value(1)
        time.sleep(interval)
        step_pin.value(0)
        time.sleep(interval)

# ドレミファソラシドを演奏
melody = ["do", "re", "mi", "fa", "so", "la", "si", "Do"]
for note_name in melody:
    frequency = notes[note_name]
    print(f"Playing {note_name} at {frequency} Hz")
    play_note(frequency, 0.5) # 各音符を0.5秒間再生

