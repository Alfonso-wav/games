# T-628.7c (v2, reentrante): lee SIEMPRE el original _v1, aplica fundido cruzado tail->head (1,5 s, equal-power),
# ganancia para igualar el RMS del OGG publicado y limitador de pico a -1,2 dBFS (como el master de T-126/T-134).
import sys, subprocess, os
import numpy as np, soundfile as sf
sys.path.insert(0, "./audio/source/_scripts")
from seam_measure import decode

ROOT = "."
V1 = f"{ROOT}/audio/source/sfx/room_ambience_v1.wav"      # original (md5 ee615396...)
SRC = f"{ROOT}/audio/source/sfx/room_ambience.wav"        # WAV corregido
PUB = f"{ROOT}/game/assets/audio/sfx/room_ambience.ogg"   # OGG publicado (antes)
TMP = f"{ROOT}/audio/source/_scripts/_tmp_pre_limit.wav"
SR = 44100
XF = int(round(1.5 * SR))
LIMIT_DB = -1.2

def rms_db(v): return 20*np.log10(np.sqrt(np.mean(v**2))+1e-12)

x, sr = sf.read(V1, always_2d=True, dtype="float64")
N = len(x); L = N - XF
tail, head = x[L:], x[:XF]
t = np.linspace(0, 1, XF)[:, None]
c, s = np.cos(t*np.pi/2), np.sin(t*np.pi/2)
y = x[:L].copy()
y[:XF] = c*tail + s*head

pub = decode(PUB).mean(axis=1)
g = np.sqrt(np.mean(pub**2)) / np.sqrt(np.mean(y.mean(axis=1)**2))
print(f"ganancia RMS publicado: {20*np.log10(g):+.2f} dB")
Lp = len(y)
# relleno de D ceros al final: el limitador de ffmpeg retrasa la salida ~D muestras (attack=3 ms)
sf.write(TMP, np.vstack([y*g, np.zeros((400, y.shape[1]))]), SR, subtype="FLOAT")
lim = 10**(LIMIT_DB/20)
subprocess.run(["ffmpeg","-v","error","-y","-i",TMP,"-af",f"alimiter=limit={lim:.4f}:attack=3:release=60:level=disabled",
                "-c:a","pcm_s24le",SRC], check=True)
os.remove(TMP)
full, _ = sf.read(SRC, always_2d=True, dtype="float64")
# medimos la latencia contra y*g (bloque del cuerpo, sin pico) y recortamos [D : D+L]
ref = (y*g).mean(axis=1); cur = full.mean(axis=1)
blk = ref[200000:204096]
D = max(range(0, 400), key=lambda d: np.dot(blk, cur[200000+d:204096+d]))
print("latencia del limitador (muestras):", D)
w = full[D:D+Lp]
sf.write(SRC, w, SR, subtype="PCM_24")
print("WAV corregido:", len(w), "muestras", round(len(w)/SR,3), "s, pico", round(20*np.log10(np.abs(w).max()),2), "dBFS")
print("RMS WAV corregido vs publicado (mono, dB):", round(rms_db(w.mean(axis=1)) - rms_db(pub), 2))
