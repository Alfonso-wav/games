class_name OroxEyeController
extends Node
## T-240 (spec design/specs/orox_v3_eyes.md, datos game/data/orox/orox_eyes.json): estados de los ojos neón de Orox v3.
##
## Lee el reposo de cada canal UNA vez (iris_energy, core_energy, core_scale y energía de las luces) y cada fotograma
## escribe  mostrado = clamp(reposo × mult_estado × comp_distancia × (1+presión) × pico × respiración, límites) × tic.
## Reentrada (§3.4): los objetivos son absolutos sobre el reposo guardado; las transiciones salen del valor visible
## (smoothstep en enter_s); el reloj de fase de la respiración es único y nunca se reinicia; board_reset deja idle en
## el mismo fotograma. El tic (OroxEyeTic, solo ojo L y su luz) se multiplica al final: este nodo le pone
## external_driver = true para que el tic solo mueva el blend shape y lea su factor de current_factor().
##
## Fuentes de estado reales: MoleAnimator.state_changed / marker_reached y el bus Events (board_reset, pausa,
## mirada, apagón de derrota, cine, mine_exploded). Con material v2 (StandardMaterial3D) no aplica nada ni da error.

## Rampa entre dos valores con suavizado smoothstep (o lineal). Siempre sale del valor visible.
class Glide:
	var from: float = 0.0
	var to: float = 0.0
	var t: float = 0.0
	var dur: float = 0.0
	var smooth: bool = true

	func _init(v: float = 0.0, use_smooth: bool = true) -> void:
		from = v
		to = v
		smooth = use_smooth

	func value() -> float:
		if dur <= 0.0 or t >= dur:
			return to
		var k: float = t / dur
		if smooth:
			k = k * k * (3.0 - 2.0 * k)
		return lerpf(from, to, k)

	func go(target: float, seconds: float) -> void:
		from = value()
		to = target
		t = 0.0
		dur = maxf(seconds, 0.0)

	func snap(v: float) -> void:
		from = v
		to = v
		t = 0.0
		dur = 0.0

	func step(dt: float) -> void:
		if t < dur:
			t = minf(t + dt, dur)


const ACTION_STATES: Array[StringName] = [&"probe", &"flag", &"flag_v5", &"unflag"]
const CH_IRIS: StringName = &"iris"
const CH_CORE: StringName = &"core"
const CH_SCALE: StringName = &"scale"
const CH_LIGHT: StringName = &"light"

## Tabla de valores (spec §4–§6). Copia sincronizada de design/data/orox_eyes.json (test_smoke).
@export_file("*.json") var data_path: String = "res://data/orox/orox_eyes.json"
## Tic del ojo L. Vacío: busca un OroxEyeTic hermano.
@export var tic: OroxEyeTic
## Animador de Orox (state_changed, marker_reached). Vacío: el del Mole padre.
@export var animator: MoleAnimator
## Punto para medir la distancia a la cámara. Vacío: la malla del ojo L.
@export var head: Node3D
## Zumbido base (orox_eye_hum_01) y capa de presión (orox_eye_hum_02). Opcionales; los cablea T-209.5.
@export var hum_player: AudioStreamPlayer3D
@export var hum_layer_player: AudioStreamPlayer3D
## >= 0 fija la distancia cámara-cabeza (tests y cine). < 0: la mide cada fotograma.
@export var distance_override_m: float = -1.0
## Uniform del tamaño del núcleo en orox_eye.gdshader.
@export var core_scale_uniform: StringName = &"core_scale"
@export var enabled: bool = true
## T-354: avisa (push_warning) si bind() no encuentra ningun material conducible (ojos v2 o sin tic). Los tests del
## camino negativo la apagan para no ensuciar la salida (L-294).
@export var warn_no_eyes: bool = true

## Presión 0..1. Por defecto PressureMeter.display_pressure() (/root/Audio/PressureMeter); los tests la sustituyen.
var pressure_source: Callable = Callable()

var _data: Dictionary = {}
var _states: Dictionary = {}
var _bound: bool = false
## T-354: true si el ultimo bind() no dejo ningun ojo conducible (el controlador no hace nada). Dato, no solo aviso.
var last_bind_empty: bool = false
var _state: StringName = &"idle"
# Ojos: [{mesh, material, iris(bool), core(bool), scale(bool), rest_iris, rest_core, rest_scale, is_tic}]
var _eyes: Array[Dictionary] = []
# Luces: [{light, rest, is_tic}]
var _lights: Array[Dictionary] = []

