extends Node
## Autoload «Audio» (ARCHITECTURE.md §5): reproduce los sonidos de la spec T-003 §13 escuchando
## Events. Nunca emite eventos de partida. Las rutas de los clips salen de board.json → audio.clips.
## Buses: Music, SFX y UI (default_bus_layout.tres). La música y ui_click siguen sonando en pausa
## (process_mode ALWAYS); el resto de efectos se pausan con el árbol (spec §13, nota 5).
## Se registra después de GameState, porque lee GameState.config en _ready.

const BUS_MUSIC: StringName = &"Music"
const BUS_SFX: StringName = &"SFX"
const BUS_UI: StringName = &"UI"
## T-056: bus de las capas de presión, con paso bajo en el efecto 0 (default_bus_layout.tres).
const BUS_PRESSURE: StringName = &"AmbientPressure"
const PRESSURE_LAYERS: Array[String] = ["l0_room", "l1_drone", "l2_pulse", "l3_strain"]
## Volumen de «mudo real» de una capa (por debajo de mute_db + 0,5 dB).
const SILENT_DB: float = -80.0
## T-045i: marcas de Events.footstep → familia de clips. step_good/step_bad son las que emite Mole (spec 2.0 V.3).
const STEP_KIND_FAMILY: Dictionary[StringName, StringName] = {
	&"good": &"good", &"step_good": &"good",
	&"bad": &"bad", &"step_bad": &"bad",
	&"drag": &"drag",
	&"cane": &"cane",
}

# T-045i (audio/briefs/T-045-audio.md, «Integración»): tres variaciones por familia, al azar sin repetir
# y tono ±step_pitch_random. Cada familia tiene su player: drag se solapa con bad y con su propio rabo.
@export var step_good_clips: Array[String] = [
	"res://assets/audio/sfx/footstep_good_01.ogg",
	"res://assets/audio/sfx/footstep_good_02.ogg",
	"res://assets/audio/sfx/footstep_good_03.ogg"]
@export var step_bad_clips: Array[String] = [
	"res://assets/audio/sfx/footstep_bad_01.ogg",
	"res://assets/audio/sfx/footstep_bad_02.ogg",
	"res://assets/audio/sfx/footstep_bad_03.ogg"]
@export var step_drag_clips: Array[String] = [
	"res://assets/audio/sfx/footstep_drag_01.ogg",
	"res://assets/audio/sfx/footstep_drag_02.ogg",
	"res://assets/audio/sfx/footstep_drag_03.ogg"]
@export var cane_clips: Array[String] = [
	"res://assets/audio/sfx/cane_strike_01.ogg",
	"res://assets/audio/sfx/cane_strike_02.ogg",
	"res://assets/audio/sfx/cane_strike_03.ogg"]
## T-045f: capa de cuero y varilla de la férula bajo el paso malo (audio/brief). Elige con ShuffleBag.
@export var step_splint_clips: Array[String] = [
	"res://assets/audio/sfx/splint_creak_01.ogg",
	"res://assets/audio/sfx/splint_creak_02.ogg",
	"res://assets/audio/sfx/splint_creak_03.ogg"]
@export var step_splint_db: float = -11.7
## T-079l: parpadeo de neon del selector al sondear. Elige con ShuffleBag.
@export var flicker_clips: Array[String] = [
	"res://assets/audio/sfx/selector_flicker_01.ogg",
	"res://assets/audio/sfx/selector_flicker_02.ogg",
	"res://assets/audio/sfx/selector_flicker_03.ogg"]
@export var flicker_db: float = 3.6
## T-378 (audio/plans/T-372 §3.1–3.2): excavar y duda de Tento. AudioStreamRandomizer sin repetir; ficheros a −30 LUFS, nivel de pasos.
@export var tento_dig_clips: Array[String] = [
	"res://assets/audio/sfx/tento_dig_01.ogg",
	"res://assets/audio/sfx/tento_dig_02.ogg",
	"res://assets/audio/sfx/tento_dig_03.ogg"]
@export var tento_hesitate_clips: Array[String] = [
	"res://assets/audio/sfx/tento_hesitate_01.ogg",
	"res://assets/audio/sfx/tento_hesitate_02.ogg",
	"res://assets/audio/sfx/tento_hesitate_03.ogg"]
@export var tento_dig_db: float = -6.0
@export var tento_can_drop_clips: Array[String] = [
	"res://assets/audio/sfx/tento_can_drop_01.ogg",
	"res://assets/audio/sfx/tento_can_drop_02.ogg"]
## T-385: golpe de la lata 0417 (T.5). Ficheros a pico -1,5 dBFS; nivel de SFX, bajar aqui si suena fuerte.
@export var tento_can_drop_db: float = -6.0
## T-444: eventos de la lata 0417 (spec T-442). dB relativos a tento_can_drop_db. Sin el fichero, el clip se salta sin error.
@export var can_rattle_clips: Array[String] = [
	"res://assets/audio/sfx/can_0417_rattle_01.ogg",
	"res://assets/audio/sfx/can_0417_rattle_02.ogg",
	"res://assets/audio/sfx/can_0417_rattle_03.ogg"]
@export var can_set_down_clips: Array[String] = [
	"res://assets/audio/sfx/can_0417_set_down_01.ogg",
	"res://assets/audio/sfx/can_0417_set_down_02.ogg",
	"res://assets/audio/sfx/can_0417_set_down_03.ogg"]
@export var can_lid_creak_clips: Array[String] = [
	"res://assets/audio/sfx/can_0417_lid_creak_01.ogg",
	"res://assets/audio/sfx/can_0417_lid_creak_02.ogg",
	"res://assets/audio/sfx/can_0417_lid_creak_03.ogg"]
## T-444: propuesta de nivel de Alfonso, por variacion (dB sobre la spec), la valida el CEO in-game. Clave = ruta del clip.
@export var can_clip_offset_db: Dictionary[String, float] = {
	"res://assets/audio/sfx/can_0417_lid_creak_01.ogg": 4.7,
	"res://assets/audio/sfx/can_0417_lid_creak_02.ogg": 6.6,
	"res://assets/audio/sfx/can_0417_lid_creak_03.ogg": 6.0,
	"res://assets/audio/sfx/can_0417_set_down_01.ogg": 4.3,
	"res://assets/audio/sfx/can_0417_set_down_03.ogg": 3.6,
	"res://assets/audio/sfx/can_0417_rattle_01.ogg": 5.0,
	"res://assets/audio/sfx/can_0417_rattle_03.ogg": 2.7}
@export var can_set_down_rel_db: float = -6.0
@export var can_lid_creak_rel_db: float = -10.0
@export var tento_hesitate_db: float = -6.0
@export var step_good_db: float = -6.2
@export var step_bad_db: float = -3.9
## T-073 (#13): el fichero de drag es ~8 dB más fuerte que good/bad; -14 lo deja a su par.
@export var step_drag_db: float = -5.7
## T-073 (#14): golpe, 2 dB sobre good/bad.
@export var cane_db: float = -3.5
## T-073 (#2, #3, #5, #6): nivel de los one-shots de partida (mapa de sonoridad).
@export var sting_win_db: float = 3.5
@export var sting_lose_db: float = 2.2
@export var tile_open_db: float = 3.2
@export var probe_hit_db: float = 5.1  # T-134b: tabla 2 daba 7,4; recortado por limitador
## Variación de nivel por golpe (AudioStreamRandomizer.random_volume_offset_db).
@export var step_random_volume_db: float = 1.0
## drag dura 1,2–1,3 s, más que un paso: voces para que el rabo del anterior no se corte.
@export var step_drag_voices: int = 2

## T-261 (GDD v3.2 §6.4): la derrota ya no lleva jadeo ni toses; suena el chisporroteo eléctrico de los ojos
## de Orox. PROPUESTO: el clip aún no existe (sound-designer); sin él la llamada es silenciosa, sin error.
@export var orox_eye_crackle_clip: String = "res://assets/audio/sfx/orox/orox_eye_crackle_01.ogg"
@export var orox_eye_crackle_db: float = 0.0
var _orox_eye_crackle: AudioStreamPlayer
## T-332: SFX del gesto del chip de Orox (T-309), audios de T-314 (brief audio/briefs/T-314-audio.md).
## Planos en sfx/ (no sfx/orox/). take f8, fit f12, click f13 a 30 fps. Los antiguos sfx_chip_* de T-273.3 quedan
## en disco como respaldo y el codigo ya no los usa. click aun no existe (T-331): sin fichero no suena y no da error.
@export var orox_chip_take_clip: String = "res://assets/audio/sfx/orox_chip_take.ogg"
@export var orox_chip_fit_clip: String = "res://assets/audio/sfx/orox_chip_fit.ogg"
@export var orox_chip_click_clip: String = "res://assets/audio/sfx/orox_chip_click.ogg"
@export var orox_hook_down_clip: String = "res://assets/audio/sfx/orox_hook_down.ogg"
@export var orox_hook_up_clip: String = "res://assets/audio/sfx/orox_hook_up.ogg"
## 0,5 s: un destello de zumbido, no es bucle.
@export var orox_pilot_on_clip: String = "res://assets/audio/sfx/orox_pilot_on.ogg"
@export var orox_chip_db: float = 0.0
## T-346: ajuste extra del clic (el fichero suena ~6-10 LU mas bajo que take y fit). PROVISIONAL: el CEO fija el nivel final al oido.
@export var orox_chip_click_extra_db: float = 0.0
var _orox_chip_players: Dictionary[StringName, AudioStreamPlayer] = {}
var orox_chip_plays: Dictionary[StringName, int] = {&"take": 0, &"fit": 0, &"click": 0,
		&"hook_down": 0, &"hook_up": 0, &"pilot_on": 0}
