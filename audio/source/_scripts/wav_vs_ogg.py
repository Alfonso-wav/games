import sys
sys.path.insert(0, "./audio/source/_scripts")
import numpy as np, soundfile as sf
from seam_measure import decode, measure
w, sr = sf.read("./audio/source/sfx/room_ambience.wav", always_2d=True, dtype="float64")
print("wav sr", sr, "shape", w.shape, "sec", w.shape[0]/sr)
r = measure(w, sr)
print("WAV as loop: last", round(r["last"],5), "first", round(r["first"],5), "jump", round(r["seam_jump"],5), "p99", round(r["diff_p99"],5), "median", round(r["diff_median"],5))
o = decode("./game/assets/audio/sfx/room_ambience.ogg")
# alineacion: busca el offset k donde el OGG coincide con el WAV (mono, bloque de 2048 muestras al inicio del OGG)
wm = w.mean(axis=1); om = o.mean(axis=1)
blk = om[20000:22048]
best = None
for k in range(0, len(wm)-len(blk)):
    if k % 1 == 0 and k > 200000:
        pass
# correlacion normalizada rapida por FFT
from numpy.fft import rfft, irfft
N = len(wm) + len(blk)
c = irfft(rfft(wm, N) * np.conj(rfft(blk, N)), N)[:len(wm)-len(blk)+1]
en = np.sqrt(np.convolve(wm**2, np.ones(len(blk)), 'valid'))
ncc = c / (en * np.linalg.norm(blk) + 1e-12)
k = int(np.argmax(ncc))
print("OGG[20000] matches WAV at", k, "(=", k-20000, "samples offset), ncc", round(float(ncc[k]),4))
print("OGG len", len(om), "WAV len", len(wm), "WAV-OGG", len(wm)-len(om))
