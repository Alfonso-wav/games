class_name ExplosionPof
extends Node3D
## Explosión de mina (T-115, Ximena, look-dev; sustituye al petardo de feria de T-012).
## Orden del CEO: «la explosión sigue siendo infantil». Estilo: studio/IDENTIDAD.md (lúgubre,
## hiperrealista, luz de cine). Referencias en art/reference/minesweeper3d/T-115-referencias.md.
## Se coloca en el centro de la losa detonada, con y = cara superior de la losa abierta (Board._explode).
##
## Capas, cada una con su tiempo (lo que separa una explosión real de un «pof»):
##   1. Fogonazo: OmniLight cálida que ilumina la sala ~0,15 s y se apaga en seco (sin bola de color).
##   2. Restos: terrones y metralla oscuros con gravedad que caen y rebotan seco hasta quedarse quietos.
##   3. Chispas: estrías finas incandescentes (cuerpo negro) que se enfrían a rojo sucio en < 1 s.
##   4. Humo: gris-pardo, con un corazón caliente que dura décimas; sube despacio y se queda flotando.
##   5. Polvo: penacho bajo y ancho que barre la losa y la tapa.
## Todo en tres MultiMesh (3 draw calls) + una luz. La sacudida de cámara no va aquí (CameraRig,
## board.json → camera). Se anima en _process, así que se congela con la pausa y se borra con
## board_reset (Board libera todo lo de Effects).
##
## API pública intacta: configure(config) lee las mismas claves de board.json → vfx (REQUIRED_V3_KEYS).
## flash_color tiñe el fogonazo (multiplicado por un tinte de ~3000 K), flash_s es su duración y
## burst_s + residue_fade_s fijan la vida mínima.

const GRAVITY: float = 9.8
## Vida mínima del efecto: el humo se queda flotando sobre la losa lo que dura la cola de sala del
## sonido (mine_explosion.ogg: golpe en 0,0 s, cola apagada hacia 2,5 s, fichero de 3,5 s).
const LINGER_S: float = 3.8
## Segundo final en que los restos se hunden en el suelo para no desaparecer de golpe.
const SINK_S: float = 0.8

const SMOKE_PUFFS: int = 16
const CORE_PUFFS: int = 5
const DUST_PUFFS: int = 7
const SPARKS: int = 30
const CLODS: int = 16
const SHARDS: int = 8

## Tinte del fogonazo (~3000 K, cálido apagado). Se multiplica por flash_color de board.json.
const FLASH_TINT: Color = Color(1.0, 0.76, 0.52)
## Energía pico del fogonazo y alcance (m). La bombilla de la sala está a 9 con 20 m de rango.
const FLASH_ENERGY: float = 30.0
const FLASH_RANGE_M: float = 12.0
## Brasa residual (T-137c): luz roja sucia baja sobre la losa abierta que ilumina el humo por debajo
## mientras se enfría (el fogonazo dura 0,1 s, el humo se lee a 1 s gracias a esto). Energía y vida.
const EMBER_ENERGY: float = 3.4
const EMBER_LIFE_S: float = 2.2
const EMBER_TINT: Color = Color(1.0, 0.52, 0.28)

## Humo gris-pardo (albedo sRGB; el humo real refleja mucho, lo oscuro lo pone la sala, no el color).
## El corazón es más hollín, el resto ceniza parda.
const SMOKE_TONES: Array[Color] = [Color("#857C72"), Color("#766E65"), Color("#8E8478"), Color("#6B645C")]
const SOOT_TONE: Color = Color("#3A3632")
## Polvo terroso que barre la losa.
const DUST_TONES: Array[Color] = [Color("#9A8C7A"), Color("#8C7F6E"), Color("#A39582")]
## Terrones (tierra húmeda y quemada) y metralla (tapa de losa chamuscada, verde azulado muerto).
const CLOD_TONES: Array[Color] = [Color("#2E2A25"), Color("#3A332B"), Color("#1F1D1B"), Color("#433A30")]
const SHARD_TONE: Color = Color("#2C3534")

