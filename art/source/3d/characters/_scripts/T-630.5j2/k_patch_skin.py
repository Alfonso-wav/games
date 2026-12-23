# genera k_skin.py (piel de head4) desde j_skin.py (head3): cordones con mas relieve y contraste suave, rugosidad alta del rango, tonos menos pales, cuero cabelludo menos oscuro.
s = open("j_skin.py", encoding="utf8").read()
def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (old, s.count(old)); s = s.replace(old, new)
rep('"tiny_human_v3d_head3_albedo"', '"tiny_human_v3d_head4_albedo"'); rep('"tiny_human_v3d_head3_normal"', '"tiny_human_v3d_head4_normal"'); rep('"tiny_human_v3d_head3_orm"', '"tiny_human_v3d_head4_orm"')
rep("h += burn * (0.045 * cord_h", "h += burn * (float(os.environ.get('K_CORDH', '0.13')) * cord_h")
rep('scar = np.empty_like(C); scar[:] = hexc("#B39A8C")', 'scar = np.empty_like(C); scar[:] = hexc(os.environ.get("K_VALLEY", "#B6A092"))')
rep('hexc("#C9B9AC"), 0.48 * palem', 'hexc("#BFAB9D"), 0.36 * palem')
rep('scar = mix(scar, hexc("#9C786C"), cord * 0.80)', 'scar = mix(scar, hexc(os.environ.get("K_CORD", "#9A776B")), cord * float(os.environ.get("K_CORDMIX", "0.95")))')
rep("(0.37 + 0.05 * cord + 0.02 * (fb(X, Y, Z, 90, 2, 4.4) - 0.5) * 2) * burn", "(0.425 + 0.02 * cord + 0.012 * (fb(X, Y, Z, 90, 2, 4.4) - 0.5) * 2) * burn")
rep("RGH[r0:r1] = np.clip(rough + bsoft * 0.10 + dirt * 0.25 + dz_ * 0.05, 0.3, 0.95)", "RGH[r0:r1] = np.clip(rough + bsoft * 0.10 + dirt * 0.25 + dz_ * 0.05, 0.3, 0.95); RGH[r0:r1] = np.where(burn > 0.5, np.clip(RGH[r0:r1], 0.40, 0.45), RGH[r0:r1])")
rep("C = mix(C, C * np.array([0.66, 0.60, 0.58], np.float32), dz_ * 0.55); C = mix(C, hexc(\"#4A4440\"), sdot * 0.30)", "C = mix(C, C * np.array([0.80, 0.76, 0.74], np.float32), dz_ * float(os.environ.get('K_SCALP', '0.50'))); C = mix(C, hexc(\"#5A5048\"), sdot * 0.18)")
open("k_skin.py", "w", encoding="utf8").write(s); print("ok")
