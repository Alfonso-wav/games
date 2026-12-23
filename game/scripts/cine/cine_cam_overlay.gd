class_name CineCamOverlay
extends CanvasLayer
## T-049i.5 (plan §9.2, revisión T-049r de Carla): rótulo de cámara de vigilancia del plano 6 de la
## apertura. «● CAM 2 · REC» en rojo con el punto parpadeando al segundo (va con el cam_beep),
## código de tiempo HH:MM:SS corriendo desde 20:00:03, viñeta y grano. Se construye en código:
## sin escena ni shader en disco (PLACEHOLDER_ del shader hasta que lookdev haga el suyo).

const GRAIN_SHADER: String = """
shader_type canvas_item;
uniform float vignette = 0.55;
uniform float grain = 0.09;
uniform float scan = 0.06;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void fragment() {
	vec2 uv = SCREEN_UV;
	float d = distance(uv, vec2(0.5));
	float v = smoothstep(0.35, 0.85, d) * vignette;
	float n = hash(floor(FRAGCOORD.xy * 0.5) + vec2(floor(TIME * 24.0) * 7.0)) - 0.5;
	float s = sin(FRAGCOORD.y * 1.6) * 0.5 + 0.5;
	COLOR = vec4(vec3(0.5 + n), 1.0) * grain + vec4(0.0, 0.0, 0.0, v + s * scan);
}
"""

@export var label_key: String = "crt_cam"
## Código de tiempo de partida (segundos del día): 20:00:03.
@export var timecode_start_s: float = 72003.0
@export var rec_color: Color = Color(0.86, 0.1, 0.08)
@export var font_size: int = 30
@export var margin_px: int = 40

var _t: float = 0.0
var _dot: Label
var _label: Label
var _time: Label


func _ready() -> void:
	layer = 15
	visible = false
	process_mode = Node.PROCESS_MODE_ALWAYS
	var fx := ColorRect.new()
	fx.name = "Grain"
	fx.set_anchors_preset(Control.PRESET_FULL_RECT)
	fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shader := Shader.new()
	shader.code = GRAIN_SHADER
	var mat := ShaderMaterial.new()
	mat.shader = shader
	fx.material = mat
	add_child(fx)
	var row := HBoxContainer.new()
	row.position = Vector2(margin_px, margin_px)
	row.add_theme_constant_override("separation", 12)
	add_child(row)
	_dot = _make_label("●", rec_color)
	row.add_child(_dot)
	var text := UiText.load_from_file()
	_label = _make_label(text.get_text(label_key) if text != null and text.has_key(label_key) else "CAM 2 · REC", rec_color)
	row.add_child(_label)
	_time = _make_label("", Color(0.92, 0.9, 0.86))
	_time.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_time.position = Vector2(-margin_px - 220, margin_px)
	_time.size = Vector2(220, font_size + 8)
	_time.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(_time)
	set_process(false)


func _make_label(text: String, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.7))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func show_overlay() -> void:
	_t = 0.0
	visible = true
	set_process(true)
	_refresh()


func hide_overlay() -> void:
	visible = false
	set_process(false)


func _process(delta: float) -> void:
	_t += delta
	_refresh()


func _refresh() -> void:
	_time.text = timecode(timecode_start_s + _t)
	_dot.modulate.a = 1.0 if fmod(_t, 1.0) < 0.5 else 0.0


## HH:MM:SS (pura, para tests).
static func timecode(seconds: float) -> String:
	var s: int = int(floor(seconds))
	return "%02d:%02d:%02d" % [(s / 3600) % 24, (s / 60) % 60, s % 60]