var _mult: Dictionary = {}
var _breath_hz := Glide.new(0.25)
var _breath_amp_halo := Glide.new(0.06)
var _breath_amp_core := Glide.new(0.06)
var _phase: float = 0.0
## T-341 (D-034 a): ganancia del latido (1 = pulso, 0 = brillo fijo). Escala la respiración y el tic del ojo.
## Avanza también en pausa (el ajuste se cambia ahí) y no la toca on_board_reset: es una preferencia.
var _pulse_gain := Glide.new(1.0)
var _pulse_on: bool = true
var _press_gate := Glide.new(1.0)
var _cine: bool = false
var _paused: bool = false
var _exploded: bool = false

var _spike_from: float = 1.0
var _spike_peak: float = 1.0
var _spike_t: float = -1.0
var _spike_attack: float = 0.0
var _spike_release: float = 0.0

var _blackout: bool = false
var _seq_t: float = -1.0
var _fallback_left: float = -1.0

var _hum_state_db := Glide.new(0.0)
var _hum_pitch := Glide.new(1.0)
var _look_db := Glide.new(0.0)
var _pause_db := Glide.new(0.0)
var _blackout_db := Glide.new(0.0, false)
var _last_breath: float = 1.0
# T-274: la derrota nueva (OroxDefeatSequence) manda sobre los ojos. _power_override >= 0 multiplica los canales tras
# el clamp (0 = apagados, 2.0 = pico del crepitar); -1 = sin override. _defeat_external apaga la ruta antigua (apagón
# + secuencia de claves + crepitar propio) para que el crepitar suene una sola vez.
var _defeat_external: bool = false
## T-343: dB del zumbido al volver la imagen en la derrota de Orox (0 = vuelve como antes).
var _defeat_hum_after_db: float = 0.0
var _power_override: float = -1.0
var _crackle_played: bool = false

## T-346: espera (ms) en _exit_tree para que el AudioServer libere los playbacks del zumbido.
const HUM_RELEASE_WAIT_MS := 150


func _init() -> void:
	for ch: StringName in [CH_IRIS, CH_CORE, CH_SCALE, CH_LIGHT]:
		_mult[ch] = Glide.new(1.0)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if _data.is_empty():
		var d: Variant = JsonFile.load_dictionary(data_path, "OroxEyeController")
		if d is Dictionary:
			load_data(d)
	bind()
	_connect_sources()
	_setup_hum()
	var gs: Node = get_node_or_null("/root/GameState")
	if gs != null and "eye_pulse_enabled" in gs:
		set_pulse_enabled(bool(gs.get("eye_pulse_enabled")), true)


func _exit_tree() -> void:
	restore()
	var stopped_hum := false
	for pl: AudioStreamPlayer3D in [hum_player, hum_layer_player]:
		if pl != null:
			pl.stop()
			stopped_hum = stopped_hum or pl.stream != null
	# T-346: al salir, el AudioServer borra el playback parado en su siguiente paso de mezcla (hilo propio).
	# Si el proceso termina antes, el Ogg del zumbido queda vivo («resources still in use», 8 fugas de
	# ObjectDB, ~50 % de las salidas). Una espera corta deja pasar ese paso. Solo en la salida real
	# (con stream asignado), y es reentrante: con el player ya parado es una espera sin efecto.
	if stopped_hum:
		OS.delay_msec(HUM_RELEASE_WAIT_MS)


## Carga la tabla (los tests pasan el diccionario ya leído). Deja el estado idle sin transición.
func load_data(d: Dictionary) -> void:
	_data = d
	_states = d.get("states", {})
	_snap_to_state(&"idle")


