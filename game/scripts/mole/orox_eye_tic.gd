class_name OroxEyeTic
extends Node
## T-181 (D-019): tic del ojo izquierdo de Orox. A intervalos aleatorios la emisión del ojo baja de
## `base_energy` (3,6) a base_energy * energy_factor (~0,58, la mitad) y vuelve; si la malla trae la blend shape
## `eye_tic` (orox_v2, T-174) se anima a la vez con el mismo pulso. Sin blend shape solo hay emisión, sin error.
## Identidad: tic inquietante y sutil, corto y sin patrón fijo (intervalo aleatorio), nada caricaturesco.
##
## Material: se usa una COPIA local del surface_material_override del ojo (duplicate). Así el .tres compartido
## (orox_eye_L.tres) nunca se modifica en runtime ni se ensucia al guardar la escena; el tic escribe solo en
## la instancia y nunca en el glb (informe T-169).
## Cableado (T-174): nodo hijo de Mole con `eye_mesh` apuntando a orox_eye_L (v3; v2 era Orox_eye_L). No hace falta tocar nada más.
##
## T-209.6a (Orox v3): además del ojo L, auto-detecta (hermanos de `eye_mesh`, sin distinguir mayúsculas)
## `orox_eye_R`, `orox_cornea_L/R` y las Light3D hijas de los ojos (sockets de luz de contacto). Si el material del ojo
## es un ShaderMaterial, el tic escala los uniforms `iris_energy_uniform` y `core_energy_uniform` (copia local, igual
## que en v2); si es StandardMaterial3D, la emisión. Las córneas no se modifican: se resuelven solo para exponerlas.
## v2 no tiene esos nodos: lo que falta se ignora sin error. `restore()` devuelve todo al reposo (reentrada).
##
## T-240 (D-019, T-191): el tic es SOLO del ojo izquierdo. El ojo R se resuelve (copia local, para el controlador de
## estados) pero el tic no lo escala ni mueve su blend shape; solo se escalan las luces del ojo L. Con un
## OroxEyeController al lado (`external_driver = true`) el tic deja de escribir energía y luces: el controlador lee
## `current_factor()` y lo multiplica al final (spec orox_v3_eyes §3.5). La blend shape la sigue moviendo el tic.

## MeshInstance3D del ojo izquierdo.
@export var eye_mesh: MeshInstance3D
## Ojo derecho (v3). Vacío = se busca `orox_eye_R` entre los hermanos de `eye_mesh`; si no existe, solo hay ojo L.
@export var eye_mesh_r: MeshInstance3D
## Nombre del material del ojo L (resource_name o nombre de fichero). La superficie se busca por él (T-199).
## El del R se deriva cambiando el sufijo _L por _R.
@export var eye_material_name: StringName = &"orox_eye_L"
## RESPALDO si ninguna superficie lleva ese material. En orox_v2 la superficie 0 es el borde y el ojo es la 1 (T-174).
@export var surface_index: int = 1
## Nombre de la blend shape del tic (opcional).
@export var blend_shape_name: StringName = &"eye_tic"
## Uniforms float del ShaderMaterial del ojo v3 que llevan energía (se escalan con el tic). Ausentes = se ignoran.
@export var iris_energy_uniform: StringName = &"iris_energy"
@export var core_energy_uniform: StringName = &"core_energy"
## Reposo si el uniform no tiene valor ni defecto legible (brief T-209: iris 3-4, núcleo 6-8).
@export var iris_energy_fallback: float = 3.5
@export var core_energy_fallback: float = 7.0
## Luces extra a escalar con el tic (v3: OmniLight3D de contacto). Vacío = las Light3D hijas de los ojos.
@export var eye_lights: Array[Light3D] = []
## Pausa entre tics, aleatoria en [min, max] segundos.
@export_range(0.1, 60.0, 0.1) var interval_min_s: float = 4.0
@export_range(0.1, 60.0, 0.1) var interval_max_s: float = 11.0
## Duración de un tic completo (bajada y vuelta).
@export_range(0.05, 3.0, 0.01) var duration_s: float = 0.35
## Emisión en el punto más bajo = energía base * factor (0,5 = mitad).
@export_range(0.0, 1.0, 0.01) var energy_factor: float = 0.5
## Energía de reposo (solo StandardMaterial3D). Si es <= 0 se lee del material al resolverlo.
@export var base_energy: float = 0.0
## Semilla del azar; 0 = aleatoria (en juego), distinta de 0 = reproducible (tests).
@export var rng_seed: int = 0
@export var enabled: bool = true

