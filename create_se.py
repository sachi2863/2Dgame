import numpy as np
from scipy.io import wavfile

def create_scream_se():
    """「ギャー」という感じの1秒の効果音を生成"""
    sample_rate = 44100
    duration = 1.0
    
    # 時間軸
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # 周波数スイープ（高音から低音へ急降下）
    start_freq = 1200  # 高音
    end_freq = 400     # 低音
    freq_sweep = start_freq * np.exp(t * np.log(end_freq / start_freq) / duration)
    
    # 基本波形（サイン波とノイズを混ぜる）
    audio = np.sin(2 * np.pi * freq_sweep * t)
    
    # 倍音を追加（不協和音で叫び声らしく）
    audio += 0.5 * np.sin(2 * np.pi * freq_sweep * 1.8 * t)
    audio += 0.3 * np.sin(2 * np.pi * freq_sweep * 2.5 * t)
    
    # ノイズを追加（ざらつき感）
    noise = np.random.normal(0, 0.1, len(t))
    audio += noise
    
    # エンベロープ（急激に始まって急に終わる）
    envelope = np.ones_like(t)
    
    # アタック（最初の0.05秒で急上昇）
    attack_samples = int(0.05 * sample_rate)
    envelope[:attack_samples] = np.linspace(0, 1, attack_samples) ** 2
    
    # リリース（最後の0.2秒で減衰）
    release_samples = int(0.2 * sample_rate)
    envelope[-release_samples:] = np.linspace(1, 0, release_samples) ** 2
    
    # ビブラート効果（震え）
    vibrato = 1 + 0.1 * np.sin(2 * np.pi * 8 * t)
    
    audio = audio * envelope * vibrato
    
    # 音量を正規化
    audio = audio / np.max(np.abs(audio))
    audio = audio * 0.8  # 最大音量を80%に
    
    # 16ビット整数に変換
    audio_int16 = np.int16(audio * 32767)
    
    # WAVファイルとして保存
    wavfile.write('scream.wav', sample_rate, audio_int16)
    print("効果音を生成しました: scream.wav")

if __name__ == "__main__":
    create_scream_se()
