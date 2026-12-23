class_name TileDust
extends Node3D
## Polvillo al abrir una losa y destello en la punta de la vara (brief VFX §D, v1.1, T-012).
## Un único MultiMesh compartido con un anillo de 200 motas: cada losa abierta emite una ráfaga de
## motas en su posición, con tope de 20 ráfagas por cascada (las demás losas se abren sin polvo).
## «Cascada» = el tramo entre dos `tile_probed`. Escucha `Events` y no emite nada. Se anima en
## _process, así que se congela con la pausa; `board_reset` apaga todo al instante.
## El destello de la vara es un único quad billboard que se reutiliza en cada `tile_probed`.

const DUST_LIGHT: Color = Color("#EBD9B4")  # pal_tile_open
const DUST_DARK: Color = Color("#CDB98C")  # pal_tile_open_side
const POOL_SIZE: int = 200
const MOTES_PER_BURST: int = 8
const MAX_BURSTS_PER_CASCADE: int = 20
const LIFE_MIN_S: float = 0.35
const LIFE_MAX_S: float = 0.45
const GRAVITY: float = 9.8
const ROD_TIP_FLASH_S: float = 0.12
const ROD_TIP_SIZE_M: float = 0.9

var _geometry: BoardGeometry
var _open_top_y: float = 0.0
var _covered_top_y: float = 0.05
## Media losa visible (board.tile_visual_size_m / 2): las motas salen de las juntas.
var _half_visual_m: float = 0.95
var _rng := RandomNumberGenerator.new()
var _next: int = 0
var _bursts_this_cascade: int = 0
var _max_bursts_alive: int = 30
var _clock: float = 0.0
## Instante (en _clock) en que termina cada ráfaga viva.
var _burst_ends: Array[float] = []
var _flash_t: float = 1.0
var _flash_pos: Vector3 = Vector3.ZERO
## Por mota: posición inicial, velocidad, edad (<0 = libre), vida y tamaño.
var _origin: PackedVector3Array = PackedVector3Array()
var _velocity: PackedVector3Array = PackedVector3Array()
var _age: PackedFloat32Array = PackedFloat32Array()
var _life: PackedFloat32Array = PackedFloat32Array()
var _size: PackedFloat32Array = PackedFloat32Array()
var _any_alive: bool = false
## T-629.7: escala de las piezas del nivel (GameConfig.piece_scale; 1 con la losa de 2 m). Escala la altura
## del salto, el desvío, el tamaño de las motas, la gravedad y el destello; la posición no (es del mundo).
var piece_scale: float = 1.0

@onready var _dust_mm: MultiMesh = ($Dust as MultiMeshInstance3D).multimesh
@onready var _flash_mm: MultiMesh = ($RodFlash as MultiMeshInstance3D).multimesh


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # se anima en _process (F6)
	_rng.randomize()
	var config: GameConfig = GameState.config
	piece_scale = config.piece_scale
	_geometry = config.make_geometry()
	_open_top_y = config.get_float("board", "open_top_y_m", _open_top_y)
	_covered_top_y = config.get_float("board", "covered_top_y_m", _covered_top_y)
	_half_visual_m = 0.5 * config.get_float("board", "tile_visual_size_m", 2.0 * _half_visual_m)
	# Spec §13 n.º 9: como mucho tile_dust_max_simultaneous ráfagas a la vez; las que sobran no se emiten.
	_max_bursts_alive = config.get_int("vfx", "tile_dust_max_simultaneous", _max_bursts_alive)
	_origin.resize(POOL_SIZE)
	_velocity.resize(POOL_SIZE)
	_age.resize(POOL_SIZE)
	_life.resize(POOL_SIZE)
	_size.resize(POOL_SIZE)
	_age.fill(-1.0)
	_dust_mm.instance_count = POOL_SIZE
	var bounds := AABB(Vector3(-20.0, -1.0, -20.0), Vector3(40.0, 4.0, 40.0))
	_dust_mm.custom_aabb = bounds
	_flash_mm.instance_count = 1
	_flash_mm.custom_aabb = bounds
	for i: int in POOL_SIZE:
		_dust_mm.set_instance_color(i, DUST_LIGHT if i % 2 == 0 else DUST_DARK)
		_hide_mote(i)
	_hide_flash()
	Events.board_reset.connect(_on_board_reset)
	Events.tile_probed.connect(_on_tile_probed)
	Events.tile_opened.connect(_on_tile_opened)


