# T-630.6c2 d40: une recuento (count2.json) y medidas (measure.json) en el json de la hoja de contacto.
import json
cnt = json.load(open("C:/tmp/c2/count2.json")); med = json.load(open("C:/tmp/c2/measure.json"))
out = {
    "tarea": "T-630.6c2",
    "hoja": "T-630.6c2_common_sheet.png (1440x1800, 3x3, paneles 480x600, sin etiquetas)",
    "paneles_orden": ["frente", "espalda", "tres_cuartos", "bufanda_cuello_izquierda", "botas_tobillo", "cinturon", "parche_grapas", "muslos", "retrato"],
    "triangulos_bloques": {
        "cuerpo_piel": {"tris": 12145}, "ojos_y_parpados": {"tris": 1300},
        "cuerpo_y_ojos": {"tris": 13445, "tope": 13500},
        "ropa_1_a_6": {"tris": 10285, "tope": 11000},
        "torno": {"tris": 1970, "tope": 2000},
        "geofono_y_cartuchos": {"tris": 556, "tope": 1500},
        "correaje_y_hombrera": {"tris": 936, "tope": 1000},
        "total_sin_pelo": {"tris": 27192, "tope": 29000},
        "pelo_aparte": 7312, "total_escena": 34504,
    },
    "triangulos_recuento_script": cnt,
    "medidas": med,
}
json.dump(out, open("./art/source/3d/_previews/T-630.6c2_common_sheet.json", "w"), indent=1)
print("ok", list(cnt.keys())[:5] if isinstance(cnt, dict) else type(cnt))