## Estado del cine: sus clips ponen sus propios sonidos, las marcas de fin de partida no suenan.
var _cine_active: bool = false
## Contadores para los tests: golpes de vara de la victoria y chisporroteos de ojos.
var victory_hit_plays: int = 0
var orox_eye_crackle_plays: int = 0
## T-045k: golpes de vara de la victoria SIN azar: marca 0 (f9) = flojo, marca 1 (f18) = fuerte. Reproductor
## propio (no hereda cane_db). El índice se reinicia al entrar en victory, no al repetir victory_loop.
const STATE_VICTORY: StringName = &"victory"
@export var victory_hit_clips: Array[String] = [
	"res://assets/audio/sfx/cane_slam_01.ogg",
	"res://assets/audio/sfx/cane_slam_02.ogg"]
@export var victory_hit_dbs: Array[float] = [-1.7, 2.3]
var _victory_hit: AudioStreamPlayer
## T-037.A14oo (brief A14jj): marca de animacion -> sonido del mastil, con los dB del brief.
const MAST_SFX_MARKERS: Dictionary[StringName, StringName] = {
	&"collar": &"mast_extend", &"banner": &"mast_banner", &"plant": &"mast_plant", &"grab": &"mast_unflag",
}
const MAST_SFX_PATH := "res://assets/audio/sfx/%s.ogg"
@export var mast_sfx_db: Dictionary[StringName, float] = {
	&"mast_extend": -3.3, &"mast_banner": -1.1, &"mast_plant": 2.4, &"mast_unflag": 0.0,
	&"mast_plant_neon": 1.8, &"mast_unflag_neon": 2.1,
}
## T-083g: board.json audio.mast_sfx_neon (true por defecto) usa <clip>_neon; si no carga, cae al original.
var mast_sfx_neon: bool = true
var _mast_clip: Dictionary[StringName, StringName] = {}
var last_mast_clip: StringName = &""
var _mast_players: Dictionary[StringName, AudioStreamPlayer] = {}
var mast_sfx_plays: int = 0
var last_mast_sfx: StringName = &""
## T-392.1: lanzamiento de bandera. Marca del lanzador (mole_marker) -> sonido. Cada sonido carga la
## base y las variantes <clip>_02.._09 que existan (round-robin sin repetir, T-396). Sin ficheros,
## flag_stick cae a mast_plant (la marca plant de antes).
const THROW_SFX_MARKERS: Dictionary[StringName, StringName] = {
	&"flag_draw": &"flag_draw", &"flag_release": &"flag_whoosh", &"flag_stick": &"flag_throw_impact",
}
const THROW_SFX_FALLBACK: Dictionary[StringName, StringName] = {&"flag_throw_impact": &"mast_plant"}
const THROW_SFX_MAX_VARIANT: int = 9
## El impacto viene ~4 LU por debajo de mast_plant (sound-designer, T-392.2): se sube aquí.
@export var throw_sfx_db: Dictionary[StringName, float] = {
	&"flag_draw": -2.0, &"flag_whoosh": -1.0, &"flag_throw_impact": 4.5,
}
## T-434 (audio/briefs/T-429-audio.md): foley de Tento al lanzar. Strap al iniciar (marca flag_strap, f0),
## effort a la suelta (marca flag_effort, = release). Randomizer sin repetir; bus SFX. Si effort tapa a
## flag_whoosh, bajar tento_effort_db aqui (no reexportar).
@export var tento_strap_clips: Array[String] = [
	"res://assets/audio/sfx/tento_flag_strap_01.ogg",
	"res://assets/audio/sfx/tento_flag_strap_02.ogg",
	"res://assets/audio/sfx/tento_flag_strap_03.ogg"]
@export var tento_effort_clips: Array[String] = [
	"res://assets/audio/sfx/tento_throw_effort_01.ogg",
	"res://assets/audio/sfx/tento_throw_effort_02.ogg",
	"res://assets/audio/sfx/tento_throw_effort_03.ogg"]
@export var tento_strap_db: float = 0.0
## Effort a -14/-15 LUFS (01, 03) queda sobre flag_draw (-16): 3 dB abajo de partida.
@export var tento_effort_db: float = -3.0
var _tento_strap: AudioStreamPlayer
var _tento_effort: AudioStreamPlayer
var tento_strap_plays: int = 0
var tento_effort_plays: int = 0
var _throw_players: Dictionary[StringName, AudioStreamPlayer] = {}
var throw_sfx_plays: int = 0
var last_throw_sfx: StringName = &""
## T-584: contador generico para QA. play_counts["probe_hit"] = veces que sono ese reproductor (nombre del
## nodo en snake_case). EVENT_ALIASES da los nombres de las checklists. Consulta: Audio.play_count(&"probe_tap").
const EVENT_ALIASES: Dictionary = {
	&"probe_tap": &"probe_hit", &"tile_reveal": &"tile_open", &"blocked_tap": &"action_blocked",
	&"cascade_reveal": &"cascade", &"flag_place": &"flag_plant", &"flag_unplant": &"flag_remove",
}
var play_counts: Dictionary = {}
var _victory_hit_streams: Array[AudioStream] = []
var _victory_hit_index: int = 0
var last_victory_hit_clip: int = -1

## T-155b (D-018): sondeo con la palma de Orox. Al destapar una losa segura suena press, N pulsos (N = cifra)
## y lift. Solo la losa pulsada por el jugador: la cascada no repite la secuencia. Un solo nivel (palm_db),
## L-191: volume_db <= 2 - pico (picos -1,6 / -1,4 / -1,8 dBFS -> tope 3,4).
@export var palm_press_clip: String = "res://assets/audio/sfx/orox/orox_palm_press_01.ogg"
@export var palm_pulse_clip: String = "res://assets/audio/sfx/orox/orox_palm_pulse_01.ogg"
@export var palm_lift_clip: String = "res://assets/audio/sfx/orox/orox_palm_lift_01.ogg"
@export var palm_db: float = 3.0
## Hueco entre el final de un clip y el siguiente (segundos).
@export var palm_gap_s: float = 0.08
var _palm_players: Dictionary[StringName, AudioStreamPlayer] = {}
var _palm_lengths: Dictionary[StringName, float] = {}
## Losa que el jugador acaba de pulsar (sin resolver) y losa cuya apertura ya es la del anillo 0.
var _palm_pending: Vector2i = Vector2i(-1, -1)
var _palm_armed: Vector2i = Vector2i(-1, -1)
var _palm_token: int = 0
## Contadores y registro para los tests.
var palm_sequences_started: int = 0
var last_palm_schedule: Array[Dictionary] = []
var palm_fired: Array[StringName] = []

## T-173: pasos de Orox (OroxPoser.footstep). Dos grupos, cada uno un AudioStreamRandomizer sin repetir el anterior.
## Niveles de T-176b (L-181: pendientes de medir en partida). Un solo sitio para clips, nivel y tono.
@export var orox_step_walk_clips: Array[String] = [
	"res://assets/audio/sfx/orox/orox_step_walk_01.ogg", "res://assets/audio/sfx/orox/orox_step_walk_02.ogg",
	"res://assets/audio/sfx/orox/orox_step_walk_03.ogg", "res://assets/audio/sfx/orox/orox_step_walk_04.ogg"]
@export var orox_step_run_clips: Array[String] = [
	"res://assets/audio/sfx/orox/orox_step_run_01.ogg", "res://assets/audio/sfx/orox/orox_step_run_02.ogg",
	"res://assets/audio/sfx/orox/orox_step_run_03.ogg", "res://assets/audio/sfx/orox/orox_step_run_04.ogg"]
