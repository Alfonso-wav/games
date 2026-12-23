class_name FlagPlantDust
extends Node3D
## Golpe de polvo bajo y radial + grumos de tierra al clavarse la bandera lanzada (T-405).
## Misma paleta y material que TileDust (vfx_soft, motas sin transparencia). Dura <= 0,45 s.
## Uso: `play_at(pos)` en la señal `flag_impacted` (pos = punto de clavado, mundo). Reentrante:
## cada llamada reinicia las motas. Se anima en _process (se congela con la pausa).

const DUST_LIGHT: Color = Color("#EBD9B4")  # pal_tile_open (como TileDust)
const DUST_DARK: Color = Color("#CDB98C")  # pal_tile_open_side
const DUST_COUNT: int = 10
const CHUNK_COUNT: int = 5
const POOL_SIZE: int = DUST_COUNT + CHUNK_COUNT
const DUST_LIFE_S: float = 0.4
const CHUNK_LIFE_S: float = 0.42
const GRAVITY: float = 9.8
const BOX_H: float = 0.3  # alto de la malla base (la losa del box mide 1 x 0,3 x 1)

var _rng := RandomNumberGenerator.new()
var _origin: PackedVector3Array = PackedVector3Array()
var _velocity: PackedVector3Array = PackedVector3Array()
var _spin: PackedFloat32Array = PackedFloat32Array()
var _size: PackedFloat32Array = PackedFloat32Array()
var _life: PackedFloat32Array = PackedFloat32Array()
var _age: float = -1.0  # <0 = inactivo
## T-629.7: escala de las piezas del nivel (GameConfig.piece_scale). Se escala el nodo: motas, alturas y
## gravedad local siguen a la losa (la posición de clavado es global y no cambia).
var piece_scale: float = 1.0
@onready var _mm: MultiMesh = ($Dust as MultiMeshInstance3D).multimesh


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_rng.randomize()
	piece_scale = GameState.config.piece_scale
	scale = Vector3.ONE * piece_scale
	_origin.resize(POOL_SIZE)
	_velocity.resize(POOL_SIZE)
	_spin.resize(POOL_SIZE)
	_size.resize(POOL_SIZE)
	_life.resize(POOL_SIZE)
	_mm.instance_count = POOL_SIZE
	_mm.custom_aabb = AABB(Vector3(-2.0, -0.5, -2.0), Vector3(4.0, 2.0, 4.0))
	for i: int in POOL_SIZE:
		_mm.set_instance_color(i, DUST_LIGHT if i % 2 == 0 else DUST_DARK)
	_hide_all()
	set_process(false)


## Dispara el efecto en `pos` (mundo, a ras de la losa). Se puede llamar a cualquier ritmo.
func play_at(pos: Vector3) -> void:
	global_position = pos
	for i: int in DUST_COUNT:
		# Polvo: sale a ras, reparto radial; velocidad horizontal que se frena con la edad.
		var ang: float = (float(i) + _rng.randf_range(-0.3, 0.3)) / DUST_COUNT * TAU
		var speed: float = _rng.randf_range(0.5, 0.9)
		_origin[i] = Vector3(0.0, 0.015, 0.0)
		_velocity[i] = Vector3(cos(ang), 0.0, sin(ang)) * speed
		_size[i] = _rng.randf_range(0.08, 0.14)
		_life[i] = _rng.randf_range(0.3, DUST_LIFE_S)
		_spin[i] = 0.0
	for j: int in CHUNK_COUNT:
		var i: int = DUST_COUNT + j
		var ang: float = _rng.randf_range(0.0, TAU)
		var out: float = _rng.randf_range(0.35, 0.7)
		_origin[i] = Vector3(cos(ang), 0.0, sin(ang)) * 0.04 + Vector3.UP * 0.02
		_velocity[i] = Vector3(cos(ang) * out, _rng.randf_range(1.1, 1.7), sin(ang) * out)  # sube 6-15 cm
		_size[i] = _rng.randf_range(0.02, 0.04)
		_life[i] = CHUNK_LIFE_S
		_spin[i] = _rng.randf_range(-12.0, 12.0)
	_age = 0.0
	set_process(true)
	_update(0.0)


func _process(delta: float) -> void:
	if _age < 0.0:
		set_process(false)
		return
	_age += delta
	if _age >= DUST_LIFE_S + 0.05:
		_age = -1.0
		_hide_all()
		set_process(false)
		return
	_update(_age)


func _update(t: float) -> void:
	for i: int in DUST_COUNT:
		if t >= _life[i]:
			StudioTween.hide_instance(_mm, i)
			continue
		var f: float = t / _life[i]
		# Frenada: desplazamiento = v * t * (1 - 0,5 f). Crece al principio y se encoge al final.
		var pos: Vector3 = _origin[i] + _velocity[i] * t * (1.0 - 0.5 * f)
		var s: float = _size[i] * (0.6 + 1.6 * f) * clampf((1.0 - f) / 0.35, 0.0, 1.0)
		_mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(s, s, s)), pos))
	for j: int in CHUNK_COUNT:
		var i: int = DUST_COUNT + j
		if t >= _life[i]:
			StudioTween.hide_instance(_mm, i)
			continue
		var pos: Vector3 = _origin[i] + _velocity[i] * t + Vector3.DOWN * (0.5 * GRAVITY * t * t)
		pos.y = maxf(pos.y, _origin[i].y)
		var k: float = clampf((_life[i] - t) / (0.25 * _life[i]), 0.0, 1.0)
		var s: float = StudioTween.safe_scale(_size[i] * k)
		var basis := Basis(Vector3.UP, _spin[i] * t).scaled(Vector3(s, s / BOX_H, s))
		_mm.set_instance_transform(i, Transform3D(basis, pos))


func _hide_all() -> void:
	for i: int in POOL_SIZE:
		StudioTween.hide_instance(_mm, i)
