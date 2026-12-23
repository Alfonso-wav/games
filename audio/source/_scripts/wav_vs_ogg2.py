import sys
sys.path.insert(0, "./audio/source/_scripts")
import numpy as np, soundfile as sf
from seam_measure import decode
w, sr = sf.read("./audio/source/sfx/room_ambience.wav", always_2d=True, dtype="float64")
o = decode("./game/assets/audio/sfx/room_ambience.ogg")
wm = w.mean(axis=1); om = o.mean(axis=1)
for start in (100000, 500000, 900000, 1030000):
    blk = om[start:start+4096]
    lo = max(0, start-30000); hi = min(len(wm), start+30000)
    seg = wm[lo:hi]
    # ventana deslizante normalizada
    best = (-1, 0)
    from numpy.lib.stride_tricks import sliding_window_view
    W = sliding_window_view(seg, len(blk))
    num = W @ blk
    den = np.sqrt((W**2).sum(1)) * np.linalg.norm(blk) + 1e-12
    ncc = num/den
    k = int(np.argmax(ncc))
    print(f"OGG[{start}] -> WAV[{lo+k}] offset {lo+k-start}, ncc {ncc[k]:.4f}, gain OGG/WAV {np.dot(blk,W[k])/np.dot(W[k],W[k]):.3f}")
