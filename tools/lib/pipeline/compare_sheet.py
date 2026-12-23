"""Lamina comparativa en fila (T-027). Envoltorio de contact_sheet.build (T-167): una fila, cabecera de 36 px, sin JSON.
    python tools/lib/pipeline/compare_sheet.py salida.png "v1=a.png" "v4=b.png" "v5=c.png"  [ancho_por_panel=853]
Para L* por panel, rejilla o vistas @escenario.gd usa contact_sheet.py directamente."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contact_sheet import build  # noqa: E402

views = [a for a in sys.argv[2:] if "=" in a]
w = next((int(a) for a in sys.argv[2:] if a.isdigit()), 853)
build(sys.argv[1], views, cols=len(views), panel_w=w, bar=36, write_json=False)