@export var orox_step_walk_db: float = 1.2
@export var orox_step_run_db: float = -1.3
@export var orox_step_pitch_jitter: float = 0.04
@export var orox_step_voices: int = 2
## T-202: SFX del tic del ojo de Orox (clave orox_eye_tic).
@export var orox_eye_tic_clips: Array[String] = [
	"res://assets/audio/sfx/orox_eye_tic_01.ogg", "res://assets/audio/sfx/orox_eye_tic_02.ogg",
	"res://assets/audio/sfx/orox_eye_tic_03.ogg"]
var _orox_eye_tic_player: AudioStreamPlayer
var orox_eye_tic_plays: int = 0
var _orox_step_players: Dictionary[StringName, AudioStreamPlayer] = {}
## Contadores para los tests: pasos pedidos por grupo y último grupo.
var orox_step_plays: Dictionary[StringName, int] = {&"walk": 0, &"run": 0}
var last_orox_step_gait: StringName = &""

var _music: AudioStreamPlayer
var _footstep: AudioStreamPlayer
## T-045f: capa del paso malo; _splint_bag baraja los clips; splint_plays cuenta disparos (test).
var _splint: AudioStreamPlayer
var _splint_streams: Array[AudioStream] = []
var _splint_bag: ShuffleBag
var splint_plays: int = 0
## T-079l: parpadeo del selector; flicker_plays cuenta disparos (test).
var _flicker: AudioStreamPlayer
var _flicker_streams: Array[AudioStream] = []
var _flicker_bag: ShuffleBag
var flicker_plays: int = 0
var _tento_dig: AudioStreamPlayer
var _tento_hesitate: AudioStreamPlayer
var _tento_can_drop: AudioStreamPlayer
var tento_can_drop_plays: int = 0
## T-530: frenazo de Tento (AudioStreamRandomizer de 3 clips, T-529/T-534). Los contadores son para tests.
var _tento_brake: AudioStreamPlayer
var tento_brake_plays: int = 0
var tento_brake_last_m: float = 0.0
var _brake_db_min: float = -15.0
var _brake_db_max: float = -6.0
var _brake_pitch_light: float = 1.10
var _brake_pitch_heavy: float = 0.92
var _tento_can_rattle_hook: AudioStreamPlayer  # T-453: E1 (la lata entra en cuadro); lo corta el fade
var _tento_can_rattle_lift: AudioStreamPlayer  # T-453: E6 (tiron del gancho); su cola no se corta
var can_rattle_hook_cuts: int = 0
var can_rattle_hook_fade: Tween
var _tento_can_set_down: AudioStreamPlayer
var _tento_can_lid_creak: AudioStreamPlayer
var tento_can_rattle_plays: int = 0
var tento_can_set_down_plays: int = 0
var tento_can_lid_creak_plays: int = 0
var tento_dig_plays: int = 0
var tento_hesitate_plays: int = 0
## T-045i: un player por familia (good, bad, drag, cane).
var _step_players: Dictionary[StringName, AudioStreamPlayer] = {}
var _probe_hit: AudioStreamPlayer
var _tile_open: AudioStreamPlayer
var _cascade: AudioStreamPlayer
var _flag_plant: AudioStreamPlayer
var _flag_remove: AudioStreamPlayer
var _flag_remove_cascade: AudioStreamPlayer
var _action_blocked: AudioStreamPlayer
var _mine_explosion: AudioStreamPlayer
var _sting_win: AudioStreamPlayer
var _sting_lose: AudioStreamPlayer
var _pause_toggle: AudioStreamPlayer
var _target_change: AudioStreamPlayer
var _music_tween: Tween
## Una sola flag_remove por cascada en cada apertura (spec §13, evento 12).
var _cascade_flag_sound_played: bool = false
var _last_target_tick_ms: int = -1000000

# T-056 Presión (spec V.13, board.json > audio_pressure).
var _pressure_meter: PressureMeter
var _pressure_player: AudioStreamPlayer
var _pressure_stream: AudioStreamSynchronized
## Índice en _pressure_stream de cada capa de PRESSURE_LAYERS (-1 si falta el clip).
var _pressure_slots: Array[int] = []
var _pressure_layers: Array[Dictionary] = []
var _pressure_fx: AudioEffectLowPassFilter
var _tinnitus: AudioStreamPlayer
var _tinnitus_tween: Tween
var _tinnitus_token: int = -1  # B-3: generación de la derrota que programó el acúfeno.
## Ganancia lineal común de las capas: 0 en la derrota, sube en restart_fade_in_s al reiniciar.
var _pressure_gain: float = 1.0
var _pressure_gain_tween: Tween
## Corte forzado (pausa 400 Hz, victoria 3000 Hz) mezclado con el calculado: 0 nada, 1 del todo.
var _hz_override_mix: float = 0.0
var _hz_override: float = 400.0
var _hz_override_tween: Tween
var _pressure_enabled: bool = false
var _pressure_mute_db: float = -60.0
var _pressure_min_hz: float = 600.0
var _pressure_max_hz: float = 12000.0
var _pressure_pause_hz: float = 400.0
var _pressure_win_hz: float = 3000.0
var _defeat_cut_s: float = 0.03
var _defeat_silence_s: float = 0.1
var _tinnitus_db: float = -15.0
var _tinnitus_fade_out_s: float = 2.5
var _restart_fade_in_s: float = 1.0

# Tuning (board.json → audio).
var _cascade_trigger_ring: int = 1
var _target_tick_enabled: bool = false
var _target_tick_min_interval_ms: int = 100
var _duck_loss_db: float = -6.0
var _duck_win_db: float = -6.0
var _duck_pause_db: float = -8.0
var _duck_fade_s: float = 0.3


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var config: GameConfig = GameState.config
	_load_tuning(config)
	_check_buses()
	_build_players(config)
	_connect_events()
	if _music != null and _music.stream != null and has_audio_output():
		_music.play()
	_log_audio_diagnostics()


## T-119: una línea «Audio:» con el estado del audio del equipo (driver, dispositivo, Master, música).
## Con driver Dummy fuera de headless avisa: el juego corre, pero no hay salida de sonido.
func _log_audio_diagnostics() -> void:
	var driver: String = AudioServer.get_driver_name()
	var master: int = AudioServer.get_bus_index(&"Master")
	var master_db: float = AudioServer.get_bus_volume_db(master) if master >= 0 else 0.0
	var master_mute: bool = AudioServer.is_bus_mute(master) if master >= 0 else false
	var music_on: bool = _music != null and _music.playing
	print("Audio: driver=%s output_device=%s devices=%s master_db=%.1f master_mute=%s music_playing=%s" % [
		driver, AudioServer.output_device, AudioServer.get_output_device_list(), master_db, master_mute, music_on])
	if driver == "Dummy" and DisplayServer.get_name() != "headless":
		push_warning("Audio: driver Dummy sin headless; el equipo no tiene salida de audio utilizable.")


## false con el driver Dummy (--headless, servidores, CI). Con él, una reproducción que sigue viva al
## salir no se libera nunca: el AudioServer solo borra las reproducciones paradas en un frame del bucle
## principal, y Dummy no lo da al cerrar. Eso dejaba 4 objetos de la música sin liberar en cada
## arranque sin editor (T-014b). Sin salida de audio no hay nada que oír: la música no arranca.
static func has_audio_output() -> bool:
	return AudioServer.get_driver_name() != "Dummy"


# --- Construcción -------------------------------------------------------------------

func _load_tuning(config: GameConfig) -> void:
	mast_sfx_neon = config.get_bool("audio", "mast_sfx_neon", mast_sfx_neon)
	_cascade_trigger_ring = config.get_int("audio", "cascade_trigger_ring", _cascade_trigger_ring)
	_target_tick_enabled = config.get_bool("audio", "target_tick_enabled", _target_tick_enabled)
	_target_tick_min_interval_ms = roundi(1000.0 * config.get_float("audio", "target_tick_min_interval_s", 0.1))
	_duck_loss_db = config.get_float("audio", "music_duck_on_loss_db", _duck_loss_db)
	_duck_win_db = config.get_float("audio", "music_duck_on_win_db", _duck_win_db)
	_duck_pause_db = config.get_float("audio", "music_duck_on_pause_db", _duck_pause_db)
	_duck_fade_s = config.get_float("audio", "music_duck_fade_s", _duck_fade_s)


func _check_buses() -> void:
	for bus: StringName in [BUS_MUSIC, BUS_SFX, BUS_UI, BUS_PRESSURE]:
		if AudioServer.get_bus_index(bus) < 0:
			push_error("Audio: falta el bus «%s» en default_bus_layout.tres; el sonido irá a Master." % bus)