## Captura el reposo una sola vez. Idempotente.
func bind() -> void:
	if _bound:
		return
	_bound = true
	if tic == null:
		var parent: Node = get_parent()
		if parent != null:
			for c: Node in parent.get_children():
				if c is OroxEyeTic:
					tic = c
					break
	if animator == null:
		var p: Node = get_parent()
		if p != null and "animator" in p and p.get("animator") is MoleAnimator:
			animator = p.get("animator")
	if tic == null:
		_report_bind_empty("sin OroxEyeTic")
		return
	tic.resolve()
	tic.restore()
	var drives_shader: bool = false
	for i: int in tic.eye_count():
		var mesh: MeshInstance3D = tic.get_eye_mesh(i)
		var mat: Material = tic.get_eye_material(i)
		var rest: Dictionary = tic.get_eye_rest(i)
		var rec: Dictionary = {"mesh": mesh, "material": mat, "iris": false, "core": false, "scale": false,
				"rest_iris": 0.0, "rest_core": 0.0, "rest_scale": 1.0, "is_tic": i == 0}
		if mat is ShaderMaterial:
			var sm := mat as ShaderMaterial
			if rest.has(tic.iris_energy_uniform):
				rec["iris"] = true
				rec["rest_iris"] = float(rest[tic.iris_energy_uniform])
			if rest.has(tic.core_energy_uniform):
				rec["core"] = true
				rec["rest_core"] = float(rest[tic.core_energy_uniform])
			if OroxEyeTic.shader_has_uniform(sm, core_scale_uniform):
				rec["scale"] = true
				rec["rest_scale"] = OroxEyeTic.shader_uniform_rest(sm, core_scale_uniform, 1.0)
			drives_shader = drives_shader or rec["iris"] or rec["core"] or rec["scale"]
		_eyes.append(rec)
	if not drives_shader:
		# v2 o sin uniforms: no se toca nada y el tic sigue a su aire (spec §10).
		_eyes.clear()
		_report_bind_empty("ningun ojo con uniforms iris_energy/core_energy/core_scale (material v2?)")
		return
	last_bind_empty = false
	tic.external_driver = true
	var tic_lights: Array[Light3D] = tic.get_lights()
	var seen: Dictionary = {}
	for l: Light3D in tic_lights:
		if is_instance_valid(l):
			seen[l] = true
			_lights.append({"light": l, "rest": l.light_energy, "is_tic": true})
	for rec: Dictionary in _eyes:
		var mesh: MeshInstance3D = rec["mesh"]
		if not is_instance_valid(mesh):
			continue
		for n: Node in mesh.find_children("*", "Light3D", true, false):
			var l := n as Light3D
			if l != null and not seen.has(l):
				seen[l] = true
				_lights.append({"light": l, "rest": l.light_energy, "is_tic": false})
	if head == null and not _eyes.is_empty():
		head = _eyes[0]["mesh"]


func _report_bind_empty(reason: String) -> void:
	last_bind_empty = true
	if warn_no_eyes:
		push_warning("OroxEyeController.bind(): sin ojos conducibles (%s); no se aplica nada." % reason)


func _connect_sources() -> void:
	if animator != null:
		if not animator.state_changed.is_connected(set_state):
			animator.state_changed.connect(set_state)
		if not animator.marker_reached.is_connected(on_marker):
			animator.marker_reached.connect(on_marker)
	var ev: Node = get_node_or_null("/root/Events")
	if ev == null:
		return
	var pairs: Array = [
		["board_reset", on_board_reset], ["game_paused", on_game_paused], ["game_resumed", on_game_resumed],
		["look_view_changed", on_look_changed], ["defeat_blackout_changed", on_blackout_changed],
		["cine_state_changed", on_cine_changed], ["mine_exploded", _on_mine_exploded],
		["eye_pulse_toggled", set_pulse_enabled],
	]
	for pair: Array in pairs:
		var sig: StringName = pair[0]
		var cb: Callable = pair[1]
		if ev.has_signal(sig) and not ev.is_connected(sig, cb):
			ev.connect(sig, cb)


func _setup_hum() -> void:
	var hum: Dictionary = _data.get("hum", {})
	for pl: AudioStreamPlayer3D in [hum_player, hum_layer_player]:
		if pl == null:
			continue
		pl.process_mode = Node.PROCESS_MODE_ALWAYS
		pl.unit_size = float(hum.get("unit_size", pl.unit_size))
		pl.max_distance = float(hum.get("max_distance_m", pl.max_distance))
		var clip: String = str(hum.get("base_clip" if pl == hum_player else "layer_clip", ""))
		if pl.stream == null and clip != "" and ResourceLoader.exists(clip):
			pl.stream = load(clip)
	_apply_hum()
	for pl: AudioStreamPlayer3D in [hum_player, hum_layer_player]:
		if pl != null and pl.stream != null and pl.is_inside_tree() and not pl.playing:
			pl.play()


# ---------------------------------------------------------------- estados y eventos

func _state_row(s: StringName) -> Dictionary:
	return _states.get(String(s), {})


