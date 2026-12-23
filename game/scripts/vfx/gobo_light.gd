class_name GoboLight
extends SpotLight3D
## L2: foco de seguimiento con recorte cuadrado (T-037.A4, Ximena Rauch). Va de hijo del resaltado
## de board.tscn, así que se mueve (con el deslizamiento de spec 2.0 V.4) y se oculta con él.
## Colores de board.json › target_spot. T-037.9: board.gd le pasa el estado con set_spot_state()
## (baliza o «bloqueado» = color_flagged; spec V.4); ya no se deduce comparando colores.
## T-079h (decisión de Johannes): esta luz es el selector. Fría y tenue (#BFD8E6), respira ±8 % a 0,5 Hz
## y al sondear parpadea como un neón defectuoso (2 cortes), nunca un flash blanco. Las esquinas del contorno
## (ms_gobo_outline) respiran con ella y pasan a ámbar con baliza.
## T-079r (revisión de Carla): SpillRim, hermana de esta luz, es el rebote cian de la losa iluminada sobre
## Tento (solo su capa, sin sombra ni niebla): con la cámara detrás, la losa objetivo queda delante de él y hace
## de contraluz. Respira y parpadea con el foco y se apaga con él (L-085).

## Respiración: amplitud (fracción) y frecuencia (Hz).
@export_range(0.0, 0.3) var breath_amount: float = 0.08
@export_range(0.05, 3.0) var breath_hz: float = 0.5
## Parpadeo al sondear: duración de cada corte y de cada vuelta (s). Dos cortes = «2 ticks».
@export_range(0.01, 0.2) var flicker_tick_s: float = 0.05
## Lo que queda de luz en un corte (un neón que falla no se apaga del todo: chisporrotea).
@export_range(0.0, 1.0) var flicker_low: float = 0.15
## T-079r: energía nominal del rim cian sobre Tento (SpillRim). Con baliza toma el ámbar de las esquinas.
@export_range(0.0, 4.0) var spill_rim_energy: float = 1.2
@export var spill_rim_color: Color = Color("#6FB7C9")
@export var spill_rim_color_flagged: Color = Color(0.62, 0.42, 0.17)

var _src: ShaderMaterial
var _rim: OmniLight3D
var _normal: Color = Color("#BFD8E6")
var _flagged: Color = Color("#FFC25A")
var _base_energy: float = 1.0
var _t: float = 0.0
var _flicker_t: float = -1.0
var _flicker_cuts: int = 2
var _corner_arm: float = 0.16
var _corner_line_half: float = 0.007
var _corner_color: Color = Color("#6FB7C9")
var _corner_color_flag: Color = Color(0.62, 0.42, 0.17)


func _ready() -> void:
	var parent := get_parent() as GeometryInstance3D
	if parent != null:
		_src = parent.material_override as ShaderMaterial
		_rim = parent.get_node_or_null(^"SpillRim") as OmniLight3D
	var config: GameConfig = GameState.config
	if config != null:
		_normal = config.get_color("target_spot", "color_normal", _normal)
		_flagged = config.get_color("target_spot", "color_flagged", _flagged)
		# T-037.15 fase 2 (A4): la energía sale de board.json; board.tscn ya no la fija (target_spot.energy).
		light_energy = config.get_float("target_spot", "energy", light_energy)
		# T-079v (L-110): claves del selector v3; el valor fijo de arriba es el defecto si falta la clave.
		var ts: Dictionary = config.get_section("target_spot")
		breath_amount = float(ts.get("breath_amount", breath_amount))
		breath_hz = float(ts.get("breath_hz", breath_hz))
		_corner_arm = float(ts.get("corner_arm_ratio", _corner_arm))
		_corner_line_half = float(ts.get("corner_line_half_ratio", _corner_line_half))
		_corner_color = Color(str(ts.get("corner_color", _corner_color.to_html(false))))
		var cf: Variant = ts.get("corner_color_flag", null)
		if cf is Array and (cf as Array).size() >= 3:
			_corner_color_flag = Color(float(cf[0]), float(cf[1]), float(cf[2]))
		_flicker_cuts = int(ts.get("probe_flicker_cuts", _flicker_cuts))
		flicker_tick_s = float(ts.get("probe_flicker_tick_s", flicker_tick_s))
		flicker_low = float(ts.get("probe_flicker_low", flicker_low))
		spill_rim_energy = float(ts.get("spill_rim_energy", spill_rim_energy))
	_base_energy = light_energy
	if _src != null:
		_src.set_shader_parameter(&"arm_ratio", _corner_arm)
		_src.set_shader_parameter(&"line_ratio", _corner_line_half)
		_src.set_shader_parameter(&"corner_color", _corner_color)
		_src.set_shader_parameter(&"corner_color_flag", _corner_color_flag)
	set_spot_state(false)
	Events.tile_probed.connect(_on_tile_probed)


## T-079s (revisión T-078g): método con nombre en vez de lambda, para poder desconectarlo.
func _on_tile_probed(_c: Vector2i) -> void:
	_flicker_t = 0.0


## flagged = losa con baliza o destello de «bloqueado» (color_flagged); si no, color_normal.
func set_spot_state(flagged: bool) -> void:
	light_color = _flagged if flagged else _normal
	if _src != null:
		_src.set_shader_parameter(&"gobo_color", light_color)
		_src.set_shader_parameter(&"flagged", 1.0 if flagged else 0.0)
	if _rim != null:
		_rim.light_color = spill_rim_color_flagged if flagged else spill_rim_color


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		if _rim != null:
			_rim.light_energy = 0.0
		return
	_t += delta
	var k: float = 1.0 + breath_amount * sin(TAU * breath_hz * _t)
	if _flicker_t >= 0.0:
		_flicker_t += delta
		# corte, vuelve, corte, vuelve: 4 tramos de flicker_tick_s.
		var seg: int = int(_flicker_t / flicker_tick_s)
		if seg >= 4:
			_flicker_t = -1.0
		elif seg % 2 == 0:
			k *= flicker_low
	light_energy = _base_energy * k
	if _rim != null:
		# L-085: el derrame solo existe si el foco está encendido.
		_rim.light_energy = spill_rim_energy * k
	if _src != null:
		_src.set_shader_parameter(&"pulse", k)
