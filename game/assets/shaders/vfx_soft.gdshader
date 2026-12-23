// Material de VFX de baja complejidad (T-012): color por instancia (MultiMesh use_colors), sombreado
// falso muy suave según la normal (shade = 0 lo deja plano) y sin transparencia. Los colores del
// MultiMesh se escriben como HEX sRGB y aquí se pasan a lineal.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

uniform float shade : hint_range(0.0, 1.0) = 0.18;

varying vec3 world_normal;
varying vec4 inst_color;

vec3 srgb_to_linear(vec3 c) {
	return mix(pow((c + vec3(0.055)) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}

void vertex() {
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	inst_color = COLOR;
}

void fragment() {
	float light = 0.5 + 0.5 * world_normal.y;
	ALBEDO = srgb_to_linear(inst_color.rgb) * (1.0 - shade * (1.0 - light));
}
