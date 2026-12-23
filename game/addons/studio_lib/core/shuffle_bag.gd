class_name ShuffleBag
extends RefCounted
## Bolsa barajada (T-049i.5, regla de dos: CrtScreens ya la usaba y TypewriterLabel la necesita).
## Saca todos los índices 0..count-1 en orden aleatorio antes de repetir ninguno. La forma estática
## trabaja sobre un Array[int] del llamador; la instancia además evita repetir en el cambio de bolsa.

var count: int = 0
var rng: RandomNumberGenerator
var _bag: Array[int] = []
var _last: int = -1


func _init(item_count: int = 0, generator: RandomNumberGenerator = null) -> void:
	count = item_count
	rng = generator if generator != null else RandomNumberGenerator.new()
	if generator == null:
		rng.randomize()


## Siguiente índice. Nunca repite el anterior, tampoco al rellenar la bolsa (si count > 1).
func next() -> int:
	if count <= 1:
		return 0
	if _bag.is_empty():
		fill(_bag, count, rng)
		if _bag[0] == _last:
			var j: int = rng.randi_range(1, _bag.size() - 1)
			_bag[0] = _bag[j]
			_bag[j] = _last
	_last = _bag.pop_front()
	return _last


## Rellena bag con 0..count-1 barajados (Fisher-Yates).
static func fill(bag: Array[int], item_count: int, generator: RandomNumberGenerator) -> void:
	bag.clear()
	for i in item_count:
		bag.append(i)
	for i in range(item_count - 1, 0, -1):
		var j: int = generator.randi_range(0, i)
		var tmp: int = bag[i]
		bag[i] = bag[j]
		bag[j] = tmp


## Forma sin estado propio: saca de bag y la rellena cuando se vacía.
static func next_from(bag: Array[int], item_count: int, generator: RandomNumberGenerator) -> int:
	if item_count <= 1:
		return 0
	if bag.is_empty():
		fill(bag, item_count, generator)
	return bag.pop_front()
