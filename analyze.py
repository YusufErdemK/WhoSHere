import sys
import numpy as np
import scipy.io.wavfile as wav
import scipy.signal as signal
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

SWEEP_FILE = "sweeps/sweep_sync.wav"
if len(sys.argv) < 2:
    print("Kullanım: python3 analyze.py <kayıt_dosyası>")
    sys.exit(1)
RECORDED_FILE = sys.argv[1]

print("Dosyalar yükleniyor...")
sr_sweep, sweep_raw = wav.read(SWEEP_FILE)
sr_rec, rec_raw = wav.read(RECORDED_FILE)

def to_mono(data):
    if data.ndim > 1:
        return data.mean(axis=1)
    return data.astype(np.float64)

sweep_full = to_mono(sweep_raw).astype(np.float64)
recorded = to_mono(rec_raw).astype(np.float64)

sweep_full /= np.max(np.abs(sweep_full))
recorded /= np.max(np.abs(recorded))

if sr_sweep != sr_rec:
    from scipy.signal import resample
    recorded = resample(recorded, int(len(recorded) * sr_sweep / sr_rec))
    print(f"Kayıt {sr_sweep}Hz'e dönüştürüldü")

SR = sr_sweep

print("Bip sesi aranıyor...")
b, a = signal.butter(4, [900/(SR/2), 1100/(SR/2)], btype='band')
bip_filtered_sweep = signal.filtfilt(b, a, sweep_full)
bip_filtered_rec = signal.filtfilt(b, a, recorded)

env_sweep = np.abs(signal.hilbert(bip_filtered_sweep))
env_rec = np.abs(signal.hilbert(bip_filtered_rec))

thresh_sweep = np.max(env_sweep) * 0.3
thresh_rec = np.max(env_rec) * 0.3

bip_start_sweep = np.where(env_sweep > thresh_sweep)[0][0]
bip_start_rec = np.where(env_rec > thresh_rec)[0][0]

print(f"Sweep'te bip başlangıcı: {bip_start_sweep/SR*1000:.1f}ms")
print(f"Kayıtta bip başlangıcı: {bip_start_rec/SR*1000:.1f}ms")

sweep_start_in_file = bip_start_sweep + int(SR * 0.42)
sweep = sweep_full[sweep_start_in_file:]
rec_sweep_start = bip_start_rec + int(SR * 0.42)
recorded_aligned = recorded[rec_sweep_start:]

min_len = min(len(sweep), len(recorded_aligned))
sweep = sweep[:min_len]
recorded_aligned = recorded_aligned[:min_len]
print(f"Hizalanmış uzunluk: {min_len/SR:.2f}s")

print("Room Impulse Response hesaplanıyor...")
noise_floor = 1e-6
sweep_fft = np.fft.rfft(sweep, n=min_len)
rec_fft = np.fft.rfft(recorded_aligned, n=min_len)
rir = np.fft.irfft(rec_fft * np.conj(sweep_fft) / (np.abs(sweep_fft)**2 + noise_floor))

rir_short = rir[:SR]
t = np.linspace(0, 1, SR)

rir_sq = rir_short ** 2
schroeder = np.cumsum(rir_sq[::-1])[::-1]
schroeder_db = 10 * np.log10(schroeder / np.max(schroeder) + 1e-10)

try:
    idx_5  = np.where(schroeder_db <= -5)[0][0]
    idx_35 = np.where(schroeder_db <= -35)[0][0]
    rt30 = (idx_35 - idx_5) / SR
    rt60 = rt30 * 2
    print(f"RT60: {rt60:.3f}s")
except:
    rt60 = None
    print("RT60 hesaplanamadi")

rir_abs = np.abs(rir_short)
search_start = int(SR * 0.005)
peak_idx = np.argmax(rir_abs[search_start:search_start + int(SR*0.1)]) + search_start
delay_ms = peak_idx / SR * 1000
c = 343
distance = (delay_ms / 1000) * c
print(f"İlk yansıma: {delay_ms:.1f}ms → {distance:.2f}m")

