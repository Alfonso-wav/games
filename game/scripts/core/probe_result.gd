class_name ProbeResult
extends RefCounted
## Resultado de BoardModel.probe(). Solo datos: Board decide cómo presentarlo (anillos,
## retardos, señales de Events) y qué comunicar a GameState.

enum Outcome {
	IGNORED,  ## Fuera del tablero o partida ya terminada. No pasa nada.
	BLOCKED,  ## Losa con bandera o ya abierta.
	OPENED,   ## Se abrieron una o más losas seguras.
	MINE,     ## Se sondeó una mina: derrota.
}

var outcome: Outcome = Outcome.IGNORED
## Celda sondeada, Vector2i(col, row).
var cell: Vector2i = Vector2i.ZERO
## true si este sondeo colocó las minas (primer sondeo válido de la ronda).
var was_first_probe: bool = false
## Celdas abiertas en orden BFS. opened[i] pertenece al anillo rings[i] (0 = la sondeada).
var opened: Array[Vector2i] = []
var rings: Array[int] = []
## Celdas a las que la cascada les quitó la bandera (subconjunto de opened).
var unflagged: Array[Vector2i] = []
## true si tras este sondeo están abiertas todas las seguras.
var won: bool = false
## Si won: minas que recibieron bandera automática, en orden row/col.
var auto_flagged: Array[Vector2i] = []


## Celdas agrupadas por anillo: [[anillo 0], [anillo 1], ...]. Para emitir ring_opened.
func get_rings() -> Array[Array]:
	var grouped: Array[Array] = []
	for i: int in opened.size():
		var ring: int = rings[i]
		while grouped.size() <= ring:
			var empty: Array[Vector2i] = []
			grouped.append(empty)
		grouped[ring].append(opened[i])
	return grouped