func _build_players(config: GameConfig) -> void:
	var clips: Dictionary = config.get_section("audio").get("clips", {})
	var music_stream: AudioStream = _load_clip(clips, "music")
	_music = _make_player("Music", music_stream, BUS_MUSIC, true)
	_footstep = _make_player("Footstep", _make_footstep_stream(clips, config), BUS_SFX)
	_footstep.max_polyphony = config.get_int("audio", "step_max_voices", 2)
	_footstep.volume_db = -2.0  # T-134b: media de footstep_dirt 01-03
	_build_step_families(config)
	_build_orox_steps(config)
	_build_orox_eye_tic(config)
	_build_splint()
	_build_flicker()
	_tento_dig = _build_randomizer("TentoDig", tento_dig_clips, tento_dig_db)
	_tento_hesitate = _build_randomizer("TentoHesitate", tento_hesitate_clips, tento_hesitate_db)
	_tento_can_drop = _build_randomizer("TentoCanDrop", tento_can_drop_clips, tento_can_drop_db)
	_build_tento_brake(config)
	_tento_can_rattle_hook = _build_can_randomizer("TentoCanRattleHook", _existing(can_rattle_clips), tento_can_drop_db)
	_tento_can_rattle_lift = _build_can_randomizer("TentoCanRattleLift", _existing(can_rattle_clips), tento_can_drop_db)
	_tento_can_set_down = _build_can_randomizer("TentoCanSetDown", _existing(can_set_down_clips), tento_can_drop_db + can_set_down_rel_db)
	_tento_can_lid_creak = _build_can_randomizer("TentoCanLidCreak", _existing(can_lid_creak_clips), tento_can_drop_db + can_lid_creak_rel_db)
	_tento_strap = _build_randomizer("TentoFlagStrap", tento_strap_clips, tento_strap_db)
	_tento_effort = _build_randomizer("TentoThrowEffort", tento_effort_clips, tento_effort_db)
	_build_palm()
	_probe_hit = _make_player("ProbeHit", _load_clip(clips, "probe_hit"), BUS_SFX)
	_probe_hit.volume_db = probe_hit_db
	_tile_open = _make_player("TileOpen", _load_clip(clips, "tile_open"), BUS_SFX)
	_tile_open.volume_db = tile_open_db
	_cascade = _make_player("Cascade", _load_clip(clips, "cascade"), BUS_SFX)
	_cascade.max_polyphony = config.get_int("audio", "cascade_max_voices", 2)
	_cascade.volume_db = -2.2  # T-134b
	_flag_plant = _make_player("FlagPlant", _load_clip(clips, "flag_plant"), BUS_SFX)
	_flag_plant.volume_db = 1.3  # T-134b
	_flag_remove = _make_player("FlagRemove", _load_clip(clips, "flag_remove"), BUS_SFX)
	_flag_remove.volume_db = 3.3  # T-134b: tabla 2 daba 5,8; recortado por limitador
	_flag_remove_cascade = _make_player("FlagRemoveCascade", _flag_remove.stream, BUS_SFX)
	_flag_remove_cascade.volume_db = config.get_float("audio", "cascade_flag_remove_db", -2.7)
	_action_blocked = _make_player("ActionBlocked", _load_clip(clips, "action_blocked"), BUS_SFX)
	_action_blocked.volume_db = 4.8  # T-134b: tabla 2 daba 10; recortado para que el limitador de Master quite <=3 dB (pico de fichero -2,8 dBTP)
	_mine_explosion = _make_player("MineExplosion", _load_clip(clips, "mine_explosion"), BUS_SFX)
	_mine_explosion.volume_db = 4.5  # T-134b: tabla 2 de T-134-nivelado (sin +9 de bus)
	_sting_win = _make_player("StingWin", _load_clip(clips, "sting_win"), BUS_SFX)
	_sting_win.volume_db = sting_win_db
	_sting_lose = _make_player("StingLose", _load_clip(clips, "sting_lose"), BUS_SFX)
	_sting_lose.volume_db = sting_lose_db
	_pause_toggle = _make_player("PauseToggle", _load_clip(clips, "pause_toggle"), BUS_UI, true)
	_pause_toggle.volume_db = 3.4  # T-134b: tabla 2 daba 4,9; recortado por limitador
	_target_change = _make_player("TargetChange", _load_clip(clips, "target_change"), BUS_SFX)
	_target_change.volume_db = config.get_float("audio", "target_tick_db", -1.2)
	_build_pressure(config)
	_build_end_voices()


## Pasos: tres variantes al azar sin repetir la anterior y tono ±step_pitch_random (spec §13 n.º 3).
func _make_footstep_stream(clips: Dictionary, config: GameConfig) -> AudioStream:
	var randomizer := AudioStreamRandomizer.new()
	var paths: Variant = clips.get("footstep", [])
	for path: Variant in (paths as Array if paths is Array else []):
		var stream: AudioStream = _load_path(String(path))
		if stream != null:
			randomizer.add_stream(-1, stream)
	var no_repeat: bool = config.get_bool("audio", "step_no_repeat", true)
	randomizer.playback_mode = AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS if no_repeat else AudioStreamRandomizer.PLAYBACK_RANDOM
	randomizer.random_pitch = 1.0 + config.get_float("audio", "step_pitch_random", 0.05)
	return randomizer


## T-045i: AudioStreamRandomizer por familia (sin repetir, tono ±step_pitch_random, nivel ±step_random_volume_db).
func _build_step_families(config: GameConfig) -> void:
	var voices: int = config.get_int("audio", "step_max_voices", 2)
	var families: Dictionary = {
		&"good": [step_good_clips, step_good_db, voices],
		&"bad": [step_bad_clips, step_bad_db, voices],
		&"drag": [step_drag_clips, step_drag_db, maxi(step_drag_voices, 1)],
		&"cane": [cane_clips, cane_db, voices],
	}
	for family: StringName in families:
		var spec: Array = families[family]
		var randomizer := _make_randomizer(spec[0] as Array[String], config)
		if randomizer == null:
			continue
		var player := _make_player("Step_%s" % family, randomizer, BUS_SFX)
		player.volume_db = float(spec[1])
		player.max_polyphony = int(spec[2])
		_step_players[family] = player


## T-173: reproductor por grupo (walk/run) con su nivel; tono ±orox_step_pitch_jitter, sin repetir el anterior.
func _build_orox_steps(config: GameConfig) -> void:
	var groups: Dictionary = {
		&"walk": [orox_step_walk_clips, orox_step_walk_db],
		&"run": [orox_step_run_clips, orox_step_run_db],
	}
	for gait: StringName in groups:
		var spec: Array = groups[gait]
		var randomizer := _make_randomizer(spec[0] as Array[String], config)
		if randomizer == null:
			continue
		randomizer.random_pitch = 1.0 + orox_step_pitch_jitter
		randomizer.random_volume_offset_db = 0.0
		var player := _make_player("OroxStep_%s" % gait, randomizer, BUS_SFX)
		player.volume_db = float(spec[1])
		player.max_polyphony = maxi(orox_step_voices, 1)
		_orox_step_players[gait] = player


## Paso de Orox del grupo `gait` (&"walk" o &"run"). Cualquier otro valor cae en walk.
func play_orox_step(gait: StringName) -> void:
	var key: StringName = &"run" if gait == &"run" else &"walk"
	orox_step_plays[key] += 1
	last_orox_step_gait = key
	_play(_orox_step_players.get(key))


## T-202: tic del ojo de Orox (OroxEyeTic.trigger). Randomizer sin repetir el anterior, 0 dB, bus SFX, una sola
## voz (max_polyphony 1): un tic nuevo corta el anterior, nunca se solapan. Clave de datos: orox_eye_tic.
func _build_orox_eye_tic(config: GameConfig) -> void:
	var randomizer := _make_randomizer(orox_eye_tic_clips, config)
	if randomizer == null:
		return
	randomizer.random_pitch = 1.0
	randomizer.random_volume_offset_db = 0.0
	_orox_eye_tic_player = _make_player("OroxEyeTic", randomizer, BUS_SFX)
	_orox_eye_tic_player.volume_db = 0.0
	_orox_eye_tic_player.max_polyphony = 1


func play_orox_eye_tic() -> void:
	orox_eye_tic_plays += 1
	_play(_orox_eye_tic_player)


## T-261 (GDD v3.2 §6.4): chisporroteo eléctrico al encenderse los ojos de Orox en la derrota
## (OroxEyeController, inicio de la secuencia). Sin clip en disco no suena y no da error.
func play_orox_eye_crackle() -> void:
	orox_eye_crackle_plays += 1
	_play(_orox_eye_crackle)


## T-332: evento del gesto del chip: &"take" (f8), &"fit" (f12) o &"click" (f13). Otro valor se ignora.
func play_orox_chip(event: StringName) -> void:
	if not orox_chip_plays.has(event):
		return
	orox_chip_plays[event] += 1
	_play(_orox_chip_players.get(event))


