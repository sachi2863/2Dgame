import numpy as np
from scipy.io import wavfile

def create_return_se():
    """スタート画面に戻るときの効果音を生成"""
    sample_rate = 44100
    duration = 0.6
    
    # 時間軸
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # 下降する音（シューッという感じ）
    start_freq = 800
    end_freq = 200
    freq_sweep = start_freq * np.exp(t * np.log(end_freq / start_freq) / duration)
    
    # サイン波
    audio = np.sin(2 * np.pi * freq_sweep * t)
    
    # 少しノイズを追加
    noise = np.random.normal(0, 0.05, len(t))
    audio += noise
    
    # エンベロープ（滑らかにフェードアウト）
    envelope = np.exp(-3 * t / duration)
    audio = audio * envelope
    
    # 音量を正規化
    audio = audio / np.max(np.abs(audio))
    audio = audio * 0.5
    
    # 16ビット整数に変換
    audio_int16 = np.int16(audio * 32767)
    
    # WAVファイルとして保存
    wavfile.write('return.wav', sample_rate, audio_int16)
    print("効果音を生成しました: return.wav")

if __name__ == "__main__":
    create_return_se()
