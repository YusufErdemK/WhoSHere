import numpy as np
import sounddevice as sd
import scipy.io.wavfile as wav

# Ayarlar
SR = 44100
DURATION = 10      
F_START = 200       
F_END = 4000        
OUTPUT_FILE = "sweeps/sweep_sync.wav"

def generate_bip(duration=0.3, freq=1000, sr=44100):
    t = np.linspace(0, duration, int(sr * duration))
    bip = np.sin(2 * np.pi * freq * t)
    # Fade in/out
    fade = int(sr * 0.01)
    bip[:fade] *= np.linspace(0, 1, fade)
    bip[-fade:] *= np.linspace(1, 0, fade)
    return bip.astype(np.float32)

def generate_sweep(duration, f_start, f_end, sr):
    t = np.linspace(0, duration, int(sr * duration))
    sweep = np.sin(2 * np.pi * f_start * duration / np.log(f_end/f_start) *
                   (np.exp(t / duration * np.log(f_end/f_start)) - 1))
    fade = int(sr * 0.05)
    sweep[:fade] *= np.linspace(0, 1, fade)
    sweep[-fade:] *= np.linspace(1, 0, fade)
    return sweep.astype(np.float32)

import os
os.makedirs("sweeps", exist_ok=True)
bip = generate_bip(duration=0.3, freq=1000, sr=SR)
sweep = generate_sweep(DURATION, F_START, F_END, SR)

combined = np.concatenate([silence, bip, silence, sweep])

wav.write(OUTPUT_FILE, SR, (combined * 32767).astype(np.int16))
print(f"'{OUTPUT_FILE}' kaydedildi")
print(f"Sweep: {F_START}Hz → {F_END}Hz, {DURATION}s")
print("Tablette kaydı başlat, sonra Enter'a bas...")
input()

print("Çalıyor! (bip → sweep)")
sd.play(combined, samplerate=SR)
sd.wait()
print("Bitti! Tablette kaydı durdur ve dosyayı laptop'a at.")
