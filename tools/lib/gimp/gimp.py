#!/usr/bin/env python
"""Cliente directo del plugin MCP de GIMP (sin MCP, ahorra tokens).

Habla por socket con el plugin (127.0.0.1:9877, JSON sin delimitador):
  {"type": "call_api", "params": {"args": ["pyGObject-console", ["codigo", ...]]}}
Respuesta: {"status": "success", "results": [...]} o {"status": "error", ...}

Uso (Bash):
  python tools/lib/gimp/gimp.py --code "print(len(Gimp.get_images()))"
  python tools/lib/gimp/gimp.py --file script.py
  python tools/lib/gimp/gimp.py --eval "Gimp.get_images()"      # expresion
  python tools/lib/gimp/gimp.py --list                           # imagenes abiertas
  python tools/lib/gimp/gimp.py --raw '{"type":"get_gimp_info"}'
  --max-chars N  recorta la salida (por defecto 1500)
El contexto de Python persiste entre llamadas (variables e imports). Tras dibujar,
llama a Gimp.displays_flush(). Desde Python: from gimp import run, call.
"""
import argparse
import json
import os
import socket
import sys

HOST = "127.0.0.1"
PORT = int(os.environ.get("GIMP_MCP_PORT", "9877"))


def call(payload, timeout=300.0):
    """Envia un JSON y devuelve la respuesta ya parseada."""
    with socket.create_connection((HOST, PORT), timeout=3) as s:
        s.settimeout(timeout)
        s.sendall(json.dumps(payload).encode("utf-8"))
        data = b""
        while True:
            chunk = s.recv(65536)
            if not chunk:
                raise ConnectionError("el plugin cerro la conexion sin respuesta completa")
            data += chunk
            try:
                return json.loads(data.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue


def run(code, mode="pyGObject-console", timeout=300.0):
    """Ejecuta uno o varios trozos de codigo (str o lista) en GIMP."""
    codes = [code] if isinstance(code, str) else list(code)
    return call({"type": "call_api", "params": {"args": [mode, codes]}}, timeout)


def trim(text, limit):
    text = str(text)
    if limit and len(text) > limit:
        return text[:limit] + f"... [recortado: {len(text)} caracteres]"
    return text


def render(resp, limit):
    if resp.get("status") != "success":
        msg = resp.get("error", resp)
        return "ERROR: " + trim(msg, limit)
    res = resp.get("results")
    if isinstance(res, list):
        res = "\n".join(str(r) for r in res if str(r) != "")
    elif isinstance(res, (dict,)):
        res = json.dumps(res, ensure_ascii=False)
    return trim(res if res not in (None, "") else "OK", limit)


LIST_CODE = (
    "print([(i.get_id(), i.get_name(), i.get_width(), i.get_height(),"
    " len(i.get_layers())) for i in Gimp.get_images()])"
)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--code")
    g.add_argument("--file")
    g.add_argument("--eval")
    g.add_argument("--list", action="store_true")
    g.add_argument("--raw")
    ap.add_argument("--max-chars", type=int, default=1500)
    ap.add_argument("--timeout", type=float, default=300.0)
    a = ap.parse_args()
    try:
        if a.raw:
            resp = call(json.loads(a.raw), a.timeout)
        elif a.eval:
            resp = run(a.eval, "pyGObject-eval", a.timeout)
        elif a.list:
            resp = run(LIST_CODE, timeout=a.timeout)
        elif a.file:
            with open(a.file, encoding="utf-8") as f:
                resp = run(f.read(), timeout=a.timeout)
        else:
            resp = run(a.code, timeout=a.timeout)
    except (OSError, ConnectionError) as e:
        print(f"ERROR: no se pudo hablar con GIMP en {HOST}:{PORT} ({e}). "
              "Abre GIMP y Tools > MCP > Start MCP Server.")
        return 2
    print(render(resp, a.max_chars))
    return 0 if resp.get("status") == "success" else 1


if __name__ == "__main__":
    sys.exit(main())