func _snap_to_state(s: StringName) -> void:
	_state = s
	var row: Dictionary = _state_row(s)
	_mult[CH_IRIS].snap(float(row.get("iris_mult", 1.0)))
	_mult[CH_CORE].snap(float(row.get("core_mult", 1.0)))
	_mult[CH_SCALE].snap(float(row.get("core_scale", 1.0)))
	_mult[CH_LIGHT].snap(float(row.get("light_mult", 1.0)))
	_breath_hz.snap(float(row.get("breath_hz", 0.25)))
	_breath_amp_halo.snap(_row_amp(row, "breath_amp_halo"))
	_breath_amp_core.snap(_row_amp(row, "breath_amp_core"))
	_press_gate.snap(1.0 if _pressure_active_in(s) and not _cine else 0.0)
	_hum_state_db.snap(float(row.get("hum_db", 0.0)))
	_hum_pitch.snap(float(row.get("hum_pitch", 1.0)))


## Entrada de estado del animador. Estados que no están en la tabla se ignoran (no se inventan).
func set_state(s: StringName) -> void:
	if not _states.has(String(s)) or s == _state:
		return
	var prev: StringName = _state
	_state = s
	var row: Dictionary = _state_row(s)
	var secs: float = float(row.get("enter_s", _transition_default()))
	if ACTION_STATES.has(prev) and not ACTION_STATES.has(s) and not _exploded and secs > 0.0:
		secs = float(_data.get("action_return_s", secs))
	_mult[CH_IRIS].go(float(row.get("iris_mult", 1.0)), secs)
	_mult[CH_CORE].go(float(row.get("core_mult", 1.0)), secs)
	_mult[CH_SCALE].go(float(row.get("core_scale", 1.0)), secs)
	_mult[CH_LIGHT].go(float(row.get("light_mult", 1.0)), secs)
	_breath_hz.go(float(row.get("breath_hz", 0.25)), secs)
	_breath_amp_halo.go(_row_amp(row, "breath_amp_halo"), secs)
	_breath_amp_core.go(_row_amp(row, "breath_amp_core"), secs)
	_press_gate.go(1.0 if _pressure_active_in(s) and not _cine else 0.0, secs)
	var hum: Dictionary = _data.get("hum", {})
	var glide: float = float(hum.get("pitch_glide_s", 0.3))
	var pitch_glide: float = glide
	if s == &"defeat" or s == &"defeat_loop":
		pitch_glide = float((_data.get("defeat_sequence", {}) as Dictionary).get("hum_pitch_glide_s", 1.5))
	_hum_state_db.go(float(row.get("hum_db", 0.0)), glide)
	_hum_pitch.go(float(row.get("hum_pitch", 1.0)), pitch_glide)
	_update_tic_gate()


func _transition_default() -> float:
	return float((_data.get("transition", {}) as Dictionary).get("default_s", 0.35))


func _pressure_active_in(s: StringName) -> bool:
	var pp: Dictionary = _data.get("pressure_proposal", {})
	if not bool(pp.get("enabled", false)):
		return false
	return (pp.get("active_in", []) as Array).has(String(s))


func _update_tic_gate() -> void:
	if tic == null:
		return
	var active: Array = (_data.get("tic", {}) as Dictionary).get("active_in_states", [])
	var on: bool = active.has(String(_state))
	if not on and not tic.suppressed:
		tic.suppressed = true
		tic.restore()
	elif on:
		tic.suppressed = false


## Markers del animador: impact (sondeo) y plant (bandera) disparan su pico.
func on_marker(marker: StringName) -> void:
	var spikes: Dictionary = _data.get("spikes", {})
	for key: String in spikes:
		var sp: Dictionary = spikes[key]
		if str(sp.get("marker", "")) == String(marker):
			start_spike(key)
			return


func _on_mine_exploded(_cell: Vector2i) -> void:
	on_mine_exploded()


func on_mine_exploded() -> void:
	_exploded = true
	start_spike("mine_surge")
	if _seq_t < 0.0 and not _blackout and not _defeat_external:
		_fallback_left = float((_data.get("defeat_sequence", {}) as Dictionary).get("fallback_start_s", 0.7))


## Pico (spec §5.1): sale del valor visible del pico anterior, sin sumar, y acaba siempre en 1.
func start_spike(key: String) -> void:
	var sp: Dictionary = (_data.get("spikes", {}) as Dictionary).get(key, {})
	if sp.is_empty():
		return
	_spike_from = spike_factor()
	_spike_peak = float(sp.get("iris_mult", 1.0))
	_spike_attack = float(sp.get("attack_s", 0.03))
	_spike_release = float(sp.get("release_s", 0.1))
	_spike_t = 0.0


