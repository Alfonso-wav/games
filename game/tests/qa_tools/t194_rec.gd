extends Node
## Grabador QA T-194: velocidad, fase, pasos y posicion de pies (espacio esqueleto) por frame de fisica.
var m
var an
var sk
var fl: int = -1
var fr: int = -1
var rows: Array = []
var steps: Array = []
var label: String = ""
var t0: float = 0.0


func setup(mole, skel) -> void:
	m = mole
	an = mole.animator
	sk = skel
	fl = sk.find_bone("foot_L")
	fr = sk.find_bone("foot_R")
	an.footstep.connect(func(foot, gait): steps.append([Time.get_ticks_msec() / 1000.0 - t0, String(foot), String(gait), label]))
	t0 = Time.get_ticks_msec() / 1000.0


func _physics_process(_d: float) -> void:
	var v: float = Vector2(m.velocity.x, m.velocity.z).length()
	var t: float = Time.get_ticks_msec() / 1000.0 - t0
	var pl: Vector3 = sk.get_bone_global_pose(fl).origin
	var pr: Vector3 = sk.get_bone_global_pose(fr).origin
	rows.append([t, v, an.get_run_weight(), an.get_move_phase(), an.is_moving(), label, pl, pr])