func _build_flicker() -> void:
	for path: String in flicker_clips:
		var stream: AudioStream = _load_path(path)
		if stream != null:
			_flicker_streams.append(stream)
	_flicker_bag = ShuffleBag.new(_flicker_streams.size())
	_flicker = _make_player("SelectorFlicker", null, BUS_SFX)
	_flicker.volume_db = flicker_db


func _build_palm() -> void:
	var clips: Dictionary[StringName, String] = {
		&"press": palm_press_clip, &"pulse": palm_pulse_clip, &"lift": palm_lift_clip}
	for key: StringName in clips:
		var stream: AudioStream = _load_path(clips[key])
		var player := _make_player("Palm_%s" % key, stream, BUS_SFX)
		player.volume_db = palm_db
		_palm_players[key] = player
		_palm_lengths[key] = stream.get_length() if stream != null else 0.0


## Horario de la secuencia: [{t, clip}] con t en segundos desde el inicio. 0 = sin pulsos.
func palm_schedule(number: int) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var t: float = 0.0
	out.append({"t": t, "clip": &"press"})
	t += float(_palm_lengths.get(&"press", 0.0)) + palm_gap_s
	for i: int in maxi(number, 0):
		out.append({"t": t, "clip": &"pulse"})
		t += float(_palm_lengths.get(&"pulse", 0.0)) + palm_gap_s
	out.append({"t": t, "clip": &"lift"})
	return out


## Lanza la secuencia sin bloquear: el primer clip suena ya y el resto lo disparan temporizadores.
## Una secuencia nueva (o reiniciar/perder) invalida la anterior.
func start_palm_sequence(number: int) -> void:
	_palm_token += 1
	palm_sequences_started += 1
	last_palm_schedule = palm_schedule(number)
	palm_fired.clear()
	for player: AudioStreamPlayer in _palm_players.values():
		player.stop()
	for i: int in last_palm_schedule.size():
		var at: float = float(last_palm_schedule[i]["t"])
		if i == 0 or not is_inside_tree():
			_palm_fire(_palm_token, i)
		else:
			get_tree().create_timer(at, false).timeout.connect(_palm_fire.bind(_palm_token, i))


func _palm_fire(token: int, index: int) -> void:
	if token != _palm_token or index >= last_palm_schedule.size():
		return
	var clip: StringName = last_palm_schedule[index]["clip"]
	palm_fired.append(clip)
	_play(_palm_players.get(clip))


func _cancel_palm() -> void:
	_palm_token += 1
	_palm_pending = Vector2i(-1, -1)
	_palm_armed = Vector2i(-1, -1)
	for player: AudioStreamPlayer in _palm_players.values():
		player.stop()


func _on_tile_opened_palm(cell: Vector2i, number: int) -> void:
	if cell != _palm_armed:
		return
	_palm_armed = Vector2i(-1, -1)
	start_palm_sequence(number)


func _play_flicker() -> void:
	if _flicker == null or _flicker_streams.is_empty():
		return
	_flicker.stream = _flicker_streams[_flicker_bag.next()]
	flicker_plays += 1
	_play(_flicker)


func _build_splint() -> void:
	for path: String in step_splint_clips:
		var stream: AudioStream = _load_path(path)
		if stream != null:
			_splint_streams.append(stream)
	_splint_bag = ShuffleBag.new(_splint_streams.size())
	_splint = _make_player("StepSplint", null, BUS_SFX)
	_splint.volume_db = step_splint_db


## Golpes de vara de la victoria, marcas del mástil y chisporroteo de los ojos de Orox (T-261).
## El chisporroteo carga con _load_optional: sin fichero, el reproductor queda sin stream y no suena (sin error).
func _build_end_voices() -> void:
	_orox_eye_crackle = _make_player("OroxEyeCrackle", _load_optional(orox_eye_crackle_clip), BUS_SFX)
	_orox_eye_crackle.volume_db = orox_eye_crackle_db
	var chip_clips: Dictionary[StringName, String] = {
		&"take": orox_chip_take_clip, &"fit": orox_chip_fit_clip, &"click": orox_chip_click_clip,
		&"hook_down": orox_hook_down_clip, &"hook_up": orox_hook_up_clip, &"pilot_on": orox_pilot_on_clip}
	for chip_key: StringName in chip_clips:
		var chip_player := _make_player("OroxChip_%s" % chip_key, _load_optional(chip_clips[chip_key]), BUS_SFX)
		chip_player.volume_db = orox_chip_db + (orox_chip_click_extra_db if chip_key == &"click" else 0.0)
		_orox_chip_players[chip_key] = chip_player
	for path: String in victory_hit_clips:
		_victory_hit_streams.append(_load_optional(path))
	_victory_hit = _make_player("VictoryHit", null, BUS_SFX)
	for sfx: StringName in MAST_SFX_MARKERS.values():
		var mast_player := _make_player("Mast_%s" % sfx, null, BUS_SFX)
		_mast_players[sfx] = mast_player
		_apply_mast_variant(sfx)
	_build_throw_players()


## T-392.1: un AudioStreamRandomizer por sonido con la base y las variantes _02.._09 que existan
## (T-396/T-409: N variantes por nombre base; añadir ficheros no requiere tocar código).
func _build_throw_players() -> void:
	for sfx: StringName in THROW_SFX_MARKERS.values():
		var paths: Array[String] = [MAST_SFX_PATH % sfx]
		for i: int in range(2, THROW_SFX_MAX_VARIANT + 1):
			paths.append(MAST_SFX_PATH % ("%s_%02d" % [sfx, i]))
		var rnd := AudioStreamRandomizer.new()
		rnd.playback_mode = AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS
		var count: int = 0
		for path: String in paths:
			var stream: AudioStream = _load_optional(path)
			if stream != null:
				rnd.add_stream(count, stream)
				count += 1
		var db: float = float(throw_sfx_db.get(sfx, 0.0))
		var player: AudioStreamPlayer
		if count > 0:
			player = _make_player("Throw_%s" % sfx, rnd, BUS_SFX)
		else:
			var fallback: StringName = THROW_SFX_FALLBACK.get(sfx, &"")
			var fb_stream: AudioStream = _load_optional(MAST_SFX_PATH % fallback) if fallback != &"" else null
			player = _make_player("Throw_%s" % sfx, fb_stream, BUS_SFX)
			db = float(mast_sfx_db.get(fallback, 0.0))
		player.volume_db = db
		_throw_players[sfx] = player


func _play_throw_sfx(sfx: StringName) -> void:
	throw_sfx_plays += 1
	last_throw_sfx = sfx
	var player: AudioStreamPlayer = _throw_players.get(sfx)
	if player != null and player.stream != null and player.is_inside_tree():
		player.play()


## Entrar en victory reinicia el índice de golpes de vara. T-261: sin jadeo ni toses (GDD v3.2 §6.4).
func _on_mole_anim_state(state: StringName) -> void:
	if state == STATE_VICTORY:
		_victory_hit_index = 0


## T-037.A14r: marcas del animador fuera del cine. victory_hit = golpe de vara (la misma familia que
## footstep(&"cane")).
func _on_mole_marker(marker: StringName) -> void:
	if _cine_active:
		return
	if marker == &"victory_hit":
		victory_hit_plays += 1
		_play_victory_hit()
	elif marker == &"flag_strap":
		tento_strap_plays += 1
		_play(_tento_strap)
	elif marker == &"flag_effort":
		tento_effort_plays += 1
		_play(_tento_effort)
	elif MAST_SFX_MARKERS.has(marker):
		_play_mast_sfx(MAST_SFX_MARKERS[marker])
	elif THROW_SFX_MARKERS.has(marker):
		_play_throw_sfx(THROW_SFX_MARKERS[marker])


## Elige clip neón u original según mast_sfx_neon; sin neón cargable (sin import), cae al original.
func _apply_mast_variant(sfx: StringName) -> void:
	var player: AudioStreamPlayer = _mast_players.get(sfx)
	if player == null:
		return
	var clip: StringName = sfx
	var stream: AudioStream = null
	if mast_sfx_neon and sfx in [&"mast_plant", &"mast_unflag"]:
		clip = StringName("%s_neon" % sfx)
		stream = _load_optional(MAST_SFX_PATH % clip)
	if stream == null:
		clip = sfx
		stream = _load_optional(MAST_SFX_PATH % clip)
	player.stream = stream
	player.volume_db = float(mast_sfx_db.get(clip, 0.0))
	_mast_clip[sfx] = clip


## Cambia el interruptor en caliente (tests) y reaplica la variante.
func set_mast_sfx_neon(on: bool) -> void:
	mast_sfx_neon = on
	for sfx: StringName in _mast_players.keys():
		_apply_mast_variant(sfx)


func _play_mast_sfx(sfx: StringName) -> void:
	mast_sfx_plays += 1
	last_mast_sfx = sfx
	last_mast_clip = _mast_clip.get(sfx, sfx)
	var player: AudioStreamPlayer = _mast_players.get(sfx)
	if player != null and player.stream != null and player.is_inside_tree():
		player.volume_db = float(mast_sfx_db.get(last_mast_clip, 0.0))
		player.play()


