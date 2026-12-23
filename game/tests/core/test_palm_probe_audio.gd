@tool
extends McpTestSuite
## T-155b (D-018): secuencia de audio del sondeo con la palma: press, N pulsos, lift. La cascada no la repite.

const AudioScript: GDScript = preload("res://scripts/autoload/audio.gd")
const MAX_DB: float = 3.4  # L-191: 2 - pico mayor (-1,4 dBFS)


func suite_name() -> String:
	return "palm_probe_audio"


func _make() -> Node:
	var audio: Node = track(AudioScript.new()) as Node
	audio.call("_build_palm")
	return audio


func _clips(audio: Node, number: int) -> Array[StringName]:
	var out: Array[StringName] = []
	for e: Dictionary in audio.call("palm_schedule", number):
		out.append(e["clip"])
	return out


func test_clips_exist_and_level_respects_headroom() -> void:
	for n: String in ["press", "pulse", "lift"]:
		assert_true(FileAccess.file_exists("res://assets/audio/sfx/orox/orox_palm_%s_01.ogg" % n), "existe palm_%s" % n)
	var audio: Node = _make()
	assert_true(float(audio.get("palm_db")) <= MAX_DB, "palm_db <= 2 - pico")


func test_schedule_with_pulses() -> void:
	var audio: Node = _make()
	assert_eq(_clips(audio, 3), [&"press", &"pulse", &"pulse", &"pulse", &"lift"] as Array[StringName], "press, 3 pulsos, lift")
	var sched: Array[Dictionary] = audio.call("palm_schedule", 2)
	var gap: float = float(audio.get("palm_gap_s"))
	# La duracion sale del clip (0 si aun no esta importado en la copia headless): el hueco siempre cuenta.
	var pulse_len: float = float((audio.get("_palm_lengths") as Dictionary).get(&"pulse", 0.0))
	var d: float = float(sched[2]["t"]) - float(sched[1]["t"])
	assert_true(absf(d - (pulse_len + gap)) < 0.001, "pulsos separados por el hueco")


func test_schedule_zero_has_no_pulses() -> void:
	var audio: Node = _make()
	assert_eq(_clips(audio, 0), [&"press", &"lift"] as Array[StringName], "0 = press y lift")


func test_probed_tile_starts_sequence_once() -> void:
	var audio: Node = _make()
	var cell := Vector2i(2, 2)
	audio.call("_on_tile_probed", cell)
	audio.call("_on_ring_opened", 0, [cell] as Array[Vector2i])
	audio.call("_on_tile_opened_palm", cell, 2)
	assert_eq(int(audio.get("palm_sequences_started")), 1, "una secuencia")
	# Fuera del arbol no hay temporizadores: se registran todos los disparos de golpe.
	assert_eq(audio.get("palm_fired"), [&"press", &"pulse", &"pulse", &"lift"] as Array[StringName], "press, 2 pulsos, lift")


func test_cascade_does_not_repeat_sequence() -> void:
	var audio: Node = _make()
	var cell := Vector2i(2, 2)
	audio.call("_on_tile_probed", cell)
	audio.call("_on_ring_opened", 0, [cell] as Array[Vector2i])
	audio.call("_on_tile_opened_palm", cell, 0)
	var ring1: Array[Vector2i] = [Vector2i(1, 1), Vector2i(2, 1), Vector2i(3, 1)]
	audio.call("_on_ring_opened", 1, ring1)
	for c: Vector2i in ring1:
		audio.call("_on_tile_opened_palm", c, 1)
	assert_eq(int(audio.get("palm_sequences_started")), 1, "la cascada no lanza mas secuencias")


func test_blocked_probe_does_not_leak_to_later_cascade() -> void:
	var audio: Node = _make()
	audio.call("_on_tile_probed", Vector2i(5, 5))  # bloqueado: nunca llega ring_opened
	audio.call("_on_tile_probed", Vector2i(0, 0))
	audio.call("_on_ring_opened", 0, [Vector2i(0, 0)] as Array[Vector2i])
	audio.call("_on_tile_opened_palm", Vector2i(5, 5), 1)
	assert_eq(int(audio.get("palm_sequences_started")), 0, "otra losa no dispara")
	audio.call("_on_tile_opened_palm", Vector2i(0, 0), 1)
	assert_eq(int(audio.get("palm_sequences_started")), 1, "la pulsada si")
