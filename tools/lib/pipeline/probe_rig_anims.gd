extends SceneTree
## Informe de animaciones de un glb importado (T-021.E14): duracion, bucle, pistas, salto de costura.
## godot --headless --path <copia del proyecto> -s probe_rig_anims.gd -- res://ruta/modelo.glb
func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var ps: PackedScene = load(args[0])
	var n: Node = ps.instantiate()
	root.add_child(n)
	var sk: Skeleton3D = n.find_children("*", "Skeleton3D", true, false)[0]
	print("bones=", sk.get_bone_count())
	var ap: AnimationPlayer = n.find_children("*", "AnimationPlayer", true, false)[0]
	for an: StringName in ap.get_animation_list():
		var a: Animation = ap.get_animation(an)
		var worst_seam: float = 0.0
		var worst_step: float = 0.0
		var worst_sampled: float = 0.0
		var flipped: int = 0
		for t: int in a.get_track_count():
			if a.track_get_type(t) != Animation.TYPE_ROTATION_3D or a.track_get_key_count(t) < 3:
				continue
			var k: int = a.track_get_key_count(t)
			var q0: Quaternion = a.track_get_key_value(t, 0)
			var ql: Quaternion = a.track_get_key_value(t, k - 1)
			var seam: float = _ang(q0, ql)
			worst_seam = maxf(worst_seam, seam)
			var ms: float = 0.0
			for i2: int in k - 1:
				ms = maxf(ms, _ang(a.track_get_key_value(t, i2), a.track_get_key_value(t, i2 + 1)))
			if ms > 1.5 or seam > 0.5:
				print("   ", a.track_get_path(t), " seam=", snappedf(rad_to_deg(seam), 0.1), " max_step=", snappedf(rad_to_deg(ms), 0.1))
			for i: int in k - 1:
				var qa: Quaternion = a.track_get_key_value(t, i)
				var qb: Quaternion = a.track_get_key_value(t, i + 1)
				worst_step = maxf(worst_step, _ang(qa, qb))
				if _ang(qa, qb) > deg_to_rad(150.0):
					flipped += 1
			# Muestreo a 30 fps (lo que se reproduce): el optimizador del importador quita claves redundantes y agranda el salto entre claves vecinas.
			var nf: int = int(round(a.length * 30.0))
			for f: int in nf:
				var s0: Quaternion = a.rotation_track_interpolate(t, f / 30.0)
				var s1: Quaternion = a.rotation_track_interpolate(t, minf((f + 1) / 30.0, a.length))
				worst_sampled = maxf(worst_sampled, _ang(s0, s1))
		print(an, " len=", a.length, " loop=", a.loop_mode, " tracks=", a.get_track_count(), " seam_deg=", rad_to_deg(worst_seam), " max_step_deg=", rad_to_deg(worst_step), " max_sampled30_deg=", snappedf(rad_to_deg(worst_sampled), 0.1), " flipped_keys=", flipped)
	quit()


func _ang(a: Quaternion, b: Quaternion) -> float:
	return 2.0 * acos(clampf(absf(a.dot(b)), 0.0, 1.0))
