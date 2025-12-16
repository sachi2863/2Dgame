import numpy as np
from scipy.io import wavfile

def create_bgm():
    """3秒の心地よいBGMを生成"""
    sample_rate = 44100
    duration = 3.0
    
    # 時間軸
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # メロディ（ドレミファソラシド）のような音階
    # C4=261.63, D4=293.66, E4=329.63, F4=349.23, G4=392.00, A4=440.00
    notes = [
        (261.63, 0.0, 0.3),   # ド
        (329.63, 0.3, 0.6),   # ミ
        (392.00, 0.6, 0.9),   # ソ
        (523.25, 0.9, 1.2),   # ド（高）
        (392.00, 1.2, 1.5),   # ソ
        (329.63, 1.5, 1.8),   # ミ
        (261.63, 1.8, 2.4),   # ド（長め）
    ]
    
    # 音声データの初期化
    audio = np.zeros_like(t)
    
    # 各音符を追加
    for freq, start_time, end_time in notes:
        mask = (t >= start_time) & (t < end_time)
        note_t = t[mask] - start_time
        note_duration = end_time - start_time
        
        # エンベロープ（音の始まりと終わりを滑らかに）
        envelope = np.ones_like(note_t)
        attack = 0.01
        release = 0.05
        attack_samples = int(attack * sample_rate)
        release_samples = int(release * sample_rate)
        
        if len(note_t) > attack_samples:
            envelope[:attack_samples] = np.linspace(0, 1, attack_samples)
        if len(note_t) > release_samples:
            envelope[-release_samples:] = np.linspace(1, 0, release_samples)
        
        # 音を生成（基本波 + 倍音で豊かな音色）
        wave = (
            0.5 * np.sin(2 * np.pi * freq * note_t) +
            0.2 * np.sin(2 * np.pi * freq * 2 * note_t) +
            0.1 * np.sin(2 * np.pi * freq * 3 * note_t)
        )
        
        audio[mask] += wave * envelope
    
    # ベース音（低音）を追加
    bass_freq = 130.81  # C3
    bass = 0.15 * np.sin(2 * np.pi * bass_freq * t)
    audio += bass
    
    # 音量を正規化
    audio = audio / np.max(np.abs(audio))
    audio = audio * 0.7  # 最大音量を70%に
    
    # フェードアウト
    fade_duration = 0.5
    fade_samples = int(fade_duration * sample_rate)
    audio[-fade_samples:] *= np.linspace(1, 0, fade_samples)
    
    # 16ビット整数に変換
    audio_int16 = np.int16(audio * 32767)
    
    # WAVファイルとして保存
    wavfile.write('bgm.wav', sample_rate, audio_int16)
    print("BGMを生成しました: bgm.wav")

if __name__ == "__main__":
    create_bgm()
