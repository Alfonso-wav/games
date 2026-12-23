s = open("i11_textures.py", encoding="utf8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
rep("seam_arm = np.exp(-((a_raw - 0.3) / 0.28)**2) * (best_d < 6.6); seam_ug = np.exp(-((np.abs(a_ang) - np.pi) * RA / 0.25)**2) * sleeve",
    "seam_arm = np.exp(-((a_raw - 0.3) / 0.9)**2) * (best_d < 6.6); seam_ug = np.exp(-((np.abs(a_ang) - np.pi) * RA / 0.8)**2) * sleeve   # 5i2: costura ancha y suave, sin trazo de lapiz")
rep("hj = hk * (0.75 + 0.35 * slv)", "hj = hk * (0.75 + 0.12 * slv)")
rep("- 0.10 * seam_arm - 0.07 * seam_ug", "- 0.035 * seam_arm - 0.025 * seam_ug")
rep("(1 - 0.25 * seam_arm - 0.2 * seam_ug)", "(1 - 0.07 * seam_arm - 0.06 * seam_ug)")
rep("kao = kao + (1 - kao) * 0.5 * ws", "kao = kao + (1 - kao) * 0.8 * ws")
rep("        rowv = 0.14 * stv * (1 - rb)", """        ws2 = np.clip(gauss(slv, 0.8 * ppm), 0, 1); wb = np.clip(4 * ws2 * (1 - ws2), 0, 1)   # banda del cambio manga/torso: sin escalon de altura
        hj = hj * (1 - wb) + gauss(hj, 0.35 * ppm) * wb
        rowv = 0.14 * stv * (1 - rb)""")
rep("        dirt = sstep(53, 48, z) * 0.18 + cuf * 0.22", "        mult = mult * (1 - wb) + gauss(mult, 0.35 * ppm) * wb\n        dirt = sstep(53, 48, z) * 0.18 + cuf * 0.22")
open("i11_textures.py", "w", encoding="utf8").write(s); print("ok")
