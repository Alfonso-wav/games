# can_0417_label_build.py (T-433 fase 1, Miri Gomez, artista-2d)
# Etiqueta de papel de la lata 0417. Script Python-Fu para GIMP 3.2 sin interfaz.
# Uso:  python tools/lib/gimp/batch_run.py art/source/2d/textures/can_0417_label_build.py --timeout 300 --args .
# ARGS[0] = raiz del repo. Escribe:
#   art/source/2d/textures/can_0417_label.xcf  (capas, canales mascara_borde y mascara_proteccion)
#   game/assets/textures/can_0417_label_albedo.png (1024x304 RGBA)  y  _rough.png (1024x304 gris)
#   art/source/2d/textures/can_0417_label_contact.png (hoja de contacto)
# Determinista: semillas fijas. Solo filtros GEGL y selecciones; sin texto con fuente (cifras con rectangulos).
# Brief: art/briefs/T-433-etiqueta_0417.md. Trabajo a K x (K=2 -> 2048x608; poner 4 para 4096x1216 si hay tiempo).
import os, random, time, statistics

T0 = time.time()
EW, EH = 1024, 304            # tamano de export (brief §1)
K = 4                         # factor de trabajo (4096x1216)
W, H = EW * K, EH * K
root = ARGS[0] if ARGS else '.'
def P(*a): return os.path.join(root, *a)
XCF = P('art', 'source', '2d', 'textures', 'can_0417_label.xcf')
ALB = P('game', 'assets', 'textures', 'can_0417_label_albedo.png')
ROU = P('game', 'assets', 'textures', 'can_0417_label_rough.png')
CON = P('art', 'source', '2d', 'textures', 'can_0417_label_contact.png')
for f in (XCF, ALB, ROU, CON):
    os.makedirs(os.path.dirname(f), exist_ok=True)

FAIL = []
def log(*a): print('[%5.1fs]' % (time.time() - T0), *a)

# ---------------------------------------------------------------- utilidades
def col(h): return Gegl.Color.new(h)
def gh(v): return '#%02x%02x%02x' % (v, v, v)
def fillc(d, h):
    Gimp.context_set_foreground(col(h))
    d.edit_fill(Gimp.FillType.FOREGROUND)

def run_filter(d, name, **props):
    try:
        f = Gimp.DrawableFilter.new(d, name, name)
        cfg = f.get_config()
    except Exception as e:
        FAIL.append((name, 'new ' + str(e)[:60])); return 99
    bad = 0
    for k, v in props.items():
        try: cfg.set_property(k.replace('_', '-'), v)
        except Exception as e:
            FAIL.append((name + '.' + k, str(e)[:60])); bad += 1
    f.update(); d.merge_filter(f)
    return bad

def nsolid(d, seed, xs, ys, detail, turb=False):
    run_filter(d, 'gegl:noise-solid', seed=seed, x_size=xs, y_size=ys, detail=detail, turbulent=turb, tileable=False)
def nrgb(d, seed, amt):
    run_filter(d, 'gegl:noise-rgb', seed=seed, independent=False, correlated=False, red=amt, linear=False)
def blur(d, sx, sy=None):
    run_filter(d, 'gegl:gaussian-blur', std_dev_x=float(sx), std_dev_y=float(sx if sy is None else sy))

# --- calibracion: espacio de color de levels e histograma (no lo sabemos sin probar)
LEVC = [('gimp:levels', lambda lo, hi, ol, oh: dict(low_input=lo, high_input=hi, low_output=ol, high_output=oh)),
        ('gegl:levels', lambda lo, hi, ol, oh: dict(in_low=lo, in_high=hi, out_low=ol, out_high=oh))]
LEV = None
HLIN = False