## T-240: true = un OroxEyeController escribe energía y luces y multiplica `current_factor()` al final.
var external_driver: bool = false
## T-240: el controlador lo pone a true en estados sin tic (defeat, defeat_loop). Mismo efecto que enabled = false.
var suppressed: bool = false

var _material: StandardMaterial3D
var _shape_index: int = -1
## Un registro por ojo resuelto: {mesh, material, shape, uniforms: {nombre: reposo}}.
var _eyes: Array[Dictionary] = []
var _cornea: Array[MeshInstance3D] = []
var _light_base: Dictionary = {}
var _rng := RandomNumberGenerator.new()
var _wait_left_s: float = 0.0
## Tiempo dentro del tic en curso; < 0 = en espera.
var _tic_t_s: float = -1.0
var _resolved: bool = false


func _ready() -> void:
	if rng_seed != 0:
		_rng.seed = rng_seed
	else:
		_rng.randomize()
	_wait_left_s = _next_interval()
	resolve()


func _exit_tree() -> void:
	restore()


## Busca materiales, blend shapes, ojo R, córneas y luces. Idempotente; se reintenta si el ojo aún no estaba listo.
func resolve() -> void:
	if _resolved or eye_mesh == null:
		return
	_eyes.clear()
	_cornea.clear()
	_light_base.clear()
	var surf: int = find_eye_surface()
	var l_rec: Dictionary = _bind_eye(eye_mesh, surf)
	if not l_rec.is_empty():
		_eyes.append(l_rec)
		_material = l_rec["material"] as StandardMaterial3D
		_shape_index = int(l_rec["shape"])
	if eye_mesh_r == null:
		eye_mesh_r = _sibling(&"orox_eye_R") as MeshInstance3D
	if eye_mesh_r != null and eye_mesh_r != eye_mesh:
		var r_rec: Dictionary = _bind_eye(eye_mesh_r, _find_surface(eye_mesh_r, _name_for_r(), -1))
		if not r_rec.is_empty():
			_eyes.append(r_rec)
	for cname: StringName in [&"orox_cornea_L", &"orox_cornea_R"]:
		var c: MeshInstance3D = _sibling(cname) as MeshInstance3D
		if c != null:
			_cornea.append(c)
	_collect_lights()
	_resolved = not _eyes.is_empty()


## Crea la copia local del material del ojo y anota sus valores de reposo. {} si no hay material usable.
func _bind_eye(mesh: MeshInstance3D, surf: int) -> Dictionary:
	var src: Material = _surface_material_of(mesh, surf)
	var uniforms: Dictionary = {}
	var local: Material = null
	if src is StandardMaterial3D:
		local = src.duplicate() as StandardMaterial3D
		if base_energy <= 0.0:
			base_energy = (local as StandardMaterial3D).emission_energy_multiplier
		uniforms[&""] = base_energy
	elif src is ShaderMaterial and (src as ShaderMaterial).shader != null:
		local = src.duplicate() as ShaderMaterial
		for pair: Array in [[iris_energy_uniform, iris_energy_fallback], [core_energy_uniform, core_energy_fallback]]:
			var uname: StringName = pair[0]
			if _shader_has_uniform(local as ShaderMaterial, uname):
				uniforms[uname] = _uniform_rest(local as ShaderMaterial, uname, float(pair[1]))
	if local == null:
		return {}
	mesh.set_surface_override_material(surf, local)
	return {"mesh": mesh, "material": local, "shape": mesh.find_blend_shape_by_name(blend_shape_name), "uniforms": uniforms}


func _shader_has_uniform(mat: ShaderMaterial, uname: StringName) -> bool:
	return shader_has_uniform(mat, uname)


func _uniform_rest(mat: ShaderMaterial, uname: StringName, fallback: float) -> float:
	return shader_uniform_rest(mat, uname, fallback)


