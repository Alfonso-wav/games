class_name CineShotLight
extends Light3D
## T-049p3 (Ximena Rauch): luz de un solo plano de cine. Solo presentación: no toca lógica.
## Se enciende cuando la cámara activa está en el Marker3D del plano (la ponen ahí CineDirector o
## CineEndDirector) y se apaga en cuanto sale. Así el relleno de un plano no ensucia la partida.

## Marker3D del plano, relativo a esta luz (hermano en cine_stage.tscn).
@export var shot_marker: NodePath
## Distancia (m) entre la cámara activa y el marcador por debajo de la cual el plano cuenta como activo.
@export_range(0.01, 1.0) var match_radius_m: float = 0.15

var _marker: Node3D = null


func _ready() -> void:
	_marker = get_node_or_null(shot_marker) as Node3D
	visible = false
	# T-079g (aviso 2 de Junior, T-078e): solo sondea la cámara mientras hay cine. Los dos directores pasan por
	# GameState.set_cine, que emite Events.cine_state_changed.
	Events.cine_state_changed.connect(_on_cine_state_changed)
	_on_cine_state_changed(GameState.is_cine)


func _on_cine_state_changed(active: bool) -> void:
	set_process(active)
	if not active:
		visible = false


func _process(_delta: float) -> void:
	var cam: Camera3D = get_viewport().get_camera_3d()
	var on: bool = _marker != null and cam != null \
		and cam.global_position.distance_to(_marker.global_position) < match_radius_m
	if on != visible:
		visible = on
