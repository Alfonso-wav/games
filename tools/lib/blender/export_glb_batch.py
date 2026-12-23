"""Exporta una lista de .blend a glb llamando a bl.py dos veces por fichero (abrir / exportar; L-021).

    python tools/lib/blender/export_glb_batch.py <raiz_blend> <raiz_glb> categoria/nombre[:destino] ...
Ejemplo:
    python tools/lib/blender/export_glb_batch.py art/source/3d game/assets/models board/tile_open:board/tile_open
Cada elemento es <carpeta_blend>/<nombre> y, opcionalmente, :<carpeta_glb>/<nombre>. Los .blend no se guardan.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.join(HERE, "bl.py")
LIB = os.path.join(HERE, "export_glb.py").replace("\\", "/")


def bl(code):
    r = subprocess.run([sys.executable, BL, "--code", code, "--max-chars", "1500"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout + r.stderr).strip()


def main():
    src_root, dst_root = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    for item in sys.argv[3:]:
        a, _, b = item.partition(":")
        blend = os.path.join(src_root, a + ".blend").replace("\\", "/")
        glb = os.path.join(dst_root, (b or a) + ".glb").replace("\\", "/")
        print(">>", a, bl("import bpy; bpy.ops.wm.open_mainfile(filepath=r'%s', load_ui=False)" % blend)[:200])
        print(bl("exec(open(r'%s', encoding='utf-8').read()); print(export_current(r'%s'))" % (LIB, glb)))


if __name__ == "__main__":
    main()