## T-045k: el clip sale del índice de la marca, sin azar; pasado el último se queda en el último.
func _play_victory_hit() -> void:
	if _victory_hit == null or _victory_hit_streams.is_empty():
		return
	var i: int = mini(_victory_hit_index, _victory_hit_streams.size() - 1)
	_victory_hit_index += 1
	last_victory_hit_clip = i
	var stream: AudioStream = _victory_hit_streams[i]
	if stream == null:
		return
	_victory_hit.stream = stream
	_victory_hit.volume_db = victory_hit_dbs[i] if i < victory_hit_dbs.size() else 0.0
	if _victory_hit.is_inside_tree():
		_victory_hit.play()


## El cine pone sus propios sonidos: las marcas de fin de partida no suenan mientras dura.
func _on_cine_state_changed(active: bool) -> void:
	_cine_active = active


## True si la marca del paso lleva la capa de la férula (solo el paso malo).
static func has_splint_layer(kind: StringName) -> bool:
	return STEP_KIND_FAMILY.get(kind, &"") == &"bad"


## Ajuste de oído: el transitorio no cae en el frame 0 del fichero; si hace falta, pasar from_position a play().
func _play_splint() -> void:
	if _splint == null or _splint_streams.is_empty():
		return
	_splint.stream = _splint_streams[_splint_bag.next()]
	splint_plays += 1
	_play(_splint)


## T-530: reproductor TentoBrake. Randomizer sin repeticion inmediata; el pitch aleatorio MULTIPLICA el
## pitch_scale del reproductor (T-535) y el volumen aleatorio se anula (lo fija la magnitud).
func _build_tento_brake(config: GameConfig) -> void:
	var mole_cfg: Dictionary = config.get_section("mole")
	_brake_db_min = float(mole_cfg.get("sfx_brake_db_min", _brake_db_min))
	_brake_db_max = float(mole_cfg.get("sfx_brake_db_max", _brake_db_max))
	_brake_pitch_light = float(mole_cfg.get("sfx_brake_pitch_light", _brake_pitch_light))
	_brake_pitch_heavy = float(mole_cfg.get("sfx_brake_pitch_heavy", _brake_pitch_heavy))
	var clips: Dictionary = config.get_section("audio").get("clips", {})
	var paths: Array[String] = []
	for path: Variant in clips.get("tento_brake", []):
		paths.append(String(path))
	var rnd: AudioStreamRandomizer = _make_randomizer(paths, config)
	if rnd != null:
		rnd.random_pitch = 1.0 + float(mole_cfg.get("sfx_brake_pitch_jitter", 0.03))
		rnd.random_volume_offset_db = 0.0
	_tento_brake = _make_player("TentoBrake", rnd, BUS_SFX)
	_tento_brake.max_polyphony = 1


## T-530: m en 0..1 (velocidad perdida / velocidad maxima). Mas rapido = mas fuerte y mas grave.
func play_tento_brake(m: float) -> void:
	var k: float = clampf(m, 0.0, 1.0)
	if _tento_brake == null or _tento_brake.stream == null:
		push_warning("Audio: TentoBrake sin reproductor o sin stream; el frenazo no suena")
		return
	tento_brake_plays += 1
	tento_brake_last_m = k
	_tento_brake.volume_db = lerpf(minf(_brake_db_min, _brake_db_max), maxf(_brake_db_min, _brake_db_max), k)
	_tento_brake.pitch_scale = lerpf(_brake_pitch_light, _brake_pitch_heavy, k)
	_play(_tento_brake)


func _make_randomizer(paths: Array[String], config: GameConfig) -> AudioStreamRandomizer:
	var randomizer := AudioStreamRandomizer.new()
	for path: String in paths:
		var stream: AudioStream = _load_path(path)
		if stream != null:
			randomizer.add_stream(-1, stream)
	if randomizer.streams_count == 0:
		return null
	var no_repeat: bool = config.get_bool("audio", "step_no_repeat", true)
	randomizer.playback_mode = AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS if no_repeat else AudioStreamRandomizer.PLAYBACK_RANDOM
	randomizer.random_pitch = 1.0 + config.get_float("audio", "step_pitch_random", 0.05)
	randomizer.random_volume_offset_db = step_random_volume_db
	return randomizer


func _make_player(player_name: String, stream: AudioStream, bus: StringName, always: bool = false) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.name = player_name
	player.stream = stream
	player.bus = bus
	player.process_mode = Node.PROCESS_MODE_ALWAYS if always else Node.PROCESS_MODE_PAUSABLE
	add_child(player)
	return player


func _load_clip(clips: Dictionary, key: String) -> AudioStream:
	if not clips.has(key):
		push_error("Audio: falta audio.clips.%s en board.json" % key)
		return null
	return _load_path(String(clips[key]))


func _load_path(path: String) -> AudioStream:
	if not ResourceLoader.exists(path):
		push_error("Audio: no existe el clip %s (board.json → audio.clips)" % path)
		return null
	return load(path) as AudioStream


func _connect_events() -> void:
	Events.board_reset.connect(_on_board_reset)
	Events.target_changed.connect(_on_target_changed)
	Events.footstep.connect(_on_footstep)
	Events.mole_anim_state.connect(_on_mole_anim_state)
	Events.mole_marker.connect(_on_mole_marker)
	Events.cine_state_changed.connect(_on_cine_state_changed)
	Events.tile_probed.connect(_on_tile_probed)
	Events.probe_started.connect(_on_tento_probe_started)
	Events.hesitated.connect(_on_tento_hesitated)
	Events.ring_opened.connect(_on_ring_opened)
	Events.tile_opened.connect(_on_tile_opened_palm)
	Events.flag_placed.connect(_on_flag_placed)
	Events.flag_removed.connect(_on_flag_removed)
	Events.action_blocked.connect(_on_action_blocked)
	Events.mine_exploded.connect(_on_mine_exploded)
	Events.game_lost.connect(_on_game_lost)
	Events.loss_revealed.connect(_on_loss_revealed)
	Events.game_won.connect(_on_game_won)
	Events.game_paused.connect(_on_game_paused)
	Events.game_resumed.connect(_on_game_resumed)


# --- Presión (T-056, spec V.13) -------------------------------------------------------

## Cuatro capas en un AudioStreamSynchronized (suenan siempre, solo cambia su volumen) en el bus
## AmbientPressure. Con audio_pressure.enabled = false: solo L0 a su nivel y sin PressureMeter.
## Un clip ausente avisa y deja su capa muda; nada se rompe. «Mirar» lo lleva el meter (objetivo y corte).
func _build_pressure(config: GameConfig) -> void:
	var section: Dictionary = config.get_section("audio_pressure")
	if section.is_empty():
		push_warning("Audio: falta audio_pressure en board.json; sin capas de presión.")
		return
	_pressure_enabled = bool(section.get("enabled", true))
	var layers: Dictionary = section.get("layers", {}) as Dictionary
	_pressure_mute_db = PressureMeter._num(layers, "mute_db", _pressure_mute_db)
	var lowpass: Dictionary = section.get("lowpass", {}) as Dictionary
	_pressure_min_hz = PressureMeter._num(lowpass, "min_hz", _pressure_min_hz)
	_pressure_max_hz = PressureMeter._num(lowpass, "max_hz", _pressure_max_hz)
	_pressure_pause_hz = PressureMeter._num(section.get("pause", {}) as Dictionary, "lowpass_hz", _pressure_pause_hz)
	_pressure_win_hz = PressureMeter._num(section.get("win", {}) as Dictionary, "lowpass_hz", _pressure_win_hz)
	var defeat: Dictionary = section.get("defeat", {}) as Dictionary
	_defeat_cut_s = PressureMeter._num(defeat, "cut_s", _defeat_cut_s)
	_defeat_silence_s = PressureMeter._num(defeat, "silence_s", _defeat_silence_s)
	_tinnitus_db = PressureMeter._num(defeat, "tinnitus_db", _tinnitus_db)
	_tinnitus_fade_out_s = PressureMeter._num(defeat, "tinnitus_fade_out_s", _tinnitus_fade_out_s)
	_restart_fade_in_s = PressureMeter._num(defeat, "restart_fade_in_s", _restart_fade_in_s)
	var files: Dictionary = section.get("files", {}) as Dictionary
	_pressure_stream = AudioStreamSynchronized.new()
	var streams: Array[AudioStream] = []
	for key: String in PRESSURE_LAYERS:
		_pressure_layers.append(layers.get(key, {}) as Dictionary)
		var stream: AudioStream = _load_optional(String(files.get(key, "")))
		if stream == null:
			push_warning("Audio: falta la capa de presión %s (%s); queda muda." % [key, files.get(key, "")])
			_pressure_slots.append(-1)
		else:
			_pressure_slots.append(streams.size())
			streams.append(stream)
	_pressure_stream.stream_count = streams.size()
	for i: int in streams.size():
		_pressure_stream.set_sync_stream(i, streams[i])
		_pressure_stream.set_sync_stream_volume(i, SILENT_DB)
	_pressure_player = _make_player("AmbientPressure", _pressure_stream, BUS_PRESSURE, true)
	var bus: int = AudioServer.get_bus_index(BUS_PRESSURE)
	if bus >= 0 and AudioServer.get_bus_effect_count(bus) > 0:
		_pressure_fx = AudioServer.get_bus_effect(bus, 0) as AudioEffectLowPassFilter
	if _pressure_fx != null:
		_pressure_fx.resonance = PressureMeter._num(lowpass, "q", _pressure_fx.resonance)
	var tinnitus_path: String = String(defeat.get("tinnitus_clip", ""))
	var tinnitus_stream: AudioStream = _load_optional(tinnitus_path)
	if tinnitus_stream == null:
		push_warning("Audio: falta el acúfeno de derrota (%s)." % tinnitus_path)
	_tinnitus = _make_player("TinnitusLoss", tinnitus_stream, BUS_SFX)
	if _pressure_enabled:
		_pressure_meter = PressureMeter.new()
		_pressure_meter.name = "PressureMeter"
		_pressure_meter.setup(config)
		add_child(_pressure_meter)
	_apply_pressure_mix()
	if streams.size() > 0 and has_audio_output():
		_pressure_player.play()