## Duración de la fase violenta; con residue_fade_s fija la vida mínima del efecto.
var burst_s: float = 1.2
var residue_fade_s: float = 2.0
## Duración del fogonazo (s). Clampeado a 0,1–0,2 s.
var flash_s: float = 0.1
var flash_color: Color = Color.WHITE
## Precalentamiento (T-138): instancia diminuta y sin luz que Board crea al arrancar para compilar
## shaders y construir el efecto antes de la derrota. Se asigna antes de add_child.
var warmup: bool = false
## T-629.7: escala de las piezas del nivel (GameConfig.piece_scale; 1 con la losa de 2 m). Todo el efecto está
## hecho a medida de la losa de 2 m: se escala el nodo entero (la gravedad local también, trayectorias
## semejantes en el mismo tiempo) y se multiplican a mano los alcances de las luces, que no dependen de la escala.
var piece_scale: float = 1.0

var _ember: OmniLight3D = null
var _t: float = 0.0
var _life_s: float = LINGER_S
var _puffs: Array[Dictionary] = []
var _sparks: Array[Dictionary] = []
var _debris: Array[Dictionary] = []

@onready var _smoke_mm: MultiMesh = ($Smoke as MultiMeshInstance3D).multimesh
@onready var _spark_mm: MultiMesh = ($Sparks as MultiMeshInstance3D).multimesh
@onready var _debris_mm: MultiMesh = ($Debris as MultiMeshInstance3D).multimesh
@onready var _flash: OmniLight3D = $FlashLight


## Lee board.json → vfx. Lo llama _ready con GameState.config.
func configure(config: GameConfig) -> void:
	flash_color = config.get_color("vfx", "explosion_flash_color", flash_color)
	flash_s = config.get_float("vfx", "explosion_flash_s", flash_s)
	burst_s = config.get_float("vfx", "explosion_burst_s", burst_s)
	residue_fade_s = config.get_float("vfx", "explosion_residue_fade_s", residue_fade_s)


func _ready() -> void:
	configure(GameState.config)
	piece_scale = GameState.config.piece_scale
	scale *= piece_scale
	flash_s = clampf(flash_s, 0.1, 0.2)
	_life_s = maxf(LINGER_S, burst_s + residue_fade_s)
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	_flash.light_color = FLASH_TINT * flash_color
	_flash.omni_range = FLASH_RANGE_M * piece_scale
	_debris_mm.mesh = _make_chunk_mesh(rng)
	_build_smoke(rng)
	_build_sparks(rng)
	_build_debris(rng)
	var bounds := AABB(Vector3(-5.0, -0.5, -5.0), Vector3(10.0, 6.0, 10.0))
	_smoke_mm.custom_aabb = bounds
	_spark_mm.custom_aabb = bounds
	_debris_mm.custom_aabb = bounds
	if not warmup:
		_ember = OmniLight3D.new()
		_ember.light_color = EMBER_TINT
		_ember.omni_range = 7.0 * piece_scale
		_ember.omni_attenuation = 1.2
		_ember.shadow_enabled = false
		_ember.position = Vector3(0.0, 0.9, 0.0)
		add_child(_ember)
	_update(0.0, 0.0)


func _process(delta: float) -> void:
	_t += delta
	_update(_t, delta)
	if _t >= _life_s:
		queue_free()


# --- Construcción ---------------------------------------------------------------------------------