## T-273.6: destello breve (eyes_flash_s del chip): pico de iris del spike "plant" (o 1,3) que sube rapido y suelta en `seconds`.
func flash(seconds: float) -> void:
	var sp: Dictionary = (_data.get("spikes", {}) as Dictionary).get("plant", {})
	_spike_from = spike_factor()
	_spike_peak = float(sp.get("iris_mult", 1.3))
	_spike_attack = minf(float(sp.get("attack_s", 0.03)), seconds * 0.5)
	_spike_release = maxf(seconds * 0.5, 0.01)
	_spike_t = 0.0


func spike_factor() -> float:
	if _spike_t < 0.0:
		return 1.0
	if _spike_t < _spike_attack:
		return lerpf(_spike_from, _spike_peak, _spike_t / _spike_attack)
	var r: float = _spike_t - _spike_attack
	if r < _spike_release:
		return lerpf(_spike_peak, 1.0, r / _spike_release)
	return 1.0


## T-261 (GDD v3.2 §6.4): chisporroteo eléctrico al arrancar la secuencia de derrota (ojos encendiéndose).
## Una vez por derrota: solo se llama donde _seq_t pasa de apagado a 0. Sin autoload, no hace nada.
func _play_crackle() -> void:
	# T-370: fuera del árbol activo (tests) una ruta absoluta da error; sin árbol no hay autoload.
	if not is_inside_tree():
		return
	var audio: Node = get_node_or_null("/root/Audio")
	if audio != null and audio.has_method("play_orox_eye_crackle"):
		audio.call("play_orox_eye_crackle")


## T-274: arranca la derrota de Orox de pie. Apunta la potencia inicial y suena el crepitar UNA vez por derrota.
func begin_defeat_override(power: float) -> void:
	_defeat_external = true
	# T-343: nivel del zumbido tras el negro (orox.json > defeat_eyes > eyes_hum_after_db); sin clave, 0 como hoy.
	_defeat_hum_after_db = float(OroxDefeatSequence.load_config().get("eyes_hum_after_db", 0.0))
	_power_override = power
	_fallback_left = -1.0
	_seq_t = -1.0
	if not _crackle_played:
		_crackle_played = true
		_play_crackle()
	_apply()


## Potencia de los ojos en este fotograma (multiplicador sobre el valor ya limitado). Solo con la derrota externa.
func set_defeat_power(power: float) -> void:
	if _defeat_external:
		_power_override = power
		_apply()


func defeat_power() -> float:
	return _power_override


func set_defeat_hum_after_db(db: float) -> void:
	_defeat_hum_after_db = db


func is_defeat_external() -> bool:
	return _defeat_external


## Fin de la derrota externa (R): vuelve la ruta normal.
func end_defeat_override() -> void:
	_defeat_external = false
	_power_override = -1.0
	_crackle_played = false
	if _bound:
		_apply()


func on_blackout_changed(active: bool) -> void:
	var seq: Dictionary = _data.get("defeat_sequence", {})
	if active:
		_blackout = true
		_fallback_left = -1.0
		_blackout_db.go(-80.0, float(seq.get("hum_cut_on_blackout_s", 0.02)))
	else:
		if _blackout and not _defeat_external:
			_seq_t = 0.0
			_play_crackle()
		_blackout = false
		# T-343 (D-036 a): en la derrota de Orox el zumbido no vuelve al volver la imagen; queda en eyes_hum_after_db hasta R.
		var hum_to_db: float = _defeat_hum_after_db if _defeat_external else 0.0
		_blackout_db.go(hum_to_db, float(seq.get("hum_return_s", 0.6)))


func on_cine_changed(active: bool) -> void:
	_cine = active
	var mod: Dictionary = (_data.get("modifiers", {}) as Dictionary).get("cine", {})
	_press_gate.go(1.0 if _pressure_active_in(_state) and not active else 0.0, float(mod.get("transition_s", 0.3)))


func on_look_changed(active: bool) -> void:
	var mod: Dictionary = (_data.get("modifiers", {}) as Dictionary).get("look", {})
	_look_db.go(float(mod.get("hum_db", -6.0)) if active else 0.0, float(mod.get("transition_s", 0.4)))


func on_game_paused() -> void:
	_paused = true
	var mod: Dictionary = (_data.get("modifiers", {}) as Dictionary).get("paused", {})
	_pause_db.go(float(mod.get("hum_db", -10.0)), float(mod.get("transition_s", 0.25)))


