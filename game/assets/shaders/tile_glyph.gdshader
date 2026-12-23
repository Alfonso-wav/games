// Glifos 1-8 de las losas abiertas (brief VFX §B, T-012).
// Atlas máscara de 4 x 2 (tile_glyphs_albedo.png): R blanco = relleno, R negro = halo, A = forma.
// color = mix(halo_color, fill_color, tex.r). Sin sombreado, sin sombras. Un solo material para las
// 100 losas: la celda del atlas y el color del número van por instance uniform (Tile.open()).
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;

uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 halo_color : source_color = vec4(1.0, 0.965, 0.875, 1.0); // ui_cream #FFF6DF
uniform int columns = 4;
uniform int rows = 2;
uniform float alpha_cutoff = 0.5;
// T-027 (L-041): el tonemap tambien afecta a los materiales unshaded. Ganancia antes del tonemap: el trazo
// (display_gain, 1.0 = el HEX) y el halo (halo_gain, el tonemap lo oscurece mas). Calibradas con
// tools/lib/pipeline/shots/t027_gain_grid.gd: ΔE00 <= 3,3 en los 8 colores y halo L* >= 92.
uniform float display_gain = 1.0;
uniform float halo_gain = 1.0;

instance uniform vec4 fill_color : source_color = vec4(0.0, 0.0, 0.0, 1.0);
instance uniform int glyph_index = 0;

void fragment() {
	vec2 cell = vec2(float(glyph_index % columns), float(glyph_index / columns));
	// El margen evita que el filtro lineal y los mipmaps sangren de la celda vecina.
	vec2 uv = (cell + clamp(UV, vec2(0.004), vec2(0.996))) / vec2(float(columns), float(rows));
	vec4 tex = texture(atlas, uv);
	ALBEDO = mix(halo_color.rgb * halo_gain, fill_color.rgb * display_gain, tex.r);
	ALPHA = tex.a;
	ALPHA_SCISSOR_THRESHOLD = alpha_cutoff;
}