func _build_smoke(rng: RandomNumberGenerator) -> void:
	_smoke_mm.instance_count = SMOKE_PUFFS + DUST_PUFFS
	for i: int in SMOKE_PUFFS:
		var core: bool = i < CORE_PUFFS
		var az: float = rng.randf() * TAU
		var out: float = rng.randf_range(0.2, 0.9) if core else rng.randf_range(0.3, 1.0)
		var up: float = rng.randf_range(5.0, 8.0) if core else rng.randf_range(4.0, 7.5)
		_puffs.append({
			"p0": Vector3(rng.randf_range(-0.15, 0.15), 0.25, rng.randf_range(-0.15, 0.15)),
			"v0": Vector3(cos(az) * out, up, sin(az) * out),
			"drag": rng.randf_range(2.6, 3.6),
			"rise": rng.randf_range(0.18, 0.3),
			"drift": Vector3(rng.randf_range(-0.06, 0.06), 0.0, rng.randf_range(-0.06, 0.06)),
			"start": 0.0 if core else rng.randf_range(0.0, 0.08),
			"s0": Vector2.ONE * (rng.randf_range(0.7, 0.95) if core else rng.randf_range(0.35, 0.55)),
			"s1": Vector2.ONE * (rng.randf_range(1.1, 1.5) if core else rng.randf_range(1.5, 2.4)),
			"grow": rng.randf_range(0.05, 0.12),
			"opacity": rng.randf_range(0.85, 1.0) if core else rng.randf_range(0.6, 0.85),
			"heat": 1.0 if core else rng.randf_range(0.0, 0.35),
			"cool_s": rng.randf_range(0.35, 0.5),
			"fade_from": rng.randf_range(2.4, 3.2),
			"seed": rng.randf(),
			"spin": rng.randf() * TAU, "spin_v": rng.randf_range(-0.25, 0.25),
		})
		var tone: Color = SOOT_TONE if core else SMOKE_TONES[i % SMOKE_TONES.size()]
		_smoke_mm.set_instance_color(i, tone)
	for j: int in DUST_PUFFS:
		var az: float = TAU * float(j) / DUST_PUFFS + rng.randf_range(-0.3, 0.3)
		var speed: float = rng.randf_range(3.0, 5.5)
		var w: float = rng.randf_range(1.6, 2.6)
		_puffs.append({
			"p0": Vector3(0.0, 0.18, 0.0),
			"v0": Vector3(cos(az) * speed, rng.randf_range(0.2, 0.7), sin(az) * speed),
			"drag": rng.randf_range(2.4, 3.2),
			"rise": rng.randf_range(0.02, 0.06),
			"drift": Vector3.ZERO,
			"start": rng.randf_range(0.02, 0.12),
			"s0": Vector2(0.5, 0.25),
			"s1": Vector2(w, w * rng.randf_range(0.38, 0.5)),
			"grow": rng.randf_range(0.04, 0.08),
			"opacity": rng.randf_range(0.45, 0.6),
			"heat": 0.0, "cool_s": 0.1,
			"fade_from": rng.randf_range(1.8, 2.6),
			"seed": rng.randf(),
			"spin": rng.randf_range(-0.3, 0.3), "spin_v": rng.randf_range(-0.1, 0.1),
		})
		_smoke_mm.set_instance_color(SMOKE_PUFFS + j, DUST_TONES[j % DUST_TONES.size()])


func _build_sparks(rng: RandomNumberGenerator) -> void:
	_spark_mm.instance_count = SPARKS
	for i: int in SPARKS:
		var az: float = rng.randf() * TAU
		var el: float = deg_to_rad(rng.randf_range(25.0, 85.0))
		var speed: float = rng.randf_range(4.0, 11.0)
		_sparks.append({
			"p": Vector3(rng.randf_range(-0.25, 0.25), rng.randf_range(0.1, 0.35), rng.randf_range(-0.25, 0.25)),
			"v": Vector3(cos(az) * cos(el), sin(el), sin(az) * cos(el)) * speed,
			# Salen escalonadas: no todas a la vez desde un punto (eso es una estrella de dibujo).
			"start": rng.randf_range(0.0, 0.14) * rng.randf(),
			"life": rng.randf_range(0.7, 1.6),
			"heat": rng.randf_range(0.7, 1.0),
		})


func _build_debris(rng: RandomNumberGenerator) -> void:
	_debris_mm.instance_count = CLODS + SHARDS
	for i: int in CLODS + SHARDS:
		var shard: bool = i >= CLODS
		var az: float = rng.randf() * TAU
		var out: float = rng.randf_range(0.8, 3.8)
		var size: Vector3
		if shard:
			var l: float = rng.randf_range(0.1, 0.2)
			size = Vector3(l, rng.randf_range(0.015, 0.025), l * rng.randf_range(0.35, 0.7))
		else:
			var s: float = rng.randf_range(0.04, 0.11)
			size = Vector3(s * rng.randf_range(0.8, 1.3), s * rng.randf_range(0.6, 1.0), s * rng.randf_range(0.8, 1.3))
		_debris.append({
			"p": Vector3(rng.randf_range(-0.2, 0.2), 0.15, rng.randf_range(-0.2, 0.2)),
			"v": Vector3(cos(az) * out, rng.randf_range(3.0, 7.5), sin(az) * out),
			"basis": Basis(Vector3(rng.randf_range(-1.0, 1.0), rng.randf_range(-1.0, 1.0), rng.randf_range(-1.0, 1.0)).normalized(), rng.randf() * TAU),
			"axis": Vector3(rng.randf_range(-1.0, 1.0), rng.randf_range(-1.0, 1.0), rng.randf_range(-1.0, 1.0)).normalized(),
			"spin": rng.randf_range(8.0, 22.0),
			"size": size,
			"half_h": size.y * 0.5,
			"rest": false,
		})
		_debris_mm.set_instance_color(i, SHARD_TONE if shard else CLOD_TONES[i % CLOD_TONES.size()])


