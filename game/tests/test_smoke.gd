@tool
extends McpTestSuite
## Test de humo: el proyecto tiene lo mínimo para arrancar (ARCHITECTURE.md §9).
## Se ejecuta en el editor con test_run (Godot AI). La comprobación de que el juego
## arranca sin errores se hace además con project_run + logs_read.

const MAIN_SCENE_PATH: String = "res://scenes/main/main.tscn"
## Copias en game/data -> fuente en design/ (relativa a res://). Ver ARCHITECTURE.md §7.
const SYNCED_DATA: Dictionary[String, String] = {
	"res://data/minesweeper3d/board.json": "../design/data/minesweeper3d/board.json",
	"res://data/minesweeper3d/ui_text.json": "../design/narrative/minesweeper3d/ui_text.json",
	"res://data/minesweeper3d/cine_shots.json": "../design/data/minesweeper3d/cine_shots.json",
	"res://data/minesweeper3d/orox.json": "../design/data/minesweeper3d/orox.json",
	"res://data/orox/chips.json": "../design/data/orox/chips.json",
	"res://data/orox/locomotion.json": "../design/data/orox/locomotion.json",
	"res://data/orox/orox_eyes.json": "../design/data/orox_eyes.json",
}
## Spec T-003 §10. 
const REQUIRED_ACTIONS: Array[String] = [
	"move_forward", "move_back", "move_left", "move_right",
	"camera_left", "camera_right", "camera_up", "camera_down",
	"zoom_in", "zoom_out", "probe", "flag", "restart", "pause", "quit",
	"debug_toggle_mines",
]


func suite_name() -> String:
	return "smoke"


func test_main_scene_is_configured_and_loads() -> void:
	assert_eq(ProjectSettings.get_setting("application/run/main_scene", ""), MAIN_SCENE_PATH, "main_scene no apunta a Main")
	var packed: PackedScene = load(MAIN_SCENE_PATH) as PackedScene
	assert_true(packed != null, "No se pudo cargar %s" % MAIN_SCENE_PATH)
	if packed == null:
		return
	var root: Node = track(packed.instantiate()) as Node
	assert_true(root != null, "main.tscn no se instancia")
	if root == null:
		return
	for path: String in ["World/Board", "World/Mole", "World/CameraRig", "HUD", "World/Arena/ArenaFinal",
			"World/Board/Highlight", "World/Mole/Visual"]:
		assert_true(root.has_node(path), "Falta el nodo %s en Main" % path)


func test_autoloads_are_registered_in_order() -> void:
	assert_true(ProjectSettings.has_setting("autoload/Events"), "Falta el autoload Events")
	assert_true(ProjectSettings.has_setting("autoload/GameState"), "Falta el autoload GameState")
	assert_true(ProjectSettings.has_setting("autoload/Audio"), "Falta el autoload Audio (ARCHITECTURE.md §5)")
	var names: Array[String] = []
	for prop: Dictionary in ProjectSettings.get_property_list():
		var key: String = prop["name"]
		if key.begins_with("autoload/"):
			names.append(key.trim_prefix("autoload/"))
	assert_true(names.find("Events") < names.find("GameState"), "Events debe cargarse antes que GameState")
	assert_true(names.find("GameState") < names.find("Audio"), "Audio lee GameState.config: va después")


## Spec §13: Audio lee las rutas de board.json → audio.clips. Todas deben existir.
func test_audio_clips_exist() -> void:
	var config: GameConfig = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	if config == null:
		assert_true(false, "No se pudo cargar board.json")
		return
	var clips: Dictionary = config.get_value("audio", "clips", {})
	assert_gt(clips.size(), 0, "board.json no tiene audio.clips")
	for key: String in clips:
		var paths: Array = clips[key] if clips[key] is Array else [clips[key]]
		for path: Variant in paths:
			assert_true(ResourceLoader.exists(String(path)), "No existe el clip %s (%s)" % [path, key])


