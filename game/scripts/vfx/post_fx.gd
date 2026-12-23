extends ColorRect
## dy_post en pantalla (T-037.A3, Ximena Rauch). Corte seco a la señal de vigilancia en «Mirar»
## (guía §B7.2): crt_amount salta a 1 mientras GameState.is_looking. Solo cambia con
## Events.look_view_changed (T-037.15, M8): nada se consulta por frame.

var _mat: ShaderMaterial


func _ready() -> void:
	_mat = material as ShaderMaterial
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	Events.look_view_changed.connect(_on_look_view_changed)
	_on_look_view_changed(GameState.is_looking)


func _on_look_view_changed(active: bool) -> void:
	if _mat != null:
		_mat.set_shader_parameter(&"crt_amount", 1.0 if active else 0.0)