## T-240: compartido con OroxEyeController. true si el shader del material declara el uniform.
static func shader_has_uniform(mat: ShaderMaterial, uname: StringName) -> bool:
	if uname == &"" or mat == null or mat.shader == null:
		return false
	for u: Dictionary in mat.shader.get_shader_uniform_list():
		if StringName(u.get("name", "")) == uname:
			return true
	return false


## T-240: valor de reposo de un uniform float (parámetro, si no el defecto del shader, si no `fallback`; nunca <= 0).
static func shader_uniform_rest(mat: ShaderMaterial, uname: StringName, fallback: float) -> float:
	var v: Variant = mat.get_shader_parameter(uname)
	if v == null:
		v = RenderingServer.shader_get_parameter_default(mat.shader.get_rid(), uname)
	return float(v) if (v is float or v is int) and float(v) > 0.0 else fallback


func _name_for_r() -> String:
	var n: String = String(eye_material_name)
	return n.trim_suffix("_L") + "_R" if n.ends_with("_L") else n + "_R"


## Hermano de eye_mesh por nombre, sin distinguir mayúsculas (v2 usa Orox_eye_L, v3 orox_eye_L).
func _sibling(wanted: StringName) -> Node:
	if eye_mesh == null or eye_mesh.get_parent() == null:
		return null
	for c: Node in eye_mesh.get_parent().get_children():
		if String(c.name).to_lower() == String(wanted).to_lower():
			return c
	return null


func _collect_lights() -> void:
	var found: Array[Light3D] = []
	for l: Light3D in eye_lights:
		if l != null:
			found.append(l)
	if found.is_empty() and not _eyes.is_empty():
		# T-240: solo las luces del ojo L (índice 0); la del R no parpadea con el tic.
		for n: Node in (_eyes[0]["mesh"] as Node).find_children("*", "Light3D", true, false):
			found.append(n as Light3D)
	for l: Light3D in found:
		_light_base[l] = l.light_energy


## Superficie del ojo L: la primera cuyo material (override o de la malla) se llama `eye_material_name`;
## si no hay, `surface_index`; -1 si no hay malla o el respaldo cae fuera de rango.
func find_eye_surface() -> int:
	return _find_surface(eye_mesh, String(eye_material_name), surface_index)


func _find_surface(mesh: MeshInstance3D, wanted: String, fallback: int) -> int:
	if mesh == null or mesh.mesh == null:
		return -1
	var count: int = mesh.mesh.get_surface_count()
	for i: int in count:
		if _material_matches(_surface_material_of(mesh, i), wanted):
			return i
	return fallback if fallback >= 0 and fallback < count else -1


func _surface_material(i: int) -> Material:
	return _surface_material_of(eye_mesh, i)


func _surface_material_of(mesh: MeshInstance3D, i: int) -> Material:
	if mesh == null or mesh.mesh == null or i < 0 or i >= mesh.mesh.get_surface_count():
		return null
	var m: Material = mesh.get_surface_override_material(i)
	return m if m != null else mesh.mesh.surface_get_material(i)


func _material_matches(m: Material, wanted: String) -> bool:
	if m == null:
		return false
	return m.resource_name == wanted or m.resource_path.get_file().get_basename() == wanted


func has_blend_shape() -> bool:
	return _shape_index >= 0


func get_material() -> StandardMaterial3D:
	return _material


## Material local del ojo (L = 0, R = 1) sea cual sea su tipo; null si no existe.
func get_eye_material(index: int = 0) -> Material:
	return _eyes[index]["material"] as Material if index >= 0 and index < _eyes.size() else null


func eye_count() -> int:
	return _eyes.size()


func cornea_count() -> int:
	return _cornea.size()


func light_count() -> int:
	return _light_base.size()


## T-240: malla del ojo resuelto (L = 0, R = 1); null si no existe.
func get_eye_mesh(index: int = 0) -> MeshInstance3D:
	return _eyes[index]["mesh"] as MeshInstance3D if index >= 0 and index < _eyes.size() else null


## T-240: reposo de los uniforms del ojo capturado al resolverlo ({nombre: valor}; &"" = emisión v2).
func get_eye_rest(index: int = 0) -> Dictionary:
	return (_eyes[index]["uniforms"] as Dictionary).duplicate() if index >= 0 and index < _eyes.size() else {}


