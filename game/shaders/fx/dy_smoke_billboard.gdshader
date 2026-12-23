// T-115 (Ximena, look-dev): humo y polvo de la explosión de mina. Quads de MultiMesh orientados a
// cámara (conservan la escala por eje: polvo ancho y bajo, humo redondo), densidad de ruido fbm con
// deformación de dominio (nada de esferas), borde suave contra el suelo con la profundidad de escena,
// e iluminado por la propia sala: es humo de verdad, recibe la bombilla y el fogonazo.
// Por instancia: COLOR = tono sRGB del humo; INSTANCE_CUSTOM = (semilla, opacidad, calor, giro rad).
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert_wrap, specular_disabled;

uniform sampler2D depth_tex : hint_depth_texture, filter_linear;
/** Distancia (m) en la que el humo se funde con lo que tiene detrás: quita el corte contra la losa. */
uniform float soft_distance : hint_range(0.01, 2.0) = 0.2;
/** Densidad global: multiplica la opacidad de cada bocanada. */
uniform float density : hint_range(0.0, 3.0) = 2.3;
/** Escala del ruido dentro de cada quad: más alto, grano más fino. */
uniform float noise_scale : hint_range(0.5, 8.0) = 2.6;
/** Velocidad de la turbulencia interna (ciclos/s): el humo hierve despacio. */
uniform float churn_speed : hint_range(0.0, 1.0) = 0.12;
/** Cuánto se come el ruido el borde: 0 = disco, 1 = jirones. */
uniform float erosion : hint_range(0.0, 1.0) = 0.5;
/** Color del corazón incandescente (lineal). Ámbar sucio, no naranja de dibujo. */
uniform vec3 hot_color : source_color = vec3(1.0, 0.52, 0.24);
/** Energía máxima del calor (L-076: con AgX, ≤ ~1,7 para no lavar a blanco). */
uniform float hot_energy : hint_range(0.0, 4.0) = 2.2;
/** Cuánto mira la normal falsa hacia arriba: la bombilla cuelga del techo y el humo se ilumina por
 * la coronilla, como una nube contra el cielo. 0 = solo hacia cámara. */
uniform float top_bias : hint_range(0.0, 2.0) = 1.4;
/** Cuánto oscurece el humo su propio interior (autosombra falsa). */
uniform float self_shadow : hint_range(0.0, 1.0) = 0.6;

varying vec4 v_custom;
varying vec3 v_color;

vec3 srgb_to_linear(vec3 c) {
	return mix(pow((c + vec3(0.055)) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
			mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

float fbm(vec2 p) {
	float v = 0.0;
	float a = 0.5;
	for (int i = 0; i < 5; i++) {
		v += a * vnoise(p);
		p = p * 2.03 + vec2(1.7, 9.2);
		a *= 0.5;
	}
	return v;
}

void vertex() {
	v_custom = INSTANCE_CUSTOM;
	v_color = srgb_to_linear(COLOR.rgb);
	// Giro propio en el plano de pantalla para que dos bocanadas no se repitan.
	float c = cos(INSTANCE_CUSTOM.w);
	float s = sin(INSTANCE_CUSTOM.w);
	VERTEX.xy = mat2(vec2(c, s), vec2(-s, c)) * VERTEX.xy;
	// Billboard que conserva la escala por eje de la instancia.
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(
			vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
			vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
			vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0),
			vec4(0.0, 0.0, 0.0, 1.0));
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	float seed = v_custom.x;
	float opacity = v_custom.y;
	float heat = v_custom.z;
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	// Deformación de dominio: el contorno se rompe en volutas.
	vec2 q = UV * noise_scale + vec2(seed * 17.0, seed * 31.0);
	float t = TIME * churn_speed;
	vec2 warp = vec2(fbm(q + vec2(t, 0.0)), fbm(q + vec2(5.2, 1.3) - vec2(0.0, t)));
	float n = fbm(q + 1.6 * warp);
	float falloff = 1.0 - smoothstep(0.25, 1.0, r + (n - 0.5) * erosion);
	float d = clamp(falloff * (0.55 + 0.9 * n), 0.0, 1.0);
	// Borde suave contra la geometría (soft particles).
	float scene_d = texture(depth_tex, SCREEN_UV).r;
	vec4 ndc = vec4(SCREEN_UV * 2.0 - 1.0, scene_d, 1.0);
	vec4 view = INV_PROJECTION_MATRIX * ndc;
	view.xyz /= view.w;
	float soft = clamp((VERTEX.z - view.z) / soft_distance, 0.0, 1.0);
	// Normal esférica falsa (espacio de vista) para que la luz de la sala le dé volumen.
	vec3 up_view = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	NORMAL = normalize(vec3(p * 0.85, 0.65) + up_view * top_bias);
	float core = mix(1.0, 1.0 - self_shadow, d);
	ALBEDO = v_color * core * (0.75 + 0.5 * n);
	ROUGHNESS = 1.0;
	// Calor: solo el corazón denso brilla, y se enfría en décimas de segundo.
	float hot = heat * smoothstep(0.35, 0.95, d);
	EMISSION = hot_color * hot_energy * hot * hot;
	ALPHA = clamp(d * opacity * density, 0.0, 1.0) * soft;
}