func on_game_resumed() -> void:
	_paused = false
	var mod: Dictionary = (_data.get("modifiers", {}) as Dictionary).get("paused", {})
	_pause_db.go(0.0, float(mod.get("transition_s", 0.25)))


## Spec §3.4: idle en el mismo fotograma, sin picos, sin secuencia de derrota ni presión; el zumbido vuelve en 0.3 s.
func on_board_reset() -> void:
	var mod: Dictionary = (_data.get("modifiers", {}) as Dictionary).get("board_reset", {})
	var hum_s: float = float(mod.get("hum_glide_s", 0.3))
	_state = &"idle"
	var row: Dictionary = _state_row(&"idle")
	_mult[CH_IRIS].snap(float(row.get("iris_mult", 1.0)))
	_mult[CH_CORE].snap(float(row.get("core_mult", 1.0)))
	_mult[CH_SCALE].snap(float(row.get("core_scale", 1.0)))
	_mult[CH_LIGHT].snap(float(row.get("light_mult", 1.0)))
	_breath_hz.snap(float(row.get("breath_hz", 0.25)))
	_breath_amp_halo.snap(_row_amp(row, "breath_amp_halo"))
	_breath_amp_core.snap(_row_amp(row, "breath_amp_core"))
	_press_gate.snap(0.0)
	_press_gate.go(1.0 if _pressure_active_in(&"idle") and not _cine else 0.0, float(row.get("enter_s", 0.5)))
	_spike_t = -1.0
	_spike_from = 1.0
	_seq_t = -1.0
	_fallback_left = -1.0
	_blackout = false
	_exploded = false
	end_defeat_override()
	_hum_state_db.go(float(row.get("hum_db", 0.0)), hum_s)
	_hum_pitch.go(float(row.get("hum_pitch", 1.0)), hum_s)
	_blackout_db.go(0.0, hum_s)
	_update_tic_gate()
	_apply()
	_apply_hum()


# ---------------------------------------------------------------- fotograma

func _process(delta: float) -> void:
	if enabled:
		step(delta)


## Avanza un fotograma. _process la llama; los tests, a mano.
func step(dt: float) -> void:
	for g: Glide in [_hum_state_db, _hum_pitch, _look_db, _pause_db, _blackout_db]:
		g.step(dt)
	_apply_hum()
	if _is_frozen():
		# Con la pausa el resto se queda quieto, pero el fundido del ajuste sigue y se pinta.
		if _pulse_gain.t < _pulse_gain.dur:
			_pulse_gain.step(dt)
			_apply()
		return
	_pulse_gain.step(dt)
	for ch: StringName in _mult:
		(_mult[ch] as Glide).step(dt)
	_breath_hz.step(dt)
	_breath_amp_halo.step(dt)
	_breath_amp_core.step(dt)
	_press_gate.step(dt)
	var p_eff: float = _pressure_eff()
	_phase = fmod(_phase + (_breath_hz.value() + _press_add("breath_hz_add") * p_eff) * dt, 1.0)
	if _spike_t >= 0.0:
		_spike_t += dt
		if _spike_t >= _spike_attack + _spike_release:
			_spike_t = -1.0
			_spike_from = 1.0
	if _fallback_left >= 0.0:
		_fallback_left -= dt
		if _fallback_left <= 0.0:
			_fallback_left = -1.0
			if _seq_t < 0.0 and not _blackout:
				_seq_t = 0.0
				_play_crackle()
	elif _seq_t >= 0.0:
		_seq_t += dt
	_apply()


## T-341 (D-034 a): enciende o apaga el pulso. Apagado, la respiración y el tic del ojo valen 1 y el brillo
## queda en el reposo del estado. Con snap no hay fundido (arranque). Idempotente.
func set_pulse_enabled(on: bool, snap: bool = false) -> void:
	_pulse_on = on
	var target: float = 1.0 if on else 0.0
	if snap:
		_pulse_gain.snap(target)
	else:
		_pulse_gain.go(target, float(_data.get("pulse_option", {}).get("fade_s", 0.35)))
	if _pulse_gain.dur <= 0.0:
		_apply()


func is_pulse_enabled() -> bool:
	return _pulse_on


## Ganancia actual del latido (0..1).
func pulse_gain() -> float:
	return _pulse_gain.value()


