class_name HouseHall
extends Main
## T-629.8: recibidor jugable de la casa. Reutiliza Main (partida, HUD, Tento, cámara) sin las
## cinemáticas de la sala grande. Abrir `scenes/levels/house_hall/house_hall.tscn` y F6.
## Casa real movida (+2,49; -0,62; -3,90) para que el tablero 7x3 caiga en el recibidor. Los 2 cm extra bajan el
## suelo de la casa por debajo de la cara de la losa abierta (y=0) y evitan el z-fighting (T-629.9b).
## Choques con cajas (la malla real no se usa), grupos de ocultado antes del primer fotograma.

const LEVEL_PATH: String = "res://data/minesweeper3d/levels/house_hall.json"
const HIDE_ABOVE: String = "camera_hide_above"
## Prefijos de nodos de la casa que se ocultan desde arriba (techos, planta alta, tejado).
const HIDE_PREFIXES: PackedStringArray = ["tower_", "bedroom_", "corridor_", "blanket", "slate", "dial", "cloth", "study_ceil", "recib_ceil"]
## Cajas de choque en metros del tablero: [centro, tamaño]. Hueco de puerta x 0,64..1,84 (casa -1,85..-0,65).
const BOXES: Array = [
	[Vector3(3.64, -0.1, -1.4), Vector3(7.6, 0.2, 3.8)],      # suelo del recibidor
	[Vector3(1.24, -0.1, 0.55), Vector3(1.2, 0.2, 0.8)],      # umbral bajo la puerta
	[Vector3(-0.16, 1.5, -1.5), Vector3(0.2, 3.0, 3.8)],      # pared oeste
	[Vector3(7.44, 1.5, -1.5), Vector3(0.2, 3.0, 3.8)],       # pared este
	[Vector3(3.64, 1.5, -3.35), Vector3(7.8, 3.0, 0.2)],      # pared norte (incluye la abertura al estudio)
	[Vector3(0.20, 1.5, 0.3), Vector3(0.9, 3.0, 0.2)],        # pared sur, tramo oeste (hasta la jamba)
	[Vector3(4.14, 1.5, 0.3), Vector3(4.6, 3.0, 0.2)],        # pared sur, tramo este
	[Vector3(1.24, 1.5, 1.15), Vector3(1.2, 3.0, 0.1)],       # tapa: cierra el umbral hacia fuera
]


var _lamp: OmniLight3D = null


func _enter_tree() -> void:
	GameState.load_level(LEVEL_PATH)


func _ready() -> void:
	var house: Node = $World/HouseReal
	var door: Node3D = house.find_child("Door_Main", true, false) as Node3D
	if door != null:
		door.visible = false  # La hoja cerrada taparía el hueco por el que entra Tento.
	_assign_hide_groups(house)
	_build_collision()
	_build_provisional_light()
	super._ready()
	_fit_tile_spot()
	_play_burrow_intro()


## La apertura de CineDirector tiene los planos de la sala grande: aquí se vería dentro de las paredes.
func _wants_opening() -> bool:
	return false


## T-629.17a: la boca del túnel, una vez por sesión y con las mismas reglas de arranque que el resto del cine
## (no sale en headless ni con --no-cine). La lámpara provisional no da sombra y encendería el jardín.
func _play_burrow_intro() -> void:
	if ($CineDirector as CineDirector).should_play_opening():
		($BurrowIntro as BurrowIntro).play(_mole, [_lamp])


func _exit_tree() -> void:
	GameState.load_level()  # Al salir, el nivel actual vuelve a ser el de siempre.


func _assign_hide_groups(house: Node) -> void:
	for n: Node in house.find_children("*", "Node3D", true, false):
		var low: String = String(n.name).to_lower()
		for pre: String in HIDE_PREFIXES:
			if low.begins_with(pre) or low.contains("_" + pre) or low.contains("ceil"):
				n.add_to_group(HIDE_ABOVE)
				break


func _build_collision() -> void:
	var body := StaticBody3D.new()
	body.name = "HallCollision"
	add_child(body)
	for b: Array in BOXES:
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = b[1]
		shape.shape = box
		shape.position = b[0]
		body.add_child(shape)


func _build_provisional_light() -> void:
	# T-629.11: luz de juego del recibidor, estilo del vídeo aprobado (D-086): ambiente frío y bajo, llave cálida
	# con sombra bajo el techo (3 m), AgX, SSAO y brillo moderado. Reentrante: se reutilizan los nodos si existen.
	var we := get_node_or_null(^"HallEnvironment") as WorldEnvironment
	if we == null:
		we = WorldEnvironment.new()
		we.name = "HallEnvironment"
		add_child(we)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.01, 0.012, 0.02)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.42, 0.52, 0.68)
	env.ambient_light_energy = 0.3
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.2
	env.ssao_enabled = true
	env.ssao_intensity = 2.0
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_hdr_threshold = 1.4
	we.environment = env
	var lamp := get_node_or_null(^"HallKeyLamp") as OmniLight3D
	if lamp == null:
		lamp = OmniLight3D.new()
		lamp.name = "HallKeyLamp"
		add_child(lamp)
	lamp.position = Vector3(3.5, 2.5, -1.5)
	lamp.light_color = Color("#FFC68A")
	lamp.omni_range = 7.0
	lamp.light_energy = 1.6
	lamp.shadow_enabled = true
	_lamp = lamp


## T-629.11: el foco de losa nace para losas de 2 m a 4,6 m, por encima del techo de 3 m. Se baja a 2,3 m y se
## acorta el alcance; la anilla del reborde se escala con la pieza.
func _fit_tile_spot() -> void:
	var hl := get_node_or_null(^"World/Board/Highlight") as Node3D
	if hl == null:
		return
	var sy: float = maxf(absf(hl.scale.y), 0.001)
	var gobo := hl.get_node_or_null(^"GoboLight") as SpotLight3D
	if gobo != null:
		gobo.position.y = 2.3 / sy
		gobo.spot_range = 3.6 / sy
	var rim := hl.get_node_or_null(^"SpillRim") as OmniLight3D
	if rim != null:
		rim.omni_range = 2.6 * GameState.config.piece_scale / sy
