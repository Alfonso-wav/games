@tool
extends McpTestSuite
## Dos marchas de la cojera (T-037.A6g) sobre MoleGears (lógica pura) y su uso en Mole._apply_velocity.
## Datos: character_v31 de board.json (copia de las claves activas de character); se prueban mezclándolos en character sin tocar el fichero.

const STEP_S := 1.0 / 60.0

var _config: GameConfig
var _v31: GameConfig
var _had_action: bool = false
var _mole: Mole


func suite_name() -> String:
	return "mole_gears"


func setup() -> void:
	_config = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(GameConfig.DEFAULT_PATH))
	var character: Dictionary = data["character"]
	for key: String in (data["character_v31"] as Dictionary):
		character[key] = data["character_v31"][key]
	_v31 = GameConfig.new()
	_v31.apply(data)
	var gears := MoleGears.from_config(_v31)
	_had_action = gears != null and InputMap.has_action(gears.fast_action)


func teardown() -> void:
	if is_instance_valid(_mole):
		_mole.free()
	var gears := MoleGears.from_config(_v31)
	if gears != null and not _had_action and InputMap.has_action(gears.fast_action):
		InputMap.erase_action(gears.fast_action)


func _gears() -> MoleGears:
	return MoleGears.from_config(_v31)


func _in_gap(gears: MoleGears, speed: float) -> bool:
	return speed > gears.slow_speed + 0.001 and speed < gears.fast_speed - 0.001


func test_v31_active_gears_read_data() -> void:
	# T-049y-z: v31 activo; character ya trae gait_mode two_gears (antes v2 sin marchas).
	var live := MoleGears.from_config(_config)
	assert_true(live != null, "character (v31 activo) con gait_mode two_gears")
	var gears := _gears()
	assert_true(gears != null, "character_v31.gait_mode = two_gears")
	if gears == null:
		return
	var src: Dictionary = _config.get_section("character_v31")
	assert_eq(gears.slow_speed, float(src["slow_speed_mps"]))
	assert_eq(gears.fast_speed, float(src["fast_speed_mps"]))
	assert_eq(gears.blend_s, float(src["gear_blend_s"]))
	assert_true(gears.blend_s >= 0.2 and gears.blend_s <= 0.3, "Cambio de marcha corto (0,2-0,3 s): %.2f" % gears.blend_s)
	assert_true(_config.get_bool("animation_v31", "active", false), "animation_v31 ACTIVO (T-049y-z)")
	if live != null:
		assert_eq(live.slow_speed, gears.slow_speed, "character y character_v31 con la misma marcha lenta")
		assert_eq(live.fast_speed, gears.fast_speed, "character y character_v31 con la misma marcha rápida")


func test_no_target_speed_in_gap() -> void:
	# Ninguna combinación de entrada pide una velocidad del hueco: solo slow o fast.
	var gears := _gears()
	var bad: Array = []
	for i: int in 101:
		var m: float = float(i) / 100.0
		for was_fast: bool in [false, true]:
			for held: bool in [false, true]:
				for stick: bool in [false, true]:
					var speed: float = gears.target_speed(gears.select_fast(was_fast, m, held, stick))
					if _in_gap(gears, speed) or (speed != gears.slow_speed and speed != gears.fast_speed):
						bad.append([m, was_fast, held, stick, speed])
	assert_eq(bad.size(), 0, "Velocidades objetivo en el hueco: %s" % [bad.slice(0, 5)])