func _load_optional(path: String) -> AudioStream:
	if path == "" or not ResourceLoader.exists(path):
		return null
	return load(path) as AudioStream


## Volúmenes de capa y corte del filtro desde la presión mostrada. Audio es ALWAYS: corre en pausa
## (el meter no, así que la presión queda congelada) y el corte de pausa entra igual.
func _process(_delta: float) -> void:
	if _pressure_stream != null:
		_apply_pressure_mix()


func _apply_pressure_mix() -> void:
	var p: float = _pressure_meter.display_pressure() if _pressure_meter != null else 0.0
	var gain_db: float = linear_to_db(_pressure_gain) if _pressure_gain > 0.0 else SILENT_DB
	for i: int in PRESSURE_LAYERS.size():
		var slot: int = _pressure_slots[i]
		if slot < 0:
			continue
		var layer: Dictionary = _pressure_layers[i]
		var db: float = PressureCalc.layer_db(p, PressureMeter._num(layer, "fade_in_from", 0.0),
			PressureMeter._num(layer, "fade_in_to", 0.0), PressureMeter._num(layer, "level_db", 0.0), _pressure_mute_db)
		if not _pressure_enabled and i > 0:
			db = SILENT_DB
		db = maxf(db + gain_db, SILENT_DB)
		if db <= _pressure_mute_db + 0.5:
			db = SILENT_DB
		_pressure_stream.set_sync_stream_volume(slot, db)
	if _pressure_fx != null:
		var hz: float = PressureCalc.lowpass_hz(p, _pressure_min_hz, _pressure_max_hz)
		if _pressure_meter != null:
			hz *= _pressure_meter.lowpass_look_mult()
		# Mezcla geométrica entre el corte calculado y el forzado (pausa o victoria): sin saltos.
		hz = hz * pow(_hz_override / hz, _hz_override_mix)
		_pressure_fx.cutoff_hz = clampf(hz, 20.0, 20000.0)


## Corte forzado según el estado: pausa 400 Hz, victoria 3000 Hz; si no, ninguno (fundido de _duck_fade_s).
func _refresh_hz_override() -> void:
	if not _pressure_enabled:
		return
	var goal_mix: float = 1.0
	if GameState.is_paused:
		_hz_override = _pressure_pause_hz
	elif GameState.phase == GameState.Phase.WON:
		_hz_override = _pressure_win_hz
	else:
		goal_mix = 0.0
	StudioTween.kill(_hz_override_tween)
	_hz_override_tween = create_tween()
	_hz_override_tween.tween_property(self, "_hz_override_mix", goal_mix, _duck_fade_s)


func _set_pressure_gain(value: float) -> void:
	_pressure_gain = value


## Derrota (fogonazo): corte en seco de las capas, silencio y acúfeno a los silence_s.
func _pressure_on_defeat() -> void:
	if not _pressure_enabled or _pressure_player == null:
		return
	StudioTween.kill(_pressure_gain_tween)
	_pressure_gain_tween = create_tween()
	_pressure_gain_tween.tween_method(_set_pressure_gain, _pressure_gain, 0.0, _defeat_cut_s)
	_pressure_gain_tween.tween_callback(_pressure_player.stop)
	_tinnitus_token = GameState.generation  # B-3: R antes del acúfeno lo anula.
	GameState.call_later(_defeat_silence_s, _play_tinnitus)


## T-049i.5: RoundEndCard no dobla el acúfeno de la derrota si ya suena aquí.
func plays_defeat_tinnitus() -> bool:
	return _tinnitus != null and _tinnitus.stream != null


func _play_tinnitus() -> void:
	if _tinnitus_token != GameState.generation or GameState.phase != GameState.Phase.LOST:
		return  # B-3: hubo board_reset entre la derrota y el acúfeno.
	if _tinnitus == null or _tinnitus.stream == null or not has_audio_output():
		return
	StudioTween.kill(_tinnitus_tween)
	_tinnitus.volume_db = _tinnitus_db
	_tinnitus.play()
	_tinnitus_tween = _tinnitus.create_tween()
	_tinnitus_tween.tween_property(_tinnitus, "volume_db", SILENT_DB, _tinnitus_fade_out_s)
	_tinnitus_tween.tween_callback(_tinnitus.stop)


## Reinicio: el acúfeno se corta en 0,1 s; las capas vuelven desde silencio en restart_fade_in_s.
func _pressure_on_reset() -> void:
	if _pressure_player == null or not _pressure_enabled:
		return
	if _tinnitus != null and _tinnitus.playing:
		StudioTween.kill(_tinnitus_tween)
		_tinnitus_tween = _tinnitus.create_tween()
		_tinnitus_tween.tween_property(_tinnitus, "volume_db", SILENT_DB, 0.1)
		_tinnitus_tween.tween_callback(_tinnitus.stop)
	StudioTween.kill(_hz_override_tween)
	_hz_override_mix = 0.0
	StudioTween.kill(_pressure_gain_tween)
	_pressure_gain = 0.0
	_pressure_gain_tween = create_tween()
	_pressure_gain_tween.tween_method(_set_pressure_gain, 0.0, 1.0, _restart_fade_in_s)
	if not _pressure_player.playing and _pressure_stream.stream_count > 0 and has_audio_output():
		_pressure_player.play()


# --- Música -------------------------------------------------------------------------

## Nivel de la música según el estado: pausa −8 dB; victoria o derrota −6 dB; si no, 0 dB.
func _music_target_db() -> float:
	if GameState.is_paused:
		return _duck_pause_db
	if GameState.phase == GameState.Phase.LOST:
		return _duck_loss_db
	if GameState.phase == GameState.Phase.WON:
		return _duck_win_db
	return 0.0


func _fade_music() -> void:
	if _music == null:
		return
	StudioTween.kill(_music_tween)
	_music_tween = create_tween()
	_music_tween.tween_property(_music, "volume_db", _music_target_db(), _duck_fade_s)


func _play(player: AudioStreamPlayer) -> void:
	if player != null and player.stream != null and player.is_inside_tree():
		var key: StringName = StringName(String(player.name).to_snake_case())
		play_counts[key] = int(play_counts.get(key, 0)) + 1
		player.play()


## T-584: veces que ha sonado un evento (nombre de reproductor o alias de checklist). 0 si nunca.
func play_count(event: StringName) -> int:
	return int(play_counts.get(EVENT_ALIASES.get(event, event), 0))


## T-584: pone a cero los contadores (QA, entre pruebas).
func reset_play_counts() -> void:
	play_counts.clear()


# --- Manejadores ----------------------------------------------------------------------

