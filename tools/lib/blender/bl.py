#!/usr/bin/env python
"""Cliente directo del addon MCP de Blender (sin MCP, ahorra tokens).

Socket 127.0.0.1:9876, JSON sin delimitador:
  {"type": "execute_code", "params": {"code": "..."}}
Respuesta: {"status": "success", "result": {"executed": true, "result": "<stdout>"}}
o {"status": "error", "message": "..."}.
Lo que imprimes con print() es lo que vuelve. El codigo corre en el hilo principal de
Blender: trabajos largos bloquean la UI.

Uso (Bash):
  python tools/lib/blender/bl.py --code "print(len(bpy.data.objects))"
  python tools/lib/blender/bl.py --file script.py          # leido en UTF-8
  python tools/lib/blender/bl.py --info                    # resumen de escena (solo lectura)
  python tools/lib/blender/bl.py --shot C:/tmp/vista.png   # captura del viewport 3D a PNG
  python tools/lib/blender/bl.py --raw '{"type":"get_scene_info"}'
  --max-chars N  recorta la salida (por defecto 1500)
Desde Python: from bl import run, call, shot.
OJO: es la misma Blender que usa otro agente; fuera de lectura, guarda el .blend por fases.
"""
import argparse
import json
import os
import socket
import sys

HOST = "127.0.0.1"
PORT = int(os.environ.get("BLENDER_MCP_PORT", "9876"))


def call(payload, timeout=300.0):
    with socket.create_connection((HOST, PORT), timeout=3) as s:
        s.settimeout(timeout)
        s.sendall(json.dumps(payload).encode("utf-8"))
        data = b""
        while True:
            chunk = s.recv(65536)
            if not chunk:
                raise ConnectionError("el addon cerro la conexion sin respuesta completa")
            data += chunk
            try:
                return json.loads(data.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue


def run(code, timeout=300.0):
    return call({"type": "execute_code", "params": {"code": code}}, timeout)


INFO_CODE = (
    "import bpy\n"
    "s=bpy.context.scene\n"
    "print('file:',bpy.data.filepath or '(sin guardar)','dirty:',bpy.data.is_dirty)\n"
    "print('objetos:',len(bpy.data.objects),'mallas:',len(bpy.data.meshes),"
    "'armaduras:',len(bpy.data.armatures),'acciones:',len(bpy.data.actions),"
    "'materiales:',len(bpy.data.materials))\n"
    "print('frames:',s.frame_start,s.frame_end,'fps:',s.render.fps)\n"
    "print('activo:',bpy.context.view_layer.objects.active.name if bpy.context.view_layer.objects.active else None)\n"
    "print([o.name for o in s.objects if o.parent is None][:25])\n"
)

SHOT_CODE = """
import bpy
path = {path!r}
area = next((a for w in bpy.context.window_manager.windows for a in w.screen.areas if a.type == 'VIEW_3D'), None)
if area is None:
    print('ERROR: no hay viewport 3D')
else:
    win = next(w for w in bpy.context.window_manager.windows if area in list(w.screen.areas))
    with bpy.context.temp_override(window=win, area=area, region=next(r for r in area.regions if r.type == 'WINDOW')):
        bpy.ops.screen.screenshot_area(filepath=path)
    print('OK', path)
"""


def shot(path, timeout=60.0):
    """Captura el viewport 3D a un PNG (no toca la escena)."""
    return run(SHOT_CODE.format(path=path.replace("\\", "/")), timeout)


def trim(text, limit):
    text = str(text)
    if limit and len(text) > limit:
        return text[:limit] + f"... [recortado: {len(text)} caracteres]"
    return text


def render(resp, limit):
    if resp.get("status") != "success":
        return "ERROR: " + trim(resp.get("message", resp), limit)
    res = resp.get("result")
    if isinstance(res, dict) and "result" in res:
        res = res["result"]
    if isinstance(res, (dict, list)):
        res = json.dumps(res, ensure_ascii=False)
    res = (res or "").strip() if isinstance(res, str) or res is None else str(res)
    return trim(res or "OK", limit)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--code")
    g.add_argument("--file")
    g.add_argument("--info", action="store_true")
    g.add_argument("--shot")
    g.add_argument("--raw")
    ap.add_argument("--max-chars", type=int, default=1500)
    ap.add_argument("--timeout", type=float, default=300.0)
    a = ap.parse_args()
    try:
        if a.raw:
            resp = call(json.loads(a.raw), a.timeout)
        elif a.info:
            resp = run(INFO_CODE, a.timeout)
        elif a.shot:
            resp = shot(a.shot, a.timeout)
        elif a.file:
            with open(a.file, encoding="utf-8") as f:
                resp = run(f.read(), a.timeout)
        else:
            resp = run(a.code, a.timeout)
    except (OSError, ConnectionError) as e:
        print(f"ERROR: no se pudo hablar con Blender en {HOST}:{PORT} ({e}). "
              "Abre Blender con el addon MCP conectado.")
        return 2
    print(render(resp, a.max_chars))
    return 0 if resp.get("status") == "success" else 1


if __name__ == "__main__":
    sys.exit(main())
