// dy_whisker_min — bigotes/terrones de Tento v31 (material tento_props_extra) con ANCHO MÍNIMO en pantalla.
// Autora: Ximena Rauch, T-037.A13. Los bigotes son prismas de 4 caras de ~1 mm: a 3 m miden menos de
// un píxel y el rasterizador los pierde o los parpadea. Aquí se inflan a lo largo de la normal (radial en
// un prisma) solo lo que falta para llegar a min_px píxeles de diámetro; de cerca no hacen nada.
// Sirve para todo el mesh Tento_whiskers; para Tento_soil_clods basta el StandardMaterial3D original.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;

// Mini-atlas de props extra (tento_v31b_extra_albedo.png).
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
// Normal map del mismo atlas (opcional).
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap, repeat_disable;
// Rugosidad del atlas (canal R de tento_v31b_extra_rough.png, opcional).
uniform sampler2D rough_tex : hint_default_white, filter_linear_mipmap, repeat_disable;
// Diámetro mínimo del bigote en píxeles de pantalla. 1.0 = un píxel; más sube el grosor aparente.
uniform float min_px : hint_range(0.0, 3.0) = 1.1;
// Radio real del prisma en metros (Bruno: ~0,5 mm). Con esto sabemos cuánto inflar.
uniform float base_radius_m : hint_range(0.0001, 0.003) = 0.0005;

void vertex() {
	float depth = max(-(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z, 0.05);
	float px_world = 2.0 * depth / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y);
	float want_r = 0.5 * min_px * px_world;
	VERTEX += NORMAL * max(want_r - base_radius_m, 0.0);
}

void fragment() {
	ALBEDO = texture(albedo_tex, UV).rgb;
	ROUGHNESS = texture(rough_tex, UV).r;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
}