# --- Animación ------------------------------------------------------------------------------------

func _update(t: float, delta: float) -> void:
	_update_flash(t)
	_update_ember(t)
	_update_smoke(t)
	_update_sparks(t, delta)
	_update_debris(t, delta)


## Fogonazo: sube en un fotograma, cae exponencial y se corta en seco a flash_s.
func _update_flash(t: float) -> void:
	if warmup:
		_flash.visible = false
		return
	if t >= flash_s:
		_flash.visible = false
		return
	var k: float = exp(-t / (flash_s * 0.35))
	# Parpadeo de pólvora en los primeros fotogramas: luz viva, no un fundido limpio.
	var flicker: float = 0.85 + 0.15 * sin(t * 310.0)
	_flash.light_energy = FLASH_ENERGY * k * flicker
	_flash.visible = true


## Brasa: arranca al apagarse el fogonazo y se enfría despacio (cola ~2 s), con un titileo lento.
func _update_ember(t: float) -> void:
	if _ember == null:
		return
	var k: float = clampf(1.0 - t / EMBER_LIFE_S, 0.0, 1.0)
	_ember.light_energy = EMBER_ENERGY * k * k * (0.9 + 0.1 * sin(t * 23.0))
	_ember.visible = k > 0.0


func _update_smoke(t: float) -> void:
	for i: int in _puffs.size():
		var p: Dictionary = _puffs[i]
		var local: float = t - float(p["start"])
		if local <= 0.0:
			_smoke_mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3(p["p0"])))
			_smoke_mm.set_instance_custom_data(i, Color(p["seed"], 0.0, 0.0, 0.0))
			continue
		var drag: float = p["drag"]
		var pos: Vector3 = Vector3(p["p0"]) + Vector3(p["v0"]) * (1.0 - exp(-drag * local)) / drag
		pos += (Vector3.UP * float(p["rise"]) + Vector3(p["drift"])) * local
		# Crecimiento: rápido en el estallido, y sigue abriéndose despacio mientras flota.
		var g: float = 1.0 - exp(-local / float(p["grow"]) * 0.35)
		var s: Vector2 = Vector2(p["s0"]).lerp(Vector2(p["s1"]), g) * (1.0 + 0.06 * local)
		var opacity: float = float(p["opacity"]) * clampf(local / 0.05, 0.0, 1.0)
		var fade_from: float = p["fade_from"]
		if t > fade_from:
			opacity *= 1.0 - smoothstep(fade_from, _life_s, t)
		var heat: float = float(p["heat"]) * exp(-local / float(p["cool_s"]))
		var spin: float = float(p["spin"]) + float(p["spin_v"]) * local
		_smoke_mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(s.x, s.y, 1.0)), pos))
		_smoke_mm.set_instance_custom_data(i, Color(p["seed"], opacity, heat, spin))


func _update_sparks(t: float, delta: float) -> void:
	for i: int in _sparks.size():
		var sp: Dictionary = _sparks[i]
		var start: float = sp["start"]
		var life: float = start + float(sp["life"])
		if t < start or t >= life:
			_spark_mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(0.0, -10.0, 0.0)))
			_spark_mm.set_instance_custom_data(i, Color(0.0, 0.0, 0.0, 0.0))
			continue
		var v: Vector3 = sp["v"]
		var pos: Vector3 = sp["p"]
		if delta > 0.0 and t - delta >= start:
			v.y -= GRAVITY * delta
			v *= 1.0 - minf(1.2 * delta, 0.5)
			pos += v * delta
			if pos.y < _floor_y(pos):
				pos.y = _floor_y(pos)
				v.y = -v.y * 0.3
				v.x *= 0.6
				v.z *= 0.6
			sp["v"] = v
			sp["p"] = pos
		var heat: float = float(sp["heat"]) * (1.0 - smoothstep(start, life, t))
		_spark_mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, pos))
		_spark_mm.set_instance_custom_data(i, Color(v.x, v.y, v.z, heat))