func _process(delta: float) -> void:
	_clock += delta
	if _any_alive:
		_any_alive = false
		for i: int in POOL_SIZE:
			if _age[i] < 0.0:
				continue
			_age[i] += delta
			if _age[i] >= _life[i]:
				_age[i] = -1.0
				_hide_mote(i)
				continue
			_any_alive = true
			var t: float = _age[i]
			var pos: Vector3 = _origin[i] + _velocity[i] * t + Vector3.DOWN * (0.5 * GRAVITY * piece_scale * t * t)
			pos.y = maxf(pos.y, _origin[i].y)
			# Se encogen en el último 30 % de su vida.
			var k: float = clampf((_life[i] - t) / (0.3 * _life[i]), 0.0, 1.0)
			var s: float = StudioTween.safe_scale(_size[i] * k)
			_dust_mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * s), pos))
	if _flash_t < 1.0:
		_flash_t = minf(_flash_t + delta / ROD_TIP_FLASH_S, 1.0)
		if _flash_t >= 1.0:
			_hide_flash()
		else:
			var size: float = piece_scale * lerpf(0.25, ROD_TIP_SIZE_M, 1.0 - pow(1.0 - _flash_t, 2.0))
			_flash_mm.set_instance_transform(0, Transform3D(Basis.from_scale(Vector3.ONE * size), _flash_pos))
			_flash_mm.set_instance_custom_data(0, Color(0.0, 0.9 * (1.0 - _flash_t), 0.0, 0.0))


func _on_board_reset() -> void:
	_bursts_this_cascade = 0
	_burst_ends.clear()
	_age.fill(-1.0)
	for i: int in POOL_SIZE:
		_hide_mote(i)
	_any_alive = false
	_hide_flash()


## Cada impacto de la vara empieza una cascada nueva (se reinicia el tope) y dispara el destello.
## El destello sale a la altura de la punta de la vara: la cara superior de la losa tapada.
func _on_tile_probed(cell: Vector2i) -> void:
	_bursts_this_cascade = 0
	_flash_pos = _geometry.cell_to_world(cell) + Vector3.UP * _covered_top_y
	_flash_t = 0.0


func _on_tile_opened(cell: Vector2i, _number: int) -> void:
	if _bursts_this_cascade >= MAX_BURSTS_PER_CASCADE:
		return
	var kept: Array[float] = []
	for end_s: float in _burst_ends:
		if end_s > _clock:
			kept.append(end_s)
	_burst_ends = kept
	if _burst_ends.size() >= _max_bursts_alive:
		return
	_bursts_this_cascade += 1
	_burst_ends.append(_clock + LIFE_MAX_S)
	var center: Vector3 = _geometry.cell_to_world(cell) + Vector3.UP * _open_top_y
	for n: int in MOTES_PER_BURST:
		# Las motas saltan desde las juntas (borde de la losa visible), sin llegar a las esquinas.
		var h: float = _half_visual_m
		var edge: float = _rng.randf_range(-0.95, 0.95) * h
		var side: int = _rng.randi_range(0, 3)
		var offset: Vector3 = Vector3(edge, 0.0, h) if side == 0 else \
				Vector3(edge, 0.0, -h) if side == 1 else \
				Vector3(h, 0.0, edge) if side == 2 else Vector3(-h, 0.0, edge)
		var rise: float = _rng.randf_range(1.6, 2.4)  # v0: altura = v0² / 2g ≈ 0,13-0,29 m
		var drift: Vector3 = Vector3(_rng.randf_range(-0.4, 0.4), 0.0, _rng.randf_range(-0.4, 0.4))
		_spawn(center + offset + Vector3.UP * 0.01 * piece_scale, (Vector3.UP * rise + drift) * piece_scale,
				_rng.randf_range(0.05, 0.1) * piece_scale)


func _spawn(pos: Vector3, vel: Vector3, size: float) -> void:
	# Ranura libre a partir del puntero circular.
	for k: int in POOL_SIZE:
		var i: int = (_next + k) % POOL_SIZE
		if _age[i] < 0.0:
			_next = (i + 1) % POOL_SIZE
			_origin[i] = pos
			_velocity[i] = vel
			_age[i] = 0.0
			_life[i] = _rng.randf_range(LIFE_MIN_S, LIFE_MAX_S)
			_size[i] = size
			_any_alive = true
			return


func _hide_mote(i: int) -> void:
	StudioTween.hide_instance(_dust_mm, i)


func _hide_flash() -> void:
	_flash_t = 1.0
	StudioTween.hide_instance(_flash_mm, 0)
	_flash_mm.set_instance_custom_data(0, Color(0.0, 0.0, 0.0, 0.0))