def tinyimg():
    im = Gimp.Image.new(8, 8, Gimp.ImageBaseType.RGB)
    l = Gimp.Layer.new(im, 't', 8, 8, Gimp.ImageType.RGBA_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
    im.insert_layer(l, None, 0)
    fillc(l, '#999999')   # sRGB 0.6 = lineal 0.318
    return im, l

def hist(d):
    try:
        r = tuple(d.histogram(Gimp.HistogramChannel.VALUE, 0.0, 1.0))
        if isinstance(r[0], bool): r = r[1:]
        return float(r[0]), float(r[1])
    except Exception as e:
        FAIL.append(('hist', str(e)[:60])); return None

def is_white(l):
    try: return l.get_pixel(4, 4).get_rgba()[0] > 0.5
    except Exception as e:
        FAIL.append(('get_pixel', str(e)[:60])); return False

def calibrate():
    global LEV, HLIN
    im, l = tinyimg()
    h = hist(l)
    if h:
        m = h[0] / 255.0 if h[0] > 1.5 else h[0]
        HLIN = abs(m - 0.318) < abs(m - 0.6)
    for op, mk in LEVC:
        for lin in (False, True):
            im, l = tinyimg()
            f = (lambda v: v ** 2.2) if lin else (lambda v: v)
            n = len(FAIL)
            bad = run_filter(l, op, **mk(f(0.5), f(0.5001), 0.0, 1.0))
            if bad == 0 and is_white(l):
                LEV = (op, mk, lin); del FAIL[n:]; return
            del FAIL[n:]
    FAIL.append(('calibrate', 'ningun levels valido: se usa gegl:threshold'))

def lev(d, lo, hi, ol=0.0, oh=1.0):
    """Levels en valores perceptuales 0..1."""
    lo = max(0.0, min(lo, 1.0)); hi = max(lo + 0.001, min(hi, 1.0))
    if LEV:
        op, mk, lin = LEV
        f = (lambda v: v ** 2.2) if lin else (lambda v: v)
        return run_filter(d, op, **mk(f(lo), f(hi), f(ol), f(oh)))
    return run_filter(d, 'gegl:threshold', value=(lo + hi) / 2)

def pstats(d):
    h = hist(d)
    if not h: return 0.5, 0.15
    m, s = h
    if m > 1.5: m /= 255.0; s /= 255.0
    if HLIN:
        mm = max(m, 1e-3)
        s = s * (1 / 2.2) * mm ** (1 / 2.2 - 1); m = mm ** (1 / 2.2)
    return m, max(s, 0.02)

FIT = {}
def mean_of(d):
    h = hist(d)
    if not h: return 0.5
    return h[0] / 255.0 if h[0] > 1.5 else h[0]

def fit_cut(key, m, gen, target, post=None, soft=0.03, lo=0.05, hi=0.95, iters=11):
    """Genera el ruido en m con gen(), lo corta con un umbral hallado por biseccion sobre una
    capa de pruebas (medido tras post: zona util incluida) y aplica post(m). Umbral cacheado por key."""
    if key not in FIT:
        S = Gimp.Layer.new(img, 'tmpS', W, H, Gimp.ImageType.RGBA_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
        img.insert_layer(S, None, 0); fillc(S, '#808080'); gen(S)
        a, b = lo, hi
        for _ in range(iters):
            thr = (a + b) / 2
            D = S.copy(); img.insert_layer(D, None, 0)
            lev(D, thr - soft, thr + soft)
            if post: post(D)
            cov = mean_of(D)
            img.remove_layer(D)
            if cov > target: a = thr
            else: b = thr
        img.remove_layer(S)
        FIT[key] = (a + b) / 2
    thr = FIT[key]
    gen(m); lev(m, thr - soft, thr + soft)
    if post: post(m)

# ---------------------------------------------------------------- lienzo y capas
img = Gimp.Image.new(W, H, Gimp.ImageBaseType.RGB)
ALL = []      # capas (para recortar el rasgado)
def mode(n): return getattr(Gimp.LayerMode, n, Gimp.LayerMode.NORMAL)

def newlayer(name, hexc=None, md=None, opac=100.0):
    l = Gimp.Layer.new(img, name, W, H, Gimp.ImageType.RGBA_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
    img.insert_layer(l, None, 0)
    if hexc: fillc(l, hexc)
    else: l.fill(Gimp.FillType.TRANSPARENT)
    if md: l.set_mode(mode(md))
    l.set_opacity(opac)
    ALL.append(l)
    return l

def addmask(l, white=True):
    m = l.create_mask(Gimp.AddMaskType.WHITE if white else Gimp.AddMaskType.BLACK)
    l.add_mask(m)
    return m

def sel(x, y, w, h, op=None):
    """Rectangulo en unidades de export (1024x304)."""
    img.select_rectangle(op if op is not None else Gimp.ChannelOps.REPLACE, x * K, y * K, w * K, h * K)
def nosel(): Gimp.Selection.none(img)
RE, AD, SU = Gimp.ChannelOps.REPLACE, Gimp.ChannelOps.ADD, Gimp.ChannelOps.SUBTRACT

# ---------------------------------------------------------------- geometria del texto «0417»
DW, DH, DT, GAP = 62, 118, 20, 16          # ancho, alto (E1: 106-130), trazo, hueco (export px)
TX0 = 512 - (4 * DW + 3 * GAP) // 2        # centrado en u=0,5 -> 364
TY0 = (EH - DH) // 2                       # centrado en vertical -> 93
def digit_rects(ch, x0, y0):
    w, h, t = DW, DH, DT
    top, bot = (0, 0, w, t), (0, h - t, w, t)
    left, right = (0, 0, t, h), (w - t, 0, t, h)
    lu, mid = (0, 0, t, (h + t) // 2), (0, (h - t) // 2, w, t)
    R = {'0': [top, bot, left, right],
         '4': [lu, mid, right],
         '1': [(10, 0, 24, t), (30, 0, t, h), (6, h - t, 50, t)],
         '7': [top, right]}[ch]
    return [(x0 + a, y0 + b, c, d) for a, b, c, d in R]
def text_select():
    rj = random.Random(417)
    first = True
    for i, ch in enumerate('0417'):
        jx, jy = rj.randint(-2, 2), rj.randint(-2, 2)   # imperfeccion
        for (x, y, w, h) in digit_rects(ch, TX0 + i * (DW + GAP) + jx, TY0 + jy):
            sel(x, y, w, h, RE if first else AD); first = False
# zona de proteccion: rectangulo del texto + 10 %
PMX, PMY = 30, 12
PROT = (TX0 - PMX, TY0 - PMY, 4 * DW + 3 * GAP + 2 * PMX, DH + 2 * PMY)

def protect(m):
    """Rebaja la mascara al 30 % dentro del rectangulo del texto (no a 0)."""
    sel(*PROT)
    Gimp.Selection.feather(img, 5 * K)
    bad = lev(m, 0.0, 1.0, 0.0, 0.30)
    nosel()
    if bad:   # sin levels util: tope plano aproximado
        sel(*PROT); fillc(m, gh(60)); nosel()

# ---------------------------------------------------------------- mascaras (se reutilizan en albedo y rough)
def m_wet(m, frac, seed=11):
    fit_cut(('wet', frac, seed), m, lambda d: nsolid(d, seed, 2.3, 2.0, 5), frac, protect, 0.03)

CHORS = [(150, 100, 10), (735, 70, 9), (545, 74, 12), (900, 88, 10)]   # x, largo, ancho (export px)
def m_rust(m, frac, wscale=1.0):
    """frac = cobertura TOTAL de la tira (E5: 5-15 %), medida tras zona util y chorreones."""
    def post(d):
        sel(0, int(0.17 * EH), EW, int(0.66 * EH)); Gimp.Selection.feather(img, 10 * K)
        fillc(d, '#000000'); nosel()
        for (x, L, wd) in CHORS:
            sel(x, 0, wd * wscale, L); Gimp.Selection.feather(img, 2.5 * K)
            fillc(d, '#ffffff'); nosel()
        protect(d)
    fit_cut(('rust', frac, wscale), m, lambda d: nsolid(d, 23, 5.0, 5.0, 6), frac, post, 0.04)

def m_ring(ring_mask, outer, inner, seed=11):
    """Anillo = mancha exterior menos mancha interior (mismo ruido, dos cuantiles)."""
    a = Gimp.Layer.new(img, 'tmpA', W, H, Gimp.ImageType.RGBA_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
    img.insert_layer(a, None, 0)
    ma = a.create_mask(Gimp.AddMaskType.WHITE); a.add_mask(ma); m_wet(ma, outer, seed)
    b = Gimp.Layer.new(img, 'tmpB', W, H, Gimp.ImageType.RGBA_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
    img.insert_layer(b, None, 0)
    mb = b.create_mask(Gimp.AddMaskType.WHITE); b.add_mask(mb); m_wet(mb, inner, seed)
    ok = True
    try:
        img.select_item(RE, ma); img.select_item(SU, mb)
        fillc(ring_mask, '#ffffff'); nosel()
    except Exception as e:
        FAIL.append(('ring', str(e)[:80])); ok = False; nosel()
    img.remove_layer(a); img.remove_layer(b)
    return ok

def m_wear(m):
    """Desgaste del texto: ~30 % de la superficie, grano fino (ningun trazo entero)."""
    def gen(d):
        fillc(d, '#808080'); nrgb(d, 31, 0.5); blur(d, 1.3 * K)
    # tinta presente 70 %; el ruido desenfocado es estrecho: busqueda en 0,35-0,65, borde fino
    fit_cut(('wear', 0.70), m, gen, 0.70, None, 0.004, 0.35, 0.65, 13)

def glue_sel():
    r = random.Random(88)
    n, y, hh = 8, 158.0, 134.0 / 8
    for i in range(n):
        xl = 822 + r.uniform(0, 7); xr = 896 - r.uniform(0, 12)
        sel(xl, y + i * hh, xr - xl, hh + 0.6, RE if i == 0 else AD)

# ---------------------------------------------------------------- calibrar y pintar
calibrate()
log('calibrado levels=%s hist_lineal=%s' % ((LEV[0], LEV[2]) if LEV else None, HLIN))

# 1 papel_base: crema sucio con fibra (E4: media 150-185, R>G>B, ningun pixel > 215)
base = newlayer('papel_base', '#baae98')
nrgb(base, 3, 0.035); blur(base, 2.0 * K, 0.5 * K); nrgb(base, 4, 0.018)
log('papel_base')

# 2 papel_tono: crema oscuro con mascara de nubes (~25-30 %)
tono = newlayer('papel_tono', '#e2cea9', 'MULTIPLY', 30.0)
mt = addmask(tono); nsolid(mt, 5, 3.0, 3.0, 3); lev(mt, 0.30, 0.75)
log('papel_tono')

# franjas apagadas (brief §3: franjas de color apagado o nada), lejos del texto
fr = newlayer('franjas', None, 'MULTIPLY', 45.0)
sel(0, 12, EW, 12); fillc(fr, '#6e6a5a'); sel(0, 282, EW, 10, RE); fillc(fr, '#6e6a5a'); nosel()
log('franjas')

# 3 humedad: manchas Multiply #7A6A52 + anillo oscuro en el borde de cada mancha
hum = newlayer('humedad', '#7a6a52', 'MULTIPLY', 55.0)
mh = addmask(hum, False); m_wet(mh, 0.22)
ring = newlayer('humedad_anillo', '#4a3d2a', 'MULTIPLY', 60.0)
mr = addmask(ring, False); m_ring(mr, 0.22, 0.16)
log('humedad cobertura=%.3f (objetivo 0.22) anillo=%.3f' % (mean_of(mh), mean_of(mr)))

# 4 arrugas: Overlay 30 %
arr = newlayer('arrugas', '#808080', 'OVERLAY', 30.0)
nsolid(arr, 41, 7.0, 2.5, 5, True)
run_filter(arr, 'gegl:brightness-contrast', contrast=1.4, brightness=0.0)
log('arrugas')

# 5 oxido: borde #9A5A2E (mas ancho) + centro #6B3A1F; solo bandas alta/baja y chorreones
oxb = newlayer('oxido_borde', '#9a5a2e', 'MULTIPLY', 80.0)
mob = addmask(oxb, False); m_rust(mob, 0.12, 1.0)
oxc = newlayer('oxido', '#6b3a1f', 'MULTIPLY', 85.0)
moc = addmask(oxc, False); m_rust(moc, 0.06, 0.5)
log('oxido cobertura (lienzo, antes de recorte) borde=%.3f centro=%.3f (E5 5-15 %%)' % (mean_of(mob), mean_of(moc)))

# 6 pegamento_solapa: ambar sucio + parches de metal visto, zona u 0,80-0,88
glue = newlayer('pegamento_solapa')
glue_sel(); fillc(glue, '#8a6a2e'); nrgb(glue, 61, 0.06)
rp = random.Random(89)
for i in range(6):
    x = rp.uniform(826, 884); y = rp.uniform(164, 280)
    sel(x, y, rp.uniform(6, 14), rp.uniform(8, 26), RE)
    fillc(glue, '#5e5a52')
nosel()

# 7 solapa: lengueta de papel levantada + sombra desenfocada 1,5 px (borde que levanta)
sh = newlayer('solapa_sombra', None, 'MULTIPLY', 75.0)
sel(817, 153, 14, 148); fillc(sh, '#000000'); nosel(); blur(sh, 1.5 * K)
sol = newlayer('solapa', None)
sel(814, 150, 14, 148); fillc(sol, '#b6a68a'); nosel()
log('pegamento + solapa')

# 8 texto_0417: capa propia, tinta oscura, desgaste ~30 %
txt = newlayer('texto_0417')
text_select(); fillc(txt, '#2e2924'); nosel()
mtx = addmask(txt, True); m_wear(mtx)
text_select(); wr = mean_of(mtx); nosel()
log('texto: tinta presente en trazos=%.3f (E7: falta 30 %% +-10 -> 0.60-0.80)' % wr)
sel(*PROT)
log('oxido dentro de zona de texto +10 %% (media mascara; tope 0.30 x opac 0.85): borde=%.3f centro=%.3f' % (mean_of(mob), mean_of(moc)))
nosel()

# 9 mascara_proteccion y 10 mascara_borde (canales guardados en el xcf)
sel(*PROT); cp = Gimp.Selection.save(img); cp.set_name('mascara_proteccion'); nosel()

rg = random.Random(417)
img.select_rectangle(RE, 0, 0, W, H)
for _ in range(12):   # lado u=0: muescas 8-20 px con escalon
    h = rg.uniform(4, 22) * K; y = rg.uniform(0, H - 26 * K); d = rg.uniform(8, 20) * K
    img.select_rectangle(SU, 0, y, d, h)
    img.select_rectangle(SU, 0, y - 0.6 * h, d * 0.5, 0.6 * h)
    img.select_rectangle(SU, 0, y + h, d * 0.35, 0.5 * h)
for _ in range(3):    # lado u=1: <= 4 px
    h = rg.uniform(3, 8) * K; y = rg.uniform(0, H - 10 * K); d = rg.uniform(2, 4) * K
    img.select_rectangle(SU, W - d, y, d, h)
for _ in range(5):    # borde alto y bajo: <= 3,5 px
    x = rg.uniform(0, W - 30 * K); w = rg.uniform(6, 30) * K; d = rg.uniform(1, 3.5) * K
    img.select_rectangle(SU, x, 0, w, d)
    x = rg.uniform(0, W - 30 * K); w = rg.uniform(6, 30) * K; d = rg.uniform(1, 3.5) * K
    img.select_rectangle(SU, x, H - d, w, d)
cb = Gimp.Selection.save(img); cb.set_name('mascara_borde'); nosel()
log('silueta')

# ---------------------------------------------------------------- rough (capas espejo rough_*, mismas mascaras)
ROUGH = []
rb = newlayer('rough_base', gh(230)); nrgb(rb, 71, 0.03); blur(rb, 1.0 * K); ROUGH.append(rb)
rh = newlayer('rough_humedad', gh(219)); m = addmask(rh, False); m_wet(m, 0.22); ROUGH.append(rh)
ro = newlayer('rough_oxido', gh(217)); m = addmask(ro, False); m_rust(m, 0.12, 1.0); ROUGH.append(ro)
rgl = newlayer('rough_pegamento')
glue_sel(); fillc(rgl, gh(166)); nrgb(rgl, 62, 0.02); nosel(); ROUGH.append(rgl)
rt = newlayer('rough_texto')
text_select(); fillc(rt, gh(230)); nosel(); ROUGH.append(rt)
log('rough')

# recorte del rasgado en TODAS las capas (albedo y rough coinciden al pixel, E13/E14)
img.select_item(RE, cb); Gimp.Selection.invert(img)
for l in ALL: l.edit_clear()
nosel()
for l in ROUGH: l.set_visible(False)
log('recortado')
# coberturas medidas sobre la zona util (mascara / area que queda tras el rasgado)
use = max(mean_of(cb), 1e-3)
for nm, mk in (('humedad', mh), ('humedad_anillo', mr), ('oxido_borde', mob), ('oxido_centro', moc)):
    log('cobertura util tras recorte %s=%.3f' % (nm, mean_of(mk) / use))
log('area util (1 - rasgado) = %.3f' % use)

# ---------------------------------------------------------------- guardar y exportar
Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(XCF), None)
log('xcf', XCF)

Gimp.context_set_interpolation(Gimp.InterpolationType.CUBIC)
def export(kind, path):
    d = img.duplicate()
    for l in list(d.get_layers()):
        isr = l.get_name().startswith('rough_')
        if (kind == 'albedo' and isr) or (kind == 'rough' and not isr):
            d.remove_layer(l)
        else:
            l.set_visible(True)
    if kind == 'rough':
        Gimp.context_set_background(col(gh(230)))
        d.scale(EW, EH); d.flatten(); d.convert_grayscale()
    else:
        d.merge_visible_layers(Gimp.MergeType.CLIP_TO_IMAGE); d.scale(EW, EH)
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, d, Gio.File.new_for_path(path), None)
    log('export', kind, path)
export('albedo', ALB)
export('rough', ROU)

# ---------------------------------------------------------------- hoja de contacto (si falla, no rompe nada)
try:
    S = Gimp.Image.new(1100, 660, Gimp.ImageBaseType.RGB)
    bg = Gimp.Layer.new(S, 'bg', 1100, 660, Gimp.ImageType.RGBA_IMAGE, 100.0, Gimp.LayerMode.NORMAL)
    S.insert_layer(bg, None, 0); fillc(bg, '#1a1a1a')
    def put(im, x, y):
        nl = Gimp.Layer.new_from_drawable(im.get_layers()[0], S)
        S.insert_layer(nl, None, 0); nl.set_offsets(x, y)
    fa = Gio.File.new_for_path(ALB)
    load = lambda: Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, fa)
    a = load(); put(a, 38, 10)                                   # tira completa
    b = load(); b.crop(344, 144, 340, 80); put(b, 38, 330)       # «0417» al 100 %
    c = load(); c.scale(256, 76); put(c, 400, 330)               # tira al 25 % (E2)
    d = load(); d.crop(140, 304, 0, 0); put(d, 680, 330)         # rasgado u=0
    e = load(); e.crop(140, 304, 884, 0); put(e, 840, 330)       # rasgado u=1
    S.flatten()
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, S, Gio.File.new_for_path(CON), None)
    log('contacto', CON)
except Exception as ex:
    FAIL.append(('contacto', str(ex)[:100]))

for f in FAIL: print('AVISO', f)
print('OK', 'fallos=%d' % len(FAIL), 'tiempo=%.1fs' % (time.time() - T0))
