class_name CardFonts
extends RefCounted
## T-049i (plan §2.3): fuentes de tarjetas y CRT (guía §B10, D-004 A). Carga las variaciones de
## assets/ui/themes/; si faltan (exportación sin importar, headless) cae a SystemFont con aviso.

const CHAPTER_LINE1: String = "res://assets/ui/themes/font_chapter_line1.tres"
const CHAPTER_LINE2: String = "res://assets/ui/themes/font_chapter_line2.tres"
const CRT_TITLE: String = "res://assets/ui/themes/font_crt_title.tres"
const CRT_DATA: String = "res://assets/ui/themes/font_vt323.tres"
const PENCIL: String = "res://assets/ui/themes/font_accountant.tres"
const STAMP: String = "res://assets/ui/themes/font_stamp.tres"

const FALLBACK_STENCIL: Array[String] = ["Impact", "Arial Narrow", "Bahnschrift Condensed", "sans-serif"]
const FALLBACK_MONO: Array[String] = ["Consolas", "DejaVu Sans Mono", "Courier New", "monospace"]
const FALLBACK_PENCIL: Array[String] = ["Segoe Print", "Bradley Hand", "Comic Sans MS", "cursive"]

static var _cache: Dictionary = {}
static var _warned: Dictionary = {}


static func chapter_line1() -> Font:
	return _font_or_fallback(CHAPTER_LINE1, FALLBACK_STENCIL)


static func chapter_line2() -> Font:
	return _font_or_fallback(CHAPTER_LINE2, FALLBACK_STENCIL)


static func crt_title() -> Font:
	return _font_or_fallback(CRT_TITLE, FALLBACK_STENCIL)


static func crt() -> Font:
	return _font_or_fallback(CRT_DATA, FALLBACK_MONO)


static func pencil() -> Font:
	return _font_or_fallback(PENCIL, FALLBACK_PENCIL)


static func stamp() -> Font:
	return _font_or_fallback(STAMP, FALLBACK_STENCIL)


static func _font_or_fallback(res_path: String, fallback: Array[String]) -> Font:
	if _cache.has(res_path):
		return _cache[res_path]
	var font: Font = null
	if ResourceLoader.exists(res_path):
		font = load(res_path) as Font
	if font == null:
		if not _warned.has(res_path):
			_warned[res_path] = true
			push_warning("CardFonts: falta %s; uso fuente del sistema" % res_path)
		var sys := SystemFont.new()
		sys.font_names = PackedStringArray(fallback)
		font = sys
	_cache[res_path] = font
	return font