func test_shift_crosses_gap_without_stopping() -> void:
	# Mole real: de lenta a rápida y vuelta, el módulo cruza el hueco sin pararse y en ~gear_blend_s.
	var gears := _gears()
	_mole = Mole.new()
	_mole._load_tuning(_v31)
	assert_true(InputMap.has_action(gears.fast_action), "Acción de apurarse registrada")
	var frames_limit: int = ceili(gears.blend_s / STEP_S) + 1
	for pair: Array in [[gears.slow_speed, gears.fast_speed], [gears.fast_speed, gears.slow_speed]]:
		_mole.velocity = Vector3(float(pair[0]), 0.0, 0.0)
		var target := Vector3(float(pair[1]), 0.0, 0.0)
		var in_gap: int = 0
		var previous: float = float(pair[0])
		var stalled: bool = false
		for i: int in 120:
			_mole._apply_velocity(target, STEP_S)
			var speed: float = Vector2(_mole.velocity.x, _mole.velocity.z).length()
			if _in_gap(gears, speed):
				in_gap += 1
				stalled = stalled or absf(speed - previous) < 0.001
			previous = speed
		assert_true(in_gap > 1, "%.2f -> %.2f: la mezcla dura varios frames (%d)" % [pair[0], pair[1], in_gap])
		assert_true(in_gap <= frames_limit, "%.2f -> %.2f: %d frames en el hueco (máx %d)" % [pair[0], pair[1], in_gap, frames_limit])
		assert_false(stalled, "%.2f -> %.2f: la velocidad no se para en el hueco" % [pair[0], pair[1]])
		assert_true(absf(previous - float(pair[1])) < 0.001, "Llega a la marcha: %.3f" % previous)


func test_stick_hysteresis() -> void:
	var gears := _gears()
	var enter: float = gears.stick_fast_enter
	var exit: float = gears.stick_fast_exit
	assert_true(exit < enter, "Histéresis: exit %.2f < enter %.2f" % [exit, enter])
	assert_false(gears.select_fast(false, enter - 0.01, false, true), "Bajo enter sigue lenta")
	assert_true(gears.select_fast(false, enter, false, true), "En enter sube")
	assert_true(gears.select_fast(true, exit + 0.01, false, true), "Entre exit y enter se queda rápida")
	assert_false(gears.select_fast(true, exit - 0.01, false, true), "Bajo exit baja")
	# Un stick que tiembla dentro de la banda no cambia de marcha.
	var mid: float = (enter + exit) * 0.5
	for start: bool in [false, true]:
		var fast: bool = start
		var changes: int = 0
		for i: int in 60:
			var m: float = mid + (0.03 if i % 2 == 0 else -0.03)
			var next: bool = gears.select_fast(fast, m, false, true)
			changes += 1 if next != fast else 0
			fast = next
		assert_eq(changes, 0, "Sin cambios de marcha con el stick temblando en la banda (desde %s)" % start)
	# Teclado: lenta a fondo; rápida solo apurándose (también con mando).
	assert_false(gears.select_fast(false, 1.0, false, false), "Teclado sin apurarse: lenta")
	assert_true(gears.select_fast(false, 1.0, true, false), "Teclado apurándose: rápida")
	assert_true(gears.select_fast(false, 0.5, true, true), "Mando con la tecla: rápida")


func test_min_walk_speed_does_not_create_sustained_speed_below_slow() -> void:
	# min_walk_speed_mps (0,62) no lo lee ningún script: en two_gears la mínima efectiva es slow_speed.
	var gears := _gears()
	var src: Dictionary = _config.get_section("character_v31")
	var min_walk: float = float(src["min_walk_speed_mps"])
	assert_true(min_walk <= gears.slow_speed + 0.0001, "min_walk_speed_mps (%.2f) <= slow_speed_mps (%.2f)" % [min_walk, gears.slow_speed])
	var bad: Array = []
	for i: int in 101:
		var m: float = float(i) / 100.0
		for was_fast: bool in [false, true]:
			for held: bool in [false, true]:
				for stick: bool in [false, true]:
					var speed: float = gears.target_speed(gears.select_fast(was_fast, m, held, stick))
					if speed < gears.slow_speed - 0.0001:
						bad.append(speed)
	assert_eq(bad.size(), 0, "Ninguna velocidad objetivo sostenida por debajo de la lenta (p. ej. 0,62-0,65)")
	# Por debajo de la lenta solo se pasa en arranque/frenada (in_gear_zone false → aceleración normal).
	assert_false(gears.in_gear_zone(min_walk) and min_walk < gears.slow_speed - 0.001, "0,62 no cuenta como marcha")
