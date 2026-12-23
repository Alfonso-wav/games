import sys
import numpy as np, soundfile as sf
for p in sys.argv[1:]:
    x, sr = sf.read(p, always_2d=True, dtype="float64")
    m = x.mean(axis=1)
    print(p.split('/')[-1], "peak dBFS", round(20*np.log10(np.abs(x).max()),2), "rms mono", round(20*np.log10(np.sqrt(np.mean(m**2))),2), "sec", round(len(x)/sr,3))