func _on_board_reset() -> void:
	_cancel_palm()
	_victory_hit_index = 0  # T-611: R reinicia el índice de golpes de vara.
	_cine_active = GameState.is_cine  # T-611: new_round puede haber soltado el cine sin cine_state_changed previo.
	for p: AudioStreamPlayer in _throw_players.values():
		p.stop()  # T-611: R corta los disparos de lanzamiento y el golpe de vara en vuelo.
	if _victory_hit != null:
		_victory_hit.stop()
	# T-546.8: R corta la cola de los stings de fin de ronda. No toca la regla D-039 (chisporroteo en t=0).
	for sting: AudioStreamPlayer in [_sting_win, _sting_lose]:
		if sting != null:
			sting.stop()
	if _orox_eye_crackle != null:
		_orox_eye_crackle.stop()
	# T-616 #19: R corta también explosión, impacto de sonda, fichas de Orox y mástiles en vuelo.
	for p: AudioStreamPlayer in [_mine_explosion, _probe_hit]:
		if p != null:
			p.stop()
	for p: AudioStreamPlayer in _orox_chip_players.values():
		p.stop()
	for p: AudioStreamPlayer in _mast_players.values():
		p.stop()
	_cascade_flag_sound_played = false
	_fade_music()
	_pressure_on_reset()


func _on_target_changed(_cell: Vector2i, has_target: bool) -> void:
	if not _target_tick_enabled or not has_target:
		return
	var now: int = Time.get_ticks_msec()
	if now - _last_target_tick_ms < _target_tick_min_interval_ms:
		return
	_last_target_tick_ms = now
	_play(_target_change)


## Spec 2.0 V.3 + T-045i: cada marca suena con su familia (good, bad, drag, cane). drag va en su propio
## player y se solapa con bad. Una marca sin familia (o sin clips) usa los pasos de tierra antiguos.
func _on_footstep(kind: StringName) -> void:
	if has_splint_layer(kind):
		_play_splint()
	var player: AudioStreamPlayer = _step_players.get(STEP_KIND_FAMILY.get(kind, &""))
	if player != null:
		_play(player)
	elif kind != &"drag" and kind != &"cane":  # T-037.23 #2: la vara no cae en el paso de tierra.
		_play(_footstep)


func _on_tile_probed(cell: Vector2i) -> void:
	_palm_pending = cell
	_play(_probe_hit)
	_play_flicker()


## Anillo 0: tile_reveal. Anillo cascade_trigger_ring: cascade_reveal una vez (spec §13 n.º 2).
func _on_ring_opened(ring: int, cells: Array[Vector2i]) -> void:
	if ring == 0:
		# Solo el anillo 0 que contiene la losa pulsada arma la secuencia; los anillos de cascada no.
		_palm_armed = _palm_pending if cells.has(_palm_pending) else Vector2i(-1, -1)
		_palm_pending = Vector2i(-1, -1)
		_cascade_flag_sound_played = false
		_play(_tile_open)
	elif ring == _cascade_trigger_ring:
		_play(_cascade)


func _on_flag_placed(_cell: Vector2i, auto: bool) -> void:
	if not auto:
		_play(_flag_plant)


func _on_flag_removed(_cell: Vector2i, by_cascade: bool) -> void:
	if not by_cascade:
		_play(_flag_remove)
	elif not _cascade_flag_sound_played:
		_cascade_flag_sound_played = true
		_play(_flag_remove_cascade)


func _on_action_blocked(_cell: Vector2i, _action: StringName) -> void:
	_play(_action_blocked)


func _on_mine_exploded(_cell: Vector2i) -> void:
	_cancel_palm()
	_play(_mine_explosion)
	_pressure_on_defeat()


func _on_game_lost(_cell: Vector2i) -> void:
	_fade_music()


func _on_loss_revealed(_mine_cells: Array[Vector2i], _wrong_flag_cells: Array[Vector2i]) -> void:
	_play(_sting_lose)


func _on_game_won(_time_s: float) -> void:
	if not _cine_active:  # T-616 #21: con cine en curso el final pone su propio sonido (como las marcas).
		_play(_sting_win)
	_fade_music()
	_refresh_hz_override()


func _on_game_paused() -> void:
	_play(_pause_toggle)
	_fade_music()
	_refresh_hz_override()


func _on_game_resumed() -> void:
	_play(_pause_toggle)
	_fade_music()
	_refresh_hz_override()


## T-378: pool de clips sin repetir seguidos. Vacío si no cargan clips.
func _build_randomizer(player_name: String, paths: Array[String], db: float) -> AudioStreamPlayer:
	var rnd := AudioStreamRandomizer.new()
	rnd.playback_mode = AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS
	var count: int = 0
	for path: String in paths:
		var stream: AudioStream = _load_path(path)
		if stream != null:
			rnd.add_stream(count, stream)
			count += 1
	var player: AudioStreamPlayer = _make_player(player_name, rnd if count > 0 else null, BUS_SFX)
	player.volume_db = db
	return player


func _on_tento_probe_started(_cell: Vector2i) -> void:
	tento_dig_plays += 1
	_play(_tento_dig)


func _on_tento_hesitated() -> void:
	tento_hesitate_plays += 1
	_play(_tento_hesitate)


## T-444: solo rutas con fichero (FileAccess, L-193: sin .import ResourceLoader.exists falla).
func _existing(paths: Array[String]) -> Array[String]:
	var out: Array[String] = []
	for p: String in paths:
		if FileAccess.file_exists(p) or FileAccess.file_exists(p + ".import"):
			out.append(p)
	return out


## AudioStreamRandomizer no tiene volumen por clip: la lata elige variacion ella misma (sin repetir la anterior)
## y fija volume_db = base + offset del clip (can_clip_offset_db). Clave de _can_variants = nombre del reproductor.
var _can_variants: Dictionary = {}  # String -> {"paths": Array[String], "streams": Array[AudioStream], "last": int, "base": float}
var last_can_clip: Dictionary = {}  # nombre -> ruta del ultimo clip sonado (tests A3)


func _build_can_randomizer(player_name: String, paths: Array[String], db: float) -> AudioStreamPlayer:
	var player: AudioStreamPlayer = _make_player(player_name, null, BUS_SFX)
	player.volume_db = db
	var ok_paths: Array[String] = []
	var streams: Array[AudioStream] = []
	for path: String in paths:
		var st: AudioStream = _load_path(path)
		if st != null:
			ok_paths.append(path)
			streams.append(st)
	_can_variants[player_name] = {"paths": ok_paths, "streams": streams, "last": -1, "base": db}
	if not streams.is_empty():
		player.stream = streams[0]
	return player


func _play_can_variant(player: AudioStreamPlayer, db_base: float = NAN) -> void:
	if player == null or not _can_variants.has(player.name):
		return
	var v: Dictionary = _can_variants[player.name]
	var streams: Array = v["streams"]
	if streams.is_empty():
		return
	var i: int = randi() % streams.size()
	if streams.size() > 1 and i == int(v["last"]):
		i = (i + 1 + randi() % (streams.size() - 1)) % streams.size()
	v["last"] = i
	var base: float = float(v["base"]) if is_nan(db_base) else db_base
	var path: String = (v["paths"] as Array)[i]
	last_can_clip[player.name] = path
	player.stream = streams[i]
	player.volume_db = base + float(can_clip_offset_db.get(path, 0.0))
	_play(player)


## lift = false: E1 (reproductor del gancho, cortable); true: E6 (tiron). Contador comun: suma de ambos.
func play_can_rattle(db_rel: float, lift: bool = true) -> void:
	tento_can_rattle_plays += 1
	_play_can_variant(_tento_can_rattle_lift if lift else _tento_can_rattle_hook, tento_can_drop_db + db_rel)


## T-453 (spec T-442 3b): fade del rattle de E1 (no toca E6). Al acabar para el reproductor.
func fade_can_rattle_hook(seconds: float) -> void:
	var p: AudioStreamPlayer = _tento_can_rattle_hook
	if p == null or not p.playing:
		return  # T-616 #22: el contador solo cuenta cortes reales.
	can_rattle_hook_cuts += 1
	_kill_can_fade()
	can_rattle_hook_fade = create_tween()
	can_rattle_hook_fade.tween_property(p, "volume_db", -80.0, maxf(seconds, 0.001))
	can_rattle_hook_fade.tween_callback(p.stop)


func _kill_can_fade() -> void:
	if can_rattle_hook_fade != null and can_rattle_hook_fade.is_valid():
		can_rattle_hook_fade.kill()
	can_rattle_hook_fade = null


func play_can_set_down() -> void:
	tento_can_set_down_plays += 1
	_play_can_variant(_tento_can_set_down)


func play_can_lid_creak() -> void:
	tento_can_lid_creak_plays += 1
	_play_can_variant(_tento_can_lid_creak)


## T-444: corta el sonido de lata en curso (reset de la secuencia).
func stop_tento_can_sfx() -> void:
	_kill_can_fade()
	for p: AudioStreamPlayer in [_tento_can_drop, _tento_can_rattle_hook, _tento_can_rattle_lift, _tento_can_set_down, _tento_can_lid_creak]:
		if p != null:
			p.stop()


## T-385: golpe de lata cuando la casa paga en la primera victoria de Tento.
func play_tento_can_drop() -> void:
	tento_can_drop_plays += 1
	_play(_tento_can_drop)
