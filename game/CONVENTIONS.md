# Convenciones de código — Godot 4.8 / GDScript

Las aplica la revisión de código (gameplay-programmer). Si un cambio no las cumple, la revisión es
**Cambios requeridos**, con la referencia `fichero:línea`.

## 1. Tipado estático

- Todo va tipado: variables, miembros, parámetros, retornos, bucles y arrays.
  ```gdscript
  var speed: float = 4.0
  var cells: Array[Vector2i] = []
  func probe(cell: Vector2i) -> ProbeResult:
  for c: Vector2i in cells:
  ```
- `:=` solo cuando el tipo se ve en la misma línea: `var model := BoardModel.new()`.
- Las funciones que no devuelven nada declaran `-> void`.
- `Variant` solo cuando el valor es de verdad dinámico (JSON) y se convierte enseguida.
- Los warnings del editor se corrigen. `@warning_ignore` solo con un motivo, en la línea afectada
  o en un bloque `@warning_ignore_start/restore`.
- Parámetros que un manejador no usa: prefijo `_` (`func _on_game_lost(_cell: Vector2i)`), como en
  `audio.gd`. Es más corto que `@warning_ignore("unused_parameter")`; lo existente se cambia al tocarlo.
- Continuación de línea con `\` al final. Ojo al escribir GDScript desde un heredoc de Bash: la
  herramienta convierte `\\` en `\` y la continuación se pierde (T-014). Usad Edit/Write o `chr(92)`.

## 2. Nombres

| Qué | Estilo | Ejemplo |
|---|---|---|
| Ficheros (.gd, .tscn, assets) | `snake_case`, en inglés y sin tildes | `camera_rig.gd`, `tile.tscn` |
| `class_name`, nodos de escena | `PascalCase` | `BoardModel`, `CameraRig` |
| Funciones, variables, señales | `snake_case` | `resolve_probe`, `facing_sector` |
| Constantes, valores de enum | `UPPER_SNAKE` | `SECTOR_COUNT`, `Phase.PLAYING` |
| Privado (miembros y métodos internos) | prefijo `_` | `_open_from`, `_rng` |
| Manejadores de señal | `_on_<emisor>_<señal>` | `_on_board_reset` |
| Acciones de input | `snake_case` | `move_forward`, `probe` |

- El nombre del fichero coincide con la clase: `board_model.gd` → `class_name BoardModel`.
- Los comentarios van en español. Los identificadores, en inglés.
- El protagonista se llama `mole` en el código, las escenas y los assets (spec T-003).

## 3. Estructura de un script

Una clase por script, en este orden:

```gdscript
class_name Foo            # (sin class_name si es un autoload)
extends Node3D
## Comentario de documentación: qué es y de qué NO se encarga.

signal something_happened(value: int)

enum State { A, B }
const MAX_ITEMS: int = 8

@export var tile_scene: PackedScene

var public_member: int = 0
var _private_member: float = 0.0

@onready var _label: Label = %Label

func _ready() -> void: ...
func _process(delta: float) -> void: ...
# Métodos públicos
# Métodos privados (_)
# Manejadores de señal (_on_…)
```

- No se usan clases internas (`class X:`). Si hace falta otra clase, va en otro fichero.
- Las funciones deben ser cortas. Si una función pasa de ~40 líneas, se divide.

## 4. Señales y comunicación

- Las señales se nombran en **pasado**: `flag_placed`, `probe_impacted`, `game_won`. Hay una
  excepción: las de la tabla de la spec T-003 §13 se usan **exactamente** como están, por ejemplo `restart_hold_progress`.
- Las señales y los parámetros van tipados: `signal tile_opened(cell: Vector2i, number: int)`.
- Hechos globales → `Events.<señal>.emit(...)`. Solo emite el dueño que figura en ARCHITECTURE.md §5.
- Petición a un hermano → señal local, que conecta `Main`. Los padres llaman a los hijos con métodos
  y los hijos avisan a los padres con señales. Un nodo nunca busca a sus hermanos.
- Las conexiones se hacen en código (`_ready`) y no en el inspector, para que se vean en la revisión.
- Se usa `signal.connect(callable)` y nunca la forma con cadenas (`connect("x", self, "y")`).

## 5. Nodos y rutas

- Dentro de la propia escena: `%NombreUnico` (con «Access as Unique Name») o
  `@onready var _x: Tipo = $Hijo`.
- Están prohibidos `get_node("../…")`, `get_parent().get_parent()`, `/root/...` y
  `get_tree().current_scene.find_child(...)`.
- Entre escenas: las referencias se inyectan (`Main` asigna `mole.board = board`) o se exportan con tipo
  (`@export var target: Node3D`).
- Los autoloads se usan por su nombre (`GameState`, `Events`). No se crean más autoloads sin pasar por el lead.

## 6. Datos y valores ajustables

- **Ningún número de tuning va en el código.** Se lee de `GameState.config` (`board.json`).
- `@export` sirve para referencias a escenas o recursos y para ajustes visuales que no son de diseño.
- Las rutas de assets van en las escenas o en `@export`, no en cadenas dentro de los scripts. La
  excepción es `GameConfig.DEFAULT_PATH`.
- Los textos que ve el jugador salen de `ui_text.json` por clave y nunca se escriben en el código.

## 7. Tiempo, pausa y reinicio

- Todo lo que la spec programa con retardo se hace con `GameState.call_later(delay, callable)`.
  No se usan `await get_tree().create_timer()` sueltos: el reinicio no los cancelaría.
- Los tweens se crean con `create_tween()` desde un nodo de `World`, para que hereden la pausa.
  Antes de crear uno nuevo sobre el mismo nodo, se mata el anterior (`_tween.kill()`).
- Cada nodo con estado escucha `Events.board_reset` y vuelve a su estado inicial **sin animación**.

## 8. Lógica pura y tests

- Las reglas van en `scripts/core/` (`RefCounted`, sin nodos, sin autoloads y sin `Input`).
- Cada cambio en `core/` lleva un test en `tests/core/`.
- Tests: `@tool`, `extends McpTestSuite`, un `suite_name()` único, métodos `test_*` síncronos y con
  al menos un `assert_*`. Los mensajes de los assert explican qué regla se rompe.

## 9. Errores y logs

- Los fallos de datos o de configuración usan `push_error("Clase: qué pasa y cómo arreglarlo")`.
- `print()` no se queda en el código entregado. Para trazas temporales, `print_debug` y se borran antes de la revisión.
- `assert()` solo para invariantes internas (en la build de release no se ejecuta).
- Un cambio no está listo si `logs_read` (editor y juego) muestra errores o warnings nuevos.

## 10. Formato

- Se indenta con tabuladores, como en el estilo por defecto de Godot.
- Hay dos líneas en blanco entre funciones y una entre bloques lógicos.
- Las líneas tienen como mucho unos 110 caracteres.
- Los números van con decimales explícitos cuando el tipo es float: `0.0`, `1.0`.