## breath.applies_to: canales que laten. Sin la clave, todos. «scale» sigue a «core».
func _breath_applies(ch: StringName) -> bool:
	var lst: Array = _data.get("breath", {}).get("applies_to", [])
	if lst.is_empty():
		return true
	return lst.has(String(CH_CORE if ch == CH_SCALE else ch))


func _is_frozen() -> bool:
	if _paused:
		return true
	return is_inside_tree() and get_tree().paused


func _pressure_eff() -> float:
	var p: float = 0.0
	if pressure_source.is_valid():
		p = float(pressure_source.call())
	elif is_inside_tree():
		var meter: Node = get_node_or_null("/root/Audio/PressureMeter")
		if meter != null and meter.has_method("display_pressure"):
			p = float(meter.call("display_pressure"))
	return clampf(p, 0.0, 1.0) * _press_gate.value()


func _press_add(key: String) -> float:
	return float((_data.get("pressure_proposal", {}) as Dictionary).get(key, 0.0))


## Factor de la secuencia de derrota: keys[0] durante el apagón, interpolado lineal en la secuencia
## (mantiene la última clave hasta board_reset) y -1 si no hay secuencia.
func defeat_factor() -> float:
	var keys: Array = (_data.get("defeat_sequence", {}) as Dictionary).get("keys", [])
	if keys.is_empty():
		return -1.0
	if _blackout:
		return float((keys[0] as Dictionary).get("mult", 0.25))
	if _seq_t < 0.0:
		return -1.0
	return sample_keys(keys, _seq_t)


static func sample_keys(keys: Array, t: float) -> float:
	var prev: Dictionary = keys[0]
	if t <= float(prev.get("t", 0.0)):
		return float(prev.get("mult", 1.0))
	for i: int in range(1, keys.size()):
		var k: Dictionary = keys[i]
		var kt: float = float(k.get("t", 0.0))
		if t <= kt:
			var pt: float = float(prev.get("t", 0.0))
			var span: float = maxf(kt - pt, 1e-6)
			return lerpf(float(prev.get("mult", 1.0)), float(k.get("mult", 1.0)), (t - pt) / span)
		prev = k
	return float(prev.get("mult", 1.0))


func _distance_comp() -> float:
	var dc: Dictionary = _data.get("distance_comp", {})
	var d: float = distance_override_m
	if d < 0.0:
		if head == null or not head.is_inside_tree():
			return 1.0
		var cam: Camera3D = head.get_viewport().get_camera_3d()
		if cam == null:
			return 1.0
		d = cam.global_position.distance_to(head.global_position)
	var near: float = float(dc.get("near_m", 2.4))
	var far: float = float(dc.get("far_m", 4.5))
	var k: float = clampf((d - near) / maxf(far - near, 1e-6), 0.0, 1.0)
	return 1.0 + (float(dc.get("mult_at_far", 1.6)) - 1.0) * k


## Multiplicador visible (sin tic) de un canal: iris, core, light (sobre el reposo) o scale (valor absoluto).
func channel_mult(ch: StringName) -> float:
	var lim: Dictionary = _data.get("limits", {})
	if ch == CH_SCALE:
		return clampf((_mult[CH_SCALE] as Glide).value(), float(lim.get("core_scale_min", 0.7)), float(lim.get("core_scale_max", 1.3)))
	var p_eff: float = _pressure_eff()
	var defeat: float = defeat_factor()
	var m: float = defeat if defeat >= 0.0 else (_mult[ch] as Glide).value()
	var key: String = String(ch)
	m *= 1.0 + _press_add("%s_mult_add" % key) * p_eff
	if _distance_comp_applies(ch):
		m *= _distance_comp()
	m *= spike_factor() * breath_factor(ch)
	return clampf(m, float(lim.get("%s_mult_min" % key, 0.25)), float(lim.get("%s_mult_max" % key, 1.9)))


## Amplitud de respiración de una fila: clave por canal (T-270) y, si falta, la antigua breath_amp.
func _row_amp(row: Dictionary, key: String) -> float:
	return float(row.get(key, row.get("breath_amp", 0.0)))


## Canales que reciben la compensación por distancia (distance_comp.applies_to). Sin la clave: iris y núcleo (antes de T-270).
func _distance_comp_applies(ch: StringName) -> bool:
	var dc: Dictionary = _data.get("distance_comp", {})
	var lst: Array = dc.get("applies_to", [String(CH_IRIS), String(CH_CORE)])
	return lst.has(String(ch))


