import machine
import time
import math
import melody  # 外部ファイル melody.py をインポート

# --- 1. ハードウェア設定 (ピンアサイン) ---
# (DIR, STEP) のペア
MOTOR_PINS = [
    {"dir": 14, "step": 15}, # モーター1 (GP14, GP15)
    {"dir": 11, "step": 12}, # モーター2 (GP11, GP12)
    {"dir": 3,  "step": 4},  # モーター3 (GP3, GP4)
    {"dir": 0,  "step": 1},  # モーター4 (GP0, GP1)
]

# スイッチ設定: GP16, 入力モード, 内部プルアップ有効
# スイッチをONにするとGNDと繋がり、値は 0 (LOW) になります
switch_pin = machine.Pin(16, machine.Pin.IN, machine.Pin.PULL_UP)

# --- 2. 初期化 ---
motors_step = []
for config in MOTOR_PINS:
    # DIRピンを初期化（出力）
    machine.Pin(config["dir"], machine.Pin.OUT).value(1)
    # STEPピンをPWMとして初期化
    pwm = machine.PWM(machine.Pin(config["step"]))
    pwm.duty_u16(0) # 最初は音を出さない
    motors_step.append(pwm)

led = machine.Pin('LED', machine.Pin.OUT)

# --- 3. 音階周波数データの生成 (オクターブ2-7) ---
def get_notes_map():
    names = ["C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B"]
    res = {"REST": 0}
    for octv in range(2, 8):
        for i, name in enumerate(names):
            # A4=440Hzを基準とした平均律計算
            n = (octv - 4) * 12 + (i - 9)
            res[f"{name}{octv}"] = int(440 * math.pow(2, n/12) + 0.5)
    return res

NOTES = get_notes_map()

# --- 4. 演奏エンジン ---
def play_performance(song_data, bpm=120):
    """
    1曲を最後まで演奏する関数。
    演奏中にスイッチが押されたら中断して次の曲へ行く機能を備える。
    """
    beat_unit = 60 / bpm
    num_physical_motors = len(motors_step)
    
    print("Playing...")
    
    try:
        for voices, dur_key in song_data:
            # 演奏中にスイッチが押されたかチェック（中断用）
            # 0.2秒以上待機してから判定（チャタリング回避）
            if switch_pin.value() == 0:
                print("Interrupted!")
                time.sleep(0.3) # 離すのを待つ
                return True # 中断されたことを知らせる
            
            # 長さの計算
            duration = melody.durations.get(dur_key, 1.0) * beat_unit
            
            # 各モーターへ音を割り当て
            for i in range(num_physical_motors):
                if i < len(voices):
                    note_name = voices[i]
                    freq = NOTES.get(note_name, 0)
                    if freq > 0:
                        motors_step[i].freq(freq)
                        motors_step[i].duty_u16(32768) # 50%
                    else:
                        motors_step[i].duty_u16(0)
                else:
                    motors_step[i].duty_u16(0)
            
            time.sleep(duration)
            
            # 音の区切りを作る
            for m in motors_step: m.duty_u16(0)
            time.sleep(0.01)
            
    finally:
        # 終了時に音を止める
        for m in motors_step: m.duty_u16(0)
        
    return False # 最後まで演奏完了

# --- 5. メインループ ---
current_song_idx = 0
num_songs = len(melody.library)

print("System Ready. Push GP16 Switch to Start!")

while True:
    # 1. スイッチが押される（LOWになる）のを待つ
    if switch_pin.value() == 0:
        time.sleep(0.05) # チャタリング除去
        
        if switch_pin.value() == 0:
            print("Button Pressed! Release to Start.")
            
            # --- 【重要】ボタンが離される(HIGHに戻る)までここで待機する ---
            while switch_pin.value() == 0:
                led.toggle()
                time.sleep(0.05)
            
            print(f"Starting Song Index: {current_song_idx}")
            led.value(1)
            
            # 演奏実行
            interrupted = play_performance(melody.library[current_song_idx], bpm=140)
            
            # 次の曲へインデックスを進める
            current_song_idx = (current_song_idx + 1) % num_songs
            
            led.value(0)
            print("Finished/Interrupted. Standby...")
            time.sleep(0.5)

    # 待機中の生存確認点滅
    led.toggle()
    time.sleep(0.2)