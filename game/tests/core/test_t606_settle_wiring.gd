@tool
extends McpTestSuite
## T-606 (spec T-599 §7.1): cableado del asentamiento al frenar. (a) peso 1,5 / 1,0, (b) frenazo parcial no lanza,
## (c) cancelacion con FADE_OUT sin salto de pose, (d) 20 ciclos sin estado roto, (e) clip alineado con el SFX.
## Mole se prueba con un animador doble; el arbol real (nodo settle + filtro de huesos) con un rig sintetico.

const MAIN_SCENE: String = "res://scenes/main/main.tscn"
const DT: float = 1.0 / 60.0
const SETTLE_DY: float = -0.02

## Animador doble: apunta lo que Mole le pide.
class SettleSpy:
	extends MoleAnimator
	var launched: Array[float] = []
	var cancels: int = 0
	var active: bool = false

	func play_settle(weight: float) -> bool:
		launched.append(weight)
		active = true
		return true

	func cancel_settle() -> void:
		if active:
			cancels += 1
		active = false

	func is_settle_active() -> bool:
		return active


var _main: Main
var _mole: Mole
var _spy: SettleSpy


func suite_name() -> String:
	return "t606_settle_wiring"


func suite_setup(_ctx: Dictionary) -> void:
	if Engine.is_editor_hint():
		skip_suite("Necesita autoloads reales (GameState/Audio): se prueba con run_tests_headless.ps1.")


func setup() -> void:
	if Engine.is_editor_hint():
		return
	var packed := load(MAIN_SCENE) as PackedScene
	_main = packed.instantiate() as Main
	(Engine.get_main_loop() as SceneTree).root.add_child(_main)
	_mole = _main.get_node("%Mole") as Mole
	_spy = SettleSpy.new()
	_mole.animator = _spy
	GameState.new_round(false)
	_mole._reset_accel_lean()
	_mole._current_anim = MoleAnimator.ANIM_IDLE


func teardown() -> void:
	if Engine.is_editor_hint():
		return
	_mole.animator = null
	if is_instance_valid(_spy):
		_spy.free()
	if is_instance_valid(_main):
		_main.free()
	GameState.phase = GameState.Phase.READY


func _fwd() -> Vector3:
	var f: Vector3 = -_mole._visual.global_basis.z
	f.y = 0.0
	return f.normalized()


func _run(v0: float, step_per_frame: float, frames: int) -> void:
	var v: float = v0
	for i: int in frames:
		v = maxf(v + step_per_frame, 0.0)
		_mole.velocity = _fwd() * v
		_mole._step_accel_lean(DT)


func _cruise(v: float, frames: int = 4) -> void:
	for i: int in frames:
		_mole.velocity = _fwd() * v
		_mole._step_accel_lean(DT)


## Frenazo seco desde v: 6 frames a -30 m/s2 y reposo.
func _full_stop(v: float) -> void:
	_cruise(v)
	_run(v, -30.0 * DT, 6)
	_run(0.0, 0.0, 12)


# --- (a) peso y un solo lanzamiento ---------------------------------------------------------

func test_weight_fast_and_slow() -> void:
	if Engine.is_editor_hint():
		return
	_full_stop(1.25)
	assert_eq(_spy.launched.size(), 1, "desde 1,25: un solo lanzamiento")
	assert_true(absf(_spy.launched[0] - 1.5) <= 0.05, "peso fast 1,5 (%.3f)" % _spy.launched[0])
	_mole._reset_accel_lean()
	_spy.launched.clear()
	_full_stop(0.5)
	assert_eq(_spy.launched.size(), 1, "desde 0,5: un solo lanzamiento")
	assert_true(absf(_spy.launched[0] - 1.0) <= 0.05, "peso slow 1,0 (%.3f)" % _spy.launched[0])


# --- BUG-006: orden real de fotograma (locomocion y luego capa de aceleracion), frenada de 30 m/s2 sin tope ---

func _frame(v: float) -> void:
	_mole.velocity = _fwd() * v
	_mole._update_locomotion(DT)
	_mole._step_accel_lean(DT)


func _real_stop(v: float) -> void:
	for i: int in 4:
		_frame(v)
	var cur: float = v
	while cur > 0.0:
		cur = maxf(cur - 30.0 * DT, 0.0)
		_frame(cur)
	for i: int in 14:
		_frame(0.0)