fig = plt.figure(figsize=(14, 10), facecolor='#0a0a0f')
gs = gridspec.GridSpec(3, 2, figure=fig, hspace=0.45, wspace=0.35)

def style_ax(ax, title):
    ax.set_facecolor('#12121a')
    ax.tick_params(colors='#4a4a6a', labelsize=8)
    ax.spines[:].set_color('#2a2a3a')
    ax.set_title(title, color='#e8e8f0', fontsize=10, pad=8, fontweight='bold')
    ax.yaxis.label.set_color('#4a4a6a')
    ax.xaxis.label.set_color('#4a4a6a')

ax1 = fig.add_subplot(gs[0, 0])
ax1.plot(np.linspace(0, len(sweep)/SR, len(sweep)), sweep, color='#00ffcc', linewidth=0.5, alpha=0.8)
style_ax(ax1, 'Sweep Sinyali (Hizalanmış)')
ax1.set_xlabel('Zaman (s)')
ax1.set_ylabel('Amplitüd')

ax2 = fig.add_subplot(gs[0, 1])
ax2.plot(np.linspace(0, len(recorded_aligned)/SR, len(recorded_aligned)), recorded_aligned, color='#ff3366', linewidth=0.5, alpha=0.8)
style_ax(ax2, 'Kaydedilen Sinyal (Hizalanmış)')
ax2.set_xlabel('Zaman (s)')

ax3 = fig.add_subplot(gs[1, :])
ax3.plot(t * 1000, rir_short, color='#00ffcc', linewidth=0.8, alpha=0.9)
ax3.axvline(delay_ms, color='#ff3366', linewidth=1.5, linestyle='--', label=f'İlk yansıma: {delay_ms:.1f}ms ({distance:.2f}m)')
ax3.axvline(0, color='#ffcc00', linewidth=1, linestyle=':', label='Direkt ses')
style_ax(ax3, 'Room Impulse Response')
ax3.set_xlabel('Zaman (ms)')
ax3.set_ylabel('Amplitüd')
ax3.legend(facecolor='#12121a', labelcolor='#e8e8f0', fontsize=8)

ax4 = fig.add_subplot(gs[2, 0])
ax4.plot(t * 1000, schroeder_db, color='#ffcc00', linewidth=1.2)
if rt60:
    ax4.axhline(-60, color='#ff3366', linewidth=1, linestyle='--', label=f'RT60 = {rt60:.3f}s')
style_ax(ax4, 'Schroeder Eğrisi (RT60)')
ax4.set_xlabel('Zaman (ms)')
ax4.set_ylabel('dB')
ax4.set_ylim(-80, 5)
ax4.legend(facecolor='#12121a', labelcolor='#e8e8f0', fontsize=8)

ax5 = fig.add_subplot(gs[2, 1])
freqs = np.fft.rfftfreq(len(rir_short), 1/SR)
rir_spectrum = np.abs(np.fft.rfft(rir_short))
rir_spectrum_db = 20 * np.log10(rir_spectrum / np.max(rir_spectrum) + 1e-10)
ax5.semilogx(freqs[1:], rir_spectrum_db[1:], color='#0088ff', linewidth=1)
ax5.set_xlim(50, SR//2)
ax5.set_ylim(-60, 5)
style_ax(ax5, 'Frekans Tepkisi')
ax5.set_xlabel('Frekans (Hz)')
ax5.set_ylabel('dB')

fig.suptitle('Akustik Oda Analizi', color='#00ffcc', fontsize=16, fontweight='bold', y=0.98)
rt60_str = f"{rt60:.3f}s" if rt60 else "?"
info_text = f"RT60: {rt60_str}  |  İlk yansima: {delay_ms:.1f}ms  |  Tahmini mesafe: {distance:.2f}m"
fig.text(0.5, 0.01, info_text, ha='center', color='#4a4a6a', fontsize=9)

plt.savefig('oda_analizi.png', dpi=150, bbox_inches='tight', facecolor='#0a0a0f')
print("\nGrafik 'oda_analizi.png' kaydedildi!")
plt.show()