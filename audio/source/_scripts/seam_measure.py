# Mide la costura de un bucle: salto entre ultima y primera muestra vs saltos normales, y RMS 50 ms a cada lado.
import sys, subprocess, numpy as np
def decode(path):
    raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-f","f32le","-acodec","pcm_f32le","-ac","2","-ar","44100","-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw,dtype="<f4").reshape(-1,2).astype(np.float64)
def measure(x, sr=44100):
    m = x.mean(axis=1)  # mono para la costura
    d = np.abs(np.diff(m))
    jump = abs(m[0]-m[-1])
    w = int(0.05*sr)
    rms_end = np.sqrt(np.mean(m[-w:]**2)); rms_start = np.sqrt(np.mean(m[:w]**2))
    db = lambda v: 20*np.log10(max(v,1e-12))
    return {
        "n": len(m), "sec": len(m)/sr,
        "last": m[-1], "first": m[0],
        "seam_jump": jump, "seam_jump_dbfs": db(jump),
        "diff_median": float(np.median(d)), "diff_p99": float(np.percentile(d,99)), "diff_max_excl_seam": float(d.max()),
        "rms50_end_db": db(rms_end), "rms50_start_db": db(rms_start),
        "rms_delta_db": db(rms_end)-db(rms_start),
        "peak_dbfs": db(np.max(np.abs(x))),
        "rms_full_db": db(np.sqrt(np.mean(m**2))),
    }
if __name__ == "__main__":
    x = decode(sys.argv[1])
    r = measure(x)
    for k,v in r.items(): print(f"{k}: {v:.5f}" if isinstance(v,float) else f"{k}: {v}")