func test_bug006_fast_brake_launches_once_with_weight_1_5() -> void:
	if Engine.is_editor_hint():
		return
	_real_stop(1.25)
	assert_eq(_spy.launched.size(), 1, "desde 1,25: un lanzamiento")
	if _spy.launched.size() == 1:
		assert_true(absf(_spy.launched[0] - 1.5) <= 0.05, "peso 1,5 (%.3f)" % _spy.launched[0])


func test_bug006_slow_brake_still_launches_once() -> void:
	if Engine.is_editor_hint():
		return
	_real_stop(0.65)
	assert_eq(_spy.launched.size(), 1, "desde 0,65: un lanzamiento")


func test_bug006_two_brakes_respecting_cooldown() -> void:
	if Engine.is_editor_hint():
		return
	_real_stop(1.25)
	for i: int in 30:
		_frame(0.0)   # pasa el cooldown
	_mole._cancel_settle()
	_real_stop(1.25)
	assert_eq(_spy.launched.size(), 2, "dos frenazos: dos lanzamientos")
	assert_true(_mole._settle_armed_left < 0.0, "sin armado residual")


# --- (b) frenazo parcial --------------------------------------------------------------------

func test_partial_brake_does_not_launch() -> void:
	if Engine.is_editor_hint():
		return
	_cruise(1.25)
	_run(1.25, -30.0 * DT, 2)       # frena fuerte (evento) pero no baja de 0,1 en la ventana
	_mole.velocity = _fwd() * 0.6
	for i: int in 30:
		_mole._step_accel_lean(DT)  # 0,5 s a 0,6 m/s constante
	assert_eq(_spy.launched.size(), 0, "frenazo parcial no lanza")
	assert_true(_mole._settle_armed_left < 0.0, "ventana vencida: desarmado")


# --- (d) 20 ciclos --------------------------------------------------------------------------

func test_twenty_cycles_keep_state_clean() -> void:
	if Engine.is_editor_hint():
		return
	for c: int in 20:
		var v: float = 1.25 if c % 2 == 0 else 0.5
		_full_stop(v)
		_run(0.0, 0.0, 30)          # deja pasar el cooldown (0,35 s)
		_cruise(1.25 if (c + 1) % 2 == 0 else 0.5, 4)   # arranca a la velocidad del ciclo siguiente (sin frenazo espurio)
		_mole._cancel_settle()
	assert_eq(_spy.launched.size(), 20, "20 ciclos: 20 lanzamientos exactos")
	for i: int in 20:
		var expect: float = 1.5 if i % 2 == 0 else 1.0
		assert_true(absf(_spy.launched[i] - expect) <= 0.05, "ciclo %d peso %.3f" % [i, _spy.launched[i]])
	assert_true(_mole._settle_armed_left < 0.0, "sin armado residual")
	assert_false(_spy.is_settle_active(), "shot inactivo al final")


func test_cooldown_blocks_second_launch() -> void:
	if Engine.is_editor_hint():
		return
	_full_stop(1.25)
	_cruise(1.25, 2)
	_run(1.25, -30.0 * DT, 6)
	_run(0.0, 0.0, 10)
	assert_eq(_spy.launched.size(), 1, "dentro del cooldown no se relanza")


# --- (e) alineado con el SFX ----------------------------------------------------------------

func test_clip_start_matches_sfx() -> void:
	if Engine.is_editor_hint():
		return
	_full_stop(1.25)
	assert_true(_mole.settle_last_time_s >= 0.0 and _mole.brake_sfx_last_time_s >= 0.0, "hubo SFX y clip")
	var diff: float = absf(_mole.settle_last_time_s - _mole.brake_sfx_last_time_s)
	assert_true(diff <= 0.02, "|t_clip - t_sfx| = %.4f s" % diff)
	_mole._reset_accel_lean()
	_full_stop(0.5)
	diff = absf(_mole.settle_last_time_s - _mole.brake_sfx_last_time_s)
	assert_true(diff <= 0.02, "slow: |t_clip - t_sfx| = %.4f s" % diff)


func test_reset_cancels_and_disarms() -> void:
	if Engine.is_editor_hint():
		return
	_cruise(1.25)
	_run(1.25, -30.0 * DT, 1)
	assert_true(_mole._settle_armed_left >= 0.0, "armado por el frenazo")
	_mole._reset_accel_lean()
	assert_true(_mole._settle_armed_left < 0.0, "reset desarma")


# --- (c) arbol real: cancelacion sin salto --------------------------------------------------

