// Cruz de bandera errónea (brief VFX §B, T-012). Billboard con máscara tile_cross_albedo.png:
// R blanco = relleno (fill_color, #2B2A33), R negro = halo (#FFF6DF), A = forma. Sin sombreado.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;

uniform sampler2D mask : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 fill_color : source_color = vec4(0.169, 0.165, 0.2, 1.0); // #2B2A33
uniform vec4 halo_color : source_color = vec4(1.0, 0.965, 0.875, 1.0); // #FFF6DF
uniform float alpha_cutoff = 0.5;
// T-027: ver tile_glyph.gdshader.
uniform float display_gain = 1.0;
uniform float halo_gain = 1.0;

void vertex() {
	// Billboard: conserva posición y escala del nodo y mira siempre a la cámara.
	float scale_x = length(MODEL_MATRIX[0].xyz);
	float scale_y = length(MODEL_MATRIX[1].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		INV_VIEW_MATRIX[0] * scale_x,
		INV_VIEW_MATRIX[1] * scale_y,
		INV_VIEW_MATRIX[2],
		MODEL_MATRIX[3]);
}

void fragment() {
	vec4 tex = texture(mask, UV);
	ALBEDO = mix(halo_color.rgb * halo_gain, fill_color.rgb * display_gain, tex.r);
	ALPHA = tex.a;
	ALPHA_SCISSOR_THRESHOLD = alpha_cutoff;
}