## Aliento de un canal: iris y light usan la amplitud del halo, core la del núcleo (breath.amp_by_channel).
func breath_factor(ch: StringName = CH_IRIS) -> float:
	if not _breath_applies(ch):
		return 1.0
	var core: bool = ch == CH_CORE or ch == CH_SCALE
	var p: float = _pressure_eff()
	var amp: float
	if core:
		amp = _breath_amp_core.value() + _press_add_amp("breath_amp_add_core") * p
	else:
		amp = _breath_amp_halo.value() + _press_add_amp("breath_amp_add_halo") * p
	return 1.0 + amp * _pulse_gain.value() * sin(TAU * _phase)


func _press_add_amp(key: String) -> float:
	var pp: Dictionary = _data.get("pressure_proposal", {})
	return float(pp.get(key, pp.get("breath_amp_add", 0.0)))


func _apply() -> void:
	if _eyes.is_empty():
		return
	var tic_f: float = tic.current_factor() if tic != null and not tic.suppressed else 1.0
	tic_f = lerpf(1.0, tic_f, _pulse_gain.value())
	var m_iris: float = channel_mult(CH_IRIS)
	var m_core: float = channel_mult(CH_CORE)
	var m_scale: float = channel_mult(CH_SCALE)
	var m_light: float = channel_mult(CH_LIGHT)
	var pw: float = _power_override if _defeat_external and _power_override >= 0.0 else 1.0
	for rec: Dictionary in _eyes:
		var sm := rec["material"] as ShaderMaterial
		if sm == null:
			continue
		var f: float = tic_f if bool(rec["is_tic"]) else 1.0
		if rec["iris"]:
			sm.set_shader_parameter(tic.iris_energy_uniform, float(rec["rest_iris"]) * m_iris * f * pw)
		if rec["core"]:
			sm.set_shader_parameter(tic.core_energy_uniform, float(rec["rest_core"]) * m_core * f * pw)
		if rec["scale"]:
			sm.set_shader_parameter(core_scale_uniform, float(rec["rest_scale"]) * m_scale)
	for lr: Dictionary in _lights:
		var l: Light3D = lr["light"]
		if is_instance_valid(l):
			l.light_energy = float(lr["rest"]) * m_light * (tic_f if bool(lr["is_tic"]) else 1.0) * pw


func _apply_hum() -> void:
	if hum_player != null:
		hum_player.volume_db = hum_volume_db()
		hum_player.pitch_scale = maxf(hum_pitch(), 0.01)
	if hum_layer_player != null:
		hum_layer_player.volume_db = hum_layer_db()
		hum_layer_player.pitch_scale = maxf(hum_pitch(), 0.01)


func _hum_mods_db() -> float:
	return _look_db.value() + _pause_db.value() + _blackout_db.value()


## Volumen del zumbido base (PLACEHOLDER_ base_volume_db -6, pendiente de oído).
func hum_volume_db() -> float:
	var base: float = float((_data.get("hum", {}) as Dictionary).get("base_volume_db", -6.0))
	return maxf(-80.0, base + _hum_state_db.value() + _hum_mods_db())


## Capa de presión hum_02: de -40 dB (p=0) a -10 dB (p=1), más los modificadores.
func hum_layer_db() -> float:
	var p_eff: float = _pressure_eff()
	var db: float = lerpf(_press_add("hum_02_db_at_p0"), _press_add("hum_02_db_at_p1"), p_eff)
	return maxf(-80.0, db + _hum_mods_db())


func hum_pitch() -> float:
	return _hum_pitch.value() + _press_add("hum_pitch_add") * _pressure_eff()


## Deja materiales y luces en su reposo (salida del árbol).
func restore() -> void:
	for rec: Dictionary in _eyes:
		var sm := rec["material"] as ShaderMaterial
		if sm == null or tic == null:
			continue
		if rec["iris"]:
			sm.set_shader_parameter(tic.iris_energy_uniform, float(rec["rest_iris"]))
		if rec["core"]:
			sm.set_shader_parameter(tic.core_energy_uniform, float(rec["rest_core"]))
		if rec["scale"]:
			sm.set_shader_parameter(core_scale_uniform, float(rec["rest_scale"]))
	for lr: Dictionary in _lights:
		var l: Light3D = lr["light"]
		if is_instance_valid(l):
			l.light_energy = float(lr["rest"])


func get_state() -> StringName:
	return _state


func is_driving() -> bool:
	return not _eyes.is_empty()
