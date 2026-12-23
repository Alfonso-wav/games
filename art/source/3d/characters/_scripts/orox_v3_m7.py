# M7 (T-209.4 f4): solo retrato C02 a 1,1 m y recortes de capucha. blender -b orox_v3.blend --python este.py -- [tag]
import sys
src=open("./art/source/3d/characters/_scripts/orox_v3_preview.py").read()
head=src.split('if mode=="v3":')[0]
tail=src.split("# C02: retrato")[1]
sys.argv=sys.argv[:sys.argv.index("--")+1]+["v3"]
exec(head+"# C02"+tail)
