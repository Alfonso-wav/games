class_name JsonFile
extends RefCounted
## Lectura de ficheros JSON de datos (T-014 L1). Un único sitio para «existe, se parsea, la raíz es un
## objeto, y si no, error con la ruta». Lo usan GameConfig, UiText y HumanoidRetargetTools.


## Objeto raíz del JSON de path, o null (con push_error «<who>: …» que nombra la ruta) si el fichero
## no existe, no es JSON válido o su raíz no es un objeto. who identifica a quien lo pide en el error.
## quiet = true: no llama a push_error (los tests de camino negativo no ensucian la salida con ERROR);
## el mensaje queda en last_error. last_error se vacía en cada lectura.
static var last_error: String = ""


static func load_dictionary(path: String, who: String = "JsonFile", quiet: bool = false) -> Variant:
	last_error = ""
	if not FileAccess.file_exists(path):
		_fail("%s: no existe %s" % [who, path], quiet)
		return null
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK:
		_fail("%s: %s no es JSON válido (línea %d: %s)"
				% [who, path, json.get_error_line(), json.get_error_message()], quiet)
		return null
	if not json.data is Dictionary:
		_fail("%s: la raíz de %s no es un objeto JSON" % [who, path], quiet)
		return null
	return json.data


static func _fail(message: String, quiet: bool) -> void:
	last_error = message
	if not quiet:
		push_error(message)
