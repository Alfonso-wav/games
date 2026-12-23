// Destello y anillo de onda (T-012). Un único MultiMesh de quads. INSTANCE_CUSTOM.x = modo:
// 0 = destello (billboard, disco suave), 1 = anillo plano en el suelo. INSTANCE_CUSTOM.y = opacidad.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0); // fx_flash #FFFFFF
uniform vec4 ring_color : source_color = vec4(1.0, 0.965, 0.875, 1.0); // pal_cream
uniform float ring_width = 0.16;

varying vec4 custom;

void vertex() {
	custom = INSTANCE_CUSTOM;
	if (INSTANCE_CUSTOM.x < 0.5) {
		float sx = length(MODEL_MATRIX[0].xyz);
		float sy = length(MODEL_MATRIX[1].xyz);
		MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
			INV_VIEW_MATRIX[0] * sx,
			INV_VIEW_MATRIX[1] * sy,
			INV_VIEW_MATRIX[2],
			MODEL_MATRIX[3]);
	} else {
		// El quad nace en el plano XY: lo tumbamos al plano XZ.
		VERTEX = vec3(VERTEX.x, 0.0, -VERTEX.y);
	}
}

void fragment() {
	float r = length(UV * 2.0 - 1.0);
	float a;
	vec3 col;
	if (custom.x < 0.5) {
		a = 1.0 - smoothstep(0.35, 1.0, r);
		col = flash_color.rgb;
	} else {
		a = (1.0 - smoothstep(0.94, 1.0, r)) * smoothstep(1.0 - ring_width - 0.06, 1.0 - ring_width, r);
		col = ring_color.rgb;
	}
	ALBEDO = col;
	ALPHA = a * custom.y;
}