func _make_rig() -> Dictionary:
	var config := GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	var holder := Node3D.new()
	holder.name = "T606Rig"
	var sk := Skeleton3D.new()
	sk.name = "Skeleton3D"
	sk.add_bone("Hips")
	sk.add_bone("Spine")
	sk.set_bone_parent(1, 0)
	sk.add_bone("Head")
	sk.set_bone_parent(2, 1)
	holder.add_child(sk)
	var lib := AnimationLibrary.new()
	for clip: StringName in [&"idle", &"walk", &"run", &"probe", &"flag", &"victory", &"victory_loop",
			&"defeat", &"defeat_loop", &"settle"]:
		var a := Animation.new()
		a.length = 0.2 if clip == &"settle" else 1.0
		a.loop_mode = Animation.LOOP_NONE if clip == &"settle" else Animation.LOOP_LINEAR
		var dy: float = SETTLE_DY if clip == &"settle" else 0.0
		for bone: String in ["Hips", "Spine", "Head"]:
			var t: int = a.add_track(Animation.TYPE_POSITION_3D)
			a.track_set_path(t, NodePath("Skeleton3D:" + bone))
			a.position_track_insert_key(t, 0.0, Vector3(0.0, dy, 0.0))
			a.position_track_insert_key(t, a.length, Vector3(0.0, dy, 0.0))
		lib.add_animation(clip, a)
	var player := AnimationPlayer.new()
	player.name = "AnimationPlayer"
	player.add_animation_library("", lib)
	holder.add_child(player)
	var animator := MoleAnimatorTree.new()
	animator.name = "Animator"
	holder.add_child(animator)
	(Engine.get_main_loop() as SceneTree).root.add_child(holder)
	animator.setup(config, player)
	animator.advance(DT)
	return {"holder": holder, "sk": sk, "animator": animator}


func _pelvis_y(rig: Dictionary) -> float:
	return (rig["sk"] as Skeleton3D).get_bone_pose_position(0).y


func _spine_y(rig: Dictionary) -> float:
	return (rig["sk"] as Skeleton3D).get_bone_pose_position(1).y


func test_cancel_fades_out_without_pose_jump() -> void:
	if Engine.is_editor_hint():
		return
	for cancel_frame: int in [0, 1, 6]:
		var rig: Dictionary = _make_rig()
		var animator: MoleAnimatorTree = rig["animator"]
		assert_true(animator.play_settle(1.5), "lanza (cancelacion en frame %d)" % cancel_frame)
		animator.advance(DT)
		for i: int in cancel_frame:
			animator.advance(DT)
		var prev_p: float = _pelvis_y(rig)
		var prev_s: float = _spine_y(rig)
		animator.play(MoleAnimator.ANIM_WALK)   # input de movimiento -> cancel_settle
		var max_step: float = 0.0
		var frames_to_off: int = -1
		for i: int in 8:
			animator.advance(DT)
			# Solo cuenta el tramo de salida: el fundido de entrada (1 f, spec) a veces cae tras la cancelacion en f0.
			if absf(_pelvis_y(rig)) <= absf(prev_p):
				max_step = maxf(max_step, maxf(absf(_pelvis_y(rig) - prev_p), absf(_spine_y(rig) - prev_s)))
			prev_p = _pelvis_y(rig)
			prev_s = _spine_y(rig)
			if frames_to_off < 0 and not animator.is_settle_active():
				frames_to_off = i + 1
		assert_true(frames_to_off > 0 and frames_to_off <= 5, "frame %d: shot inactivo en %d avances (<=5)" % [cancel_frame, frames_to_off])
		assert_true(max_step < 0.015, "frame %d: salto max %.5f m < 1,5 cm" % [cancel_frame, max_step])
		_free_rig(rig)


func test_filter_limits_settle_to_listed_bones() -> void:
	if Engine.is_editor_hint():
		return
	var rig: Dictionary = _make_rig()
	var animator: MoleAnimatorTree = rig["animator"]
	assert_true(animator.play_settle(1.0), "lanza")
	for i: int in 6:
		animator.advance(DT)
	assert_true(_pelvis_y(rig) < -0.001, "pelvis (Hips) recibe el asentamiento (%.4f)" % _pelvis_y(rig))
	var head_y: float = ((rig["sk"] as Skeleton3D).get_bone_pose_position(2)).y
	assert_true(absf(head_y) < 0.0005, "Head fuera del filtro no se mueve (%.4f)" % head_y)
	_free_rig(rig)


func _free_rig(rig: Dictionary) -> void:
	var h: Node = rig["holder"]
	if is_instance_valid(h):
		if h.get_parent() != null:
			h.get_parent().remove_child(h)
		h.free()