func test_bus_layout_has_music_sfx_ui() -> void:
	var path: String = ProjectSettings.get_setting("audio/buses/default_bus_layout", "res://default_bus_layout.tres")
	var layout: AudioBusLayout = load(path) as AudioBusLayout
	assert_true(layout != null, "No se pudo cargar el layout de buses %s" % path)
	if layout == null:
		return
	var names: Array[String] = []
	for prop: Dictionary in layout.get_property_list():
		var key: String = prop["name"]
		if key.begins_with("bus/") and key.ends_with("/name"):
			names.append(String(layout.get(key)))
	for bus: String in ["Music", "SFX", "UI"]:
		assert_contains(names, bus, "Falta el bus %s" % bus)


## Los placeholders se pueden cambiar por arte si se conservan estos nodos (Tile los busca por nombre).
func test_tile_scene_has_view_nodes() -> void:
	var packed: PackedScene = load("res://scenes/board/tile.tscn") as PackedScene
	assert_true(packed != null, "No se pudo cargar tile.tscn")
	if packed == null:
		return
	var tile: Node = track(packed.instantiate()) as Node
	for path: String in ["Lid", "Lid/Covered", "Lid/Open", "Lid/Boom", "Glyph", "Flag", "Mine", "MineBroken",
			"WrongFlagMark", "DebugMineMark"]:
		assert_true(tile.has_node(path), "Falta %s en tile.tscn" % path)


func test_input_actions_exist() -> void:
	for action: String in REQUIRED_ACTIONS:
		assert_true(ProjectSettings.has_setting("input/" + action), "Falta la acción de input '%s'" % action)


func test_config_loads_from_game_data() -> void:
	var config: GameConfig = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	assert_true(config != null, "No se pudo cargar %s" % GameConfig.DEFAULT_PATH)
	if config == null:
		return
	assert_eq(config.board_width, 10)
	assert_eq(config.board_height, 10)
	assert_eq(config.mine_count, 15)
	assert_eq(config.start_cell, Vector2i(4, -1))
	assert_eq(config.start_position, Vector3(9.0, 0.05, 0.5))
	assert_eq(config.number_colors.size(), 8, "Deben ser 8 colores (se ignoran las claves «_»)")
	# board.json v3 (spec 1.3, apéndice de §6.4): techo de 3 m/s y claves nuevas de locomoción.
	assert_eq(config.version, GameConfig.SUPPORTED_VERSION)
	assert_true(config.max_speed_mps <= 3.0, "Tento no pasa de 3 m/s (spec §6.4)")
	assert_true(config.walk_anim_speed_mps < config.walk_run_threshold_mps
			and config.walk_run_threshold_mps < config.run_anim_speed_mps, "walk < umbral < run")
	assert_gt(config.footstep_fallback_distance_m, 0.0, "footstep_fallback_distance_m debe ser > 0")
	assert_true(config.has_section("animation"), "Falta la sección animation (v3)")
	var geo: BoardGeometry = config.make_geometry()
	assert_eq(geo.world_to_cell(config.start_position), config.start_cell, "start_position cae en start_cell")


func test_game_data_matches_design_source() -> void:
	var root: String = ProjectSettings.globalize_path("res://")
	for game_path: String in SYNCED_DATA:
		var design_path: String = root.path_join(SYNCED_DATA[game_path]).simplify_path()
		if not FileAccess.file_exists(design_path):
			skip("No se encuentra la fuente de diseño (%s); normal fuera del repo." % design_path)
			return
		var game_json: Variant = JSON.parse_string(FileAccess.get_file_as_string(game_path))
		var design_json: Variant = JSON.parse_string(FileAccess.get_file_as_string(design_path))
		assert_true(game_json != null and design_json != null, "%s o su fuente no es JSON válido" % game_path)
		assert_eq(game_json, design_json, "%s está desincronizado con %s. Sincroniza (ARCHITECTURE.md §7)." % [game_path, SYNCED_DATA[game_path]])


func test_first_probe_always_opens_a_zone() -> void:
	var model := BoardModel.new(10, 10, 15, 1234)
	var result: ProbeResult = model.probe(Vector2i(4, 0))
	assert_eq(result.outcome, ProbeResult.Outcome.OPENED)
	assert_true(result.was_first_probe)
	assert_eq(model.get_number(Vector2i(4, 0)), 0, "El primer sondeo debe ser un 0")
	assert_eq(model.get_mine_cells().size(), 15)
	assert_true(result.opened.size() >= 6, "En un borde la cascada abre al menos 6 losas")
