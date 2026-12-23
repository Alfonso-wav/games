"""Camino de import de un modulo de Orox (T-295): glb -> texturas, material y .import, sin tocar el glb.

    python tools/lib/pipeline/import_orox_module.py chip_01 [--project game] [--rim 0.25] [--dry]

Lee game/assets/models/characters/orox_modules/<id>.glb (solo lectura) y escribe:
  game/assets/textures/orox_modules/<id>_{albedo,normal,orm}.png  (PNG tal cual vienen en el glb) + .import
  game/materials/characters/orox_modules/<id>.tres                (material principal con ORM)
  game/assets/models/characters/orox_modules/<id>.glb.import      (use_external del material ms_orox_module)
Espacios de color: albedo sRGB (hint source_color del shader), normal lineal con normal_map=1 y ORM lineal
(R=AO, G=rugosidad, B=metal); se decide por la ranura del material, no por el PNG. El glb de Blender NO
enlaza el AO (sin occlusionTexture): por eso el material va externo. ms_orox_module_accent (emisivo) se queda
nativo del glb. Despues hay que reimportar (godot --headless --import sobre una copia, o el editor).
Avisa si la media del PNG se sale de lo esperado (L-263): albedo 0.05-0.35, normal azul >=240, ORM R>=200.
"""
import argparse, json, os, struct, sys

# Nombres del material principal que acepta (T-298: pawn_hook lo exporta como ms_orox_module_hook)
ACCEPTED_MAIN = ("ms_orox_module", "ms_orox_module_hook")

def read_glb(path):
    d = open(path, "rb").read()
    jl = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + jl])
    bin0 = 20 + jl + 8
    return d, j, bin0

TEX_IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"
metadata={{
"vram_texture": {vram}
}}

[deps]

source_file="res://{res}"

[params]

compress/mode={mode}
compress/high_quality=false
compress/high_quality_mode=0
compress/lossy_quality=0.7
compress/uastc_level=0
compress/rdo_quality_loss=0.0
compress/hdr_compression=1
compress/normal_map={nm}
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
mipmaps/preserve_alpha_test_coverage=false
mipmaps/alpha_test_threshold=0.5
roughness/mode=0
roughness/src_normal=""
process/channel_remap/red=0
process/channel_remap/green=1
process/channel_remap/blue=2
process/channel_remap/alpha=3
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/size_limit=0
detect_3d/compress_to=0
"""

MAT = """[gd_resource type="StandardMaterial3D" format=3]

[ext_resource type="Texture2D" path="res://assets/textures/orox_modules/{id}_albedo.png" id="1_alb"]
[ext_resource type="Texture2D" path="res://assets/textures/orox_modules/{id}_normal.png" id="2_nrm"]
[ext_resource type="Texture2D" path="res://assets/textures/orox_modules/{id}_orm.png" id="3_orm"]

[resource]
resource_name = "{id}"
albedo_texture = ExtResource("1_alb")
metallic = 1.0
metallic_texture = ExtResource("3_orm")
metallic_texture_channel = 2
metallic_specular = 0.4
roughness = 1.0
roughness_texture = ExtResource("3_orm")
roughness_texture_channel = 1
normal_enabled = true
normal_scale = 1.0
normal_texture = ExtResource("2_nrm")
ao_enabled = true
ao_light_affect = 0.6
ao_texture = ExtResource("3_orm")
ao_texture_channel = 0
rim_enabled = true
rim = {rim}
rim_tint = 0.5
texture_filter = 5
"""

def mean_rgb(png):
    try:
        from PIL import Image
        im = Image.open(png).convert("RGB")
        px = im.size[0] * im.size[1]
        return [sum(c.tobytes()) / px for c in im.split()]
    except ImportError:
        return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id"); ap.add_argument("--project", default="game")
    ap.add_argument("--rim", type=float, default=0.25); ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    P = a.project
    glb = f"{P}/assets/models/characters/orox_modules/{a.id}.glb"
    d, j, b0 = read_glb(glb)
    names = {"normal": None, "albedo": None, "orm": None}
    for im in j.get("images", []):
        for k in names:
            if im.get("name", "").endswith("_" + k):
                bv = j["bufferViews"][im["bufferView"]]
                names[k] = d[b0 + bv.get("byteOffset", 0): b0 + bv.get("byteOffset", 0) + bv["byteLength"]]
    miss = [k for k, v in names.items() if v is None]
    if miss:
        print(f"FALLA: imagenes sin nombre *_{miss} en el glb (nombres: {[i.get('name') for i in j.get('images', [])]})"); return 1
    mats = [m["name"] for m in j["materials"]]
    main_mat = next((n for n in ACCEPTED_MAIN if n in mats), None)
    if main_mat is None:
        print(f"FALLA: falta uno de {ACCEPTED_MAIN}; hay {mats}"); return 1
    tdir = f"{P}/assets/textures/orox_modules"; os.makedirs(tdir, exist_ok=True)
    os.makedirs(f"{P}/materials/characters/orox_modules", exist_ok=True)
    warn = 0
    for k, data in names.items():
        p = f"{tdir}/{a.id}_{k}.png"
        if not a.dry:
            open(p, "wb").write(data)
            res = p[len(P) + 1:]
            mode, nm = (0, 1) if k == "normal" else (2, 0)
            open(p + ".import", "w", newline="\n").write(TEX_IMPORT.format(vram="false", res=res, mode=mode, nm=nm))
        m = mean_rgb(p) if not a.dry else None
        print(f"{k}: {len(data)} B  media RGB={m and [round(x,1) for x in m]}")
        if m:
            bad = (k == "albedo" and not 0.05 * 255 <= sum(m) / 3 <= 0.35 * 255) or (k == "normal" and m[2] < 240) or (k == "orm" and m[0] < 200)
            if bad: print(f"  AVISO L-263: media fuera de lo esperado en {k}"); warn += 1
    if not a.dry:
        open(f"{P}/materials/characters/orox_modules/{a.id}.tres", "w", newline="\n").write(MAT.format(id=a.id, rim=a.rim))
        imp = f"{glb}.import"
        sub = json.dumps({"materials": {main_mat: {"use_external/enabled": True, "use_external/path": f"res://materials/characters/orox_modules/{a.id}.tres"}}})
        txt = open(f"{P}/assets/models/characters/orox_block.glb.import", encoding="utf-8").read()
        out = []
        for line in txt.splitlines():
            if line.startswith(("uid=", "path=", "dest_files=")): continue
            if line.startswith("source_file="): line = f'source_file="res://assets/models/characters/orox_modules/{a.id}.glb"'
            elif line.startswith("_subresources="): line = "_subresources=" + sub
            elif line.startswith("meshes/generate_lods="): line = "meshes/generate_lods=false"  # el glb trae su LOD1 explicito
            out.append(line)
        open(imp, "w", newline="\n").write("\n".join(out) + "\n")
    print("OK" if not warn else f"OK con {warn} aviso(s)"); return 0

if __name__ == "__main__":
    sys.exit(main())
