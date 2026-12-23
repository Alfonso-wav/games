# anade a k_patch_hair.py la sombra desactivada del pelo (K_NOSHADOW=1 por defecto) y se regenera k_hair.py
p = "k_patch_hair.py"; s = open(p, encoding="utf8").read()
if "K_NOSHADOW" not in s:
    new = ('rep(\'bpy.ops.wm.save_as_mainfile(filepath=OUT); log("OK")\', '
           '\'bpy.data.objects["hair_cards"].visible_shadow = (os.environ.get("K_NOSHADOW", "1") != "1")\\nbpy.ops.wm.save_as_mainfile(filepath=OUT); log("OK")\')\n')
    s = s.replace('open("k_hair.py", "w"', new + 'open("k_hair.py", "w"')
    open(p, "w", encoding="utf8").write(s)
print("done")
