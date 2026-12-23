@tool
extends McpTestSuite
## Formatos del HUD (spec T-003 §11, casos límite §15.16 y §15.17).


func suite_name() -> String:
	return "hud_format"


func test_time_format_and_cap() -> void:
	assert_eq(Hud.format_time(0.0), "00:00")
	assert_eq(Hud.format_time(75.9), "01:15", "Trunca, no redondea")
	assert_eq(Hud.format_time(999999.0), "99:59")


func test_timer_cap_has_one_source() -> void:
	# T-014 F9: el tope lo lee GameConfig (lo aplica GameState); el Hud solo formatea.
	var config: GameConfig = GameConfig.load_from_file(GameConfig.DEFAULT_PATH)
	var expected: float = config.get_float("hud", "timer_cap_s", GameConfig.DEFAULT_TIMER_CAP_S)
	assert_eq(config.timer_cap_s, expected, "hud.timer_cap_s tipado en GameConfig")
	assert_eq(Hud.DEFAULT_TIMER_CAP_S, int(GameConfig.DEFAULT_TIMER_CAP_S), "un solo literal 5999")


func test_mines_counter_format() -> void:
	assert_eq(Hud.format_mines(15), "15")
	assert_eq(Hud.format_mines(-2), "−2", "U+2212")
	assert_eq(Hud.format_mines(-85), "−85")
	assert_eq(Hud.format_mines(-2, "-"), "-2", "Fuente sin U+2212")