## T-240: luces que escala el tic (solo las del ojo L).
func get_lights() -> Array[Light3D]:
	var out: Array[Light3D] = []
	for l: Light3D in _light_base:
		out.append(l)
	return out


## T-240: multiplicador del tic ahora mismo (1 en reposo, energy_factor en el pico). Capa final del controlador.
func current_factor() -> float:
	return lerpf(1.0, energy_factor, pulse_at(_tic_t_s))


## true mientras dura un tic.
func is_ticking() -> bool:
	return _tic_t_s >= 0.0


## Pulso 0..1 para un instante t del tic: sube y baja suave (seno al cuadrado), 0 fuera del tic.
func pulse_at(t_s: float) -> float:
	if t_s < 0.0 or t_s > duration_s or duration_s <= 0.0:
		return 0.0
	return pow(sin(PI * t_s / duration_s), 2.0)


## Energía de emisión para un pulso 0..1.
func energy_for_pulse(pulse: float) -> float:
	return lerpf(base_energy, base_energy * energy_factor, clampf(pulse, 0.0, 1.0))


func _next_interval() -> float:
	var lo: float = minf(interval_min_s, interval_max_s)
	var hi: float = maxf(interval_min_s, interval_max_s)
	return _rng.randf_range(lo, hi)


## Lanza un tic ya (los tests y el cine pueden forzarlo). Si ya hay uno en curso, reinicia el pulso.
func trigger() -> void:
	_start_tic()


## Arranque único del tic (forzado o por temporizador): pulso a 0 s y SFX en el mismo instante (T-202).
func _start_tic() -> void:
	_tic_t_s = 0.0
	var tree := Engine.get_main_loop() as SceneTree
	var audio: Node = tree.root.get_node_or_null("Audio") if tree != null else null
	if audio != null and audio.has_method("play_orox_eye_tic"):
		audio.call("play_orox_eye_tic")


## Corta cualquier tic y deja ojos, blend shapes y luces en su valor de reposo (reentrada y salida del árbol).
func restore() -> void:
	_tic_t_s = -1.0
	_apply(0.0)


## Avanza el temporizador. _process la llama; los tests, a mano.
func advance(delta: float) -> void:
	if not _resolved:
		resolve()
	if not enabled or suppressed:
		return
	if _tic_t_s >= 0.0:
		_tic_t_s += delta
		if _tic_t_s >= duration_s:
			_tic_t_s = -1.0
			_wait_left_s = _next_interval()
	else:
		_wait_left_s -= delta
		if _wait_left_s <= 0.0:
			_start_tic()
	_apply(pulse_at(_tic_t_s))


func _apply(pulse: float) -> void:
	var p: float = clampf(pulse, 0.0, 1.0)
	if _eyes.is_empty():
		return
	# T-240: solo el ojo L (índice 0). El R queda en manos del controlador o en reposo.
	var rec: Dictionary = _eyes[0]
	# T-364b: con use_orox=false mole.gd libera el visual de Orox; el Variant evita asignar la instancia muerta a un tipo.
	var mesh_v: Variant = rec["mesh"]
	if not is_instance_valid(mesh_v):
		_eyes.clear()
		_resolved = false
		eye_mesh = null
		return
	var mesh: MeshInstance3D = mesh_v
	var shape: int = int(rec["shape"])
	if shape >= 0:
		mesh.set_blend_shape_value(shape, p)
	if external_driver:
		return
	var mat: Material = rec["material"]
	var uniforms: Dictionary = rec["uniforms"]
	for key: StringName in uniforms:
		var rest: float = float(uniforms[key])
		var v: float = lerpf(rest, rest * energy_factor, p)
		if mat is StandardMaterial3D:
			(mat as StandardMaterial3D).emission_energy_multiplier = v
		elif mat is ShaderMaterial:
			(mat as ShaderMaterial).set_shader_parameter(key, v)
	for l: Light3D in _light_base:
		if is_instance_valid(l):
			l.light_energy = lerpf(float(_light_base[l]), float(_light_base[l]) * energy_factor, p)


func _process(delta: float) -> void:
	advance(delta)