func _update_debris(t: float, delta: float) -> void:
	var sink: float = clampf((t - (_life_s - SINK_S)) / SINK_S, 0.0, 1.0)
	for i: int in _debris.size():
		var d: Dictionary = _debris[i]
		var pos: Vector3 = d["p"]
		var bs: Basis = d["basis"]
		var half_h: float = d["half_h"]
		if delta > 0.0 and not bool(d["rest"]):
			# Dos subpasos: a 60 fps un terrón a 8 m/s cruza la losa en un fotograma.
			var h: float = delta * 0.5
			for _step: int in 2:
				var v: Vector3 = d["v"]
				v.y -= GRAVITY * h
				pos += v * h
				bs = Basis(Vector3(d["axis"]), float(d["spin"]) * h) * bs
				var floor_y: float = _floor_y(pos) + half_h
				if pos.y < floor_y and v.y < 0.0:
					pos.y = floor_y
					# Rebote seco: poca restitución, mucha fricción, el giro se muere.
					v = Vector3(v.x * 0.45, -v.y * 0.22, v.z * 0.45)
					d["spin"] = float(d["spin"]) * 0.35
					if absf(v.y) < 0.6:
						d["rest"] = true
						v = Vector3.ZERO
						# Se asienta tumbado: conserva el giro en Y, aplana el resto.
						var yaw: float = bs.get_euler().y
						bs = Basis(Vector3.UP, yaw)
				d["v"] = v
				if bool(d["rest"]):
					break
			d["p"] = pos
			d["basis"] = bs
		var draw_pos: Vector3 = pos - Vector3.UP * (half_h * 2.2 * sink)
		_debris_mm.set_instance_transform(i, Transform3D(bs.scaled_local(Vector3(d["size"])), draw_pos))


## Altura del suelo en coordenadas locales: losa abierta (0) bajo la explosión, losas tapadas alrededor.
func _floor_y(pos: Vector3) -> float:
	return 0.0 if absf(pos.x) < 1.0 and absf(pos.z) < 1.0 else 0.05


# --- Utilidades -----------------------------------------------------------------------------------

## Terrón irregular de diámetro ~1: icosaedro con los vértices desplazados y caras planas.
static func _make_chunk_mesh(rng: RandomNumberGenerator) -> ArrayMesh:
	var g: float = (1.0 + sqrt(5.0)) * 0.5
	var raw: Array[Vector3] = [
		Vector3(-1, g, 0), Vector3(1, g, 0), Vector3(-1, -g, 0), Vector3(1, -g, 0),
		Vector3(0, -1, g), Vector3(0, 1, g), Vector3(0, -1, -g), Vector3(0, 1, -g),
		Vector3(g, 0, -1), Vector3(g, 0, 1), Vector3(-g, 0, -1), Vector3(-g, 0, 1),
	]
	var verts: Array[Vector3] = []
	for v: Vector3 in raw:
		verts.append(v.normalized() * 0.5 * rng.randf_range(0.7, 1.15))
	var faces: Array[Vector3i] = [
		Vector3i(0, 11, 5), Vector3i(0, 5, 1), Vector3i(0, 1, 7), Vector3i(0, 7, 10), Vector3i(0, 10, 11),
		Vector3i(1, 5, 9), Vector3i(5, 11, 4), Vector3i(11, 10, 2), Vector3i(10, 7, 6), Vector3i(7, 1, 8),
		Vector3i(3, 9, 4), Vector3i(3, 4, 2), Vector3i(3, 2, 6), Vector3i(3, 6, 8), Vector3i(3, 8, 9),
		Vector3i(4, 9, 5), Vector3i(2, 4, 11), Vector3i(6, 2, 10), Vector3i(8, 6, 7), Vector3i(9, 8, 1),
	]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	for f: Vector3i in faces:
		# Orden horario visto desde fuera (convención de Godot para la cara frontal).
		st.add_vertex(verts[f.x])
		st.add_vertex(verts[f.z])
		st.add_vertex(verts[f.y])
	st.generate_normals()
	return st.commit()
