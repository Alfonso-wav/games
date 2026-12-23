// dy_post — postproceso de pantalla del estudio (guía §A2.5 y §B7.2). Autora: Ximena Rauch, T-037.A3.
// Una sola pasada en un ColorRect de CanvasLayer por DEBAJO del HUD (la UI nunca recibe grano).
// Orden físico: lente (aberración radial) → película (gradación, grano) → cámara (viñeta).
// crt_amount = 1 convierte la imagen en la señal de la cámara de vigilancia de «Mirar» (dy_crt
// a pantalla completa): barrido, grano fuerte, aberración de borde, viñeta 0,45 y piloto REC.
// Cuando el look se apruebe, el tech-artist puede pasarlo a CompositorEffect (lección 9).
shader_type canvas_item;

uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;

group_uniforms film;
// Intensidad del grano (guía 0,03–0,06 en juego). Más visible en sombras que en luces.
uniform float grain_amount : hint_range(0.0, 0.2) = 0.045;
// Tamaño del grano en píxeles a 1080p (guía 1,5 px).
uniform float grain_size_px : hint_range(0.5, 4.0) = 1.5;
// Fotogramas por segundo del grano (película: 24).
uniform float grain_fps : hint_range(1.0, 60.0) = 24.0;
// Aberración cromática en las esquinas, en píxeles a 1080p (guía ≤ 2). Cero en el centro.
uniform float aberration_px : hint_range(0.0, 4.0) = 1.6;
// Viñeta (guía 0,25–0,40).
uniform float vignette : hint_range(0.0, 1.0) = 0.32;
// Suavidad de la viñeta (radio donde empieza a caer).
uniform float vignette_softness : hint_range(0.1, 1.5) = 0.75;

group_uniforms grade;
// Negros levantados (guía ≤ 2 %).
uniform float black_lift : hint_range(0.0, 0.05) = 0.012;
// Tinte de sombras (guía: hacia azul-verde frío).
uniform vec3 shadow_tint = vec3(0.90, 1.0, 1.06);
// Tinte de altas luces (guía: hacia ámbar).
uniform vec3 highlight_tint = vec3(1.05, 1.0, 0.92);
// Fuerza del virado (nada de virados fuertes).
uniform float grade_strength : hint_range(0.0, 1.0) = 0.6;
// Contraste en curva S alrededor del gris medio.
uniform float s_curve : hint_range(0.0, 1.0) = 0.18;
// LUT 3D opcional en tira (alto N, ancho N×N). Si no hay, se usan las curvas de arriba.
uniform sampler2D lut_strip : filter_linear;
uniform bool use_lut = false;
uniform float lut_size = 32.0;

group_uniforms surveillance;
// 0 = juego, 1 = vista «Mirar» (cámara de vigilancia). El script lo anima con corte seco.
uniform float crt_amount : hint_range(0.0, 1.0) = 0.0;
// Opacidad de las líneas de barrido (guía 10–15 %).
uniform float scanline_opacity : hint_range(0.0, 0.4) = 0.13;
// Grano en «Mirar» (guía 0,08).
uniform float crt_grain : hint_range(0.0, 0.3) = 0.08;
// Viñeta en «Mirar» (guía 0,45).
uniform float crt_vignette : hint_range(0.0, 1.0) = 0.45;
// Saturación conservada en «Mirar» (guía: glifos y balizas ≥ 80 %).
uniform float crt_saturation : hint_range(0.5, 1.0) = 0.85;
// Color del piloto REC (dy_led_red).
uniform vec4 rec_color : source_color = vec4(1.0, 0.125, 0.125, 1.0);

float hash13(vec3 p3) {
	p3 = fract(p3 * 0.1031);
	p3 += dot(p3, p3.zyx + 31.32);
	return fract((p3.x + p3.y) * p3.z);
}

vec3 apply_lut(vec3 c) {
	float n = lut_size;
	float b = c.b * (n - 1.0);
	float b0 = floor(b);
	float b1 = min(b0 + 1.0, n - 1.0);
	vec2 uv = vec2((c.r * (n - 1.0) + 0.5) / (n * n), (c.g * (n - 1.0) + 0.5) / n);
	vec3 s0 = texture(lut_strip, uv + vec2(b0 / n, 0.0)).rgb;
	vec3 s1 = texture(lut_strip, uv + vec2(b1 / n, 0.0)).rgb;
	return mix(s0, s1, b - b0);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 res = 1.0 / SCREEN_PIXEL_SIZE;
	float k1080 = res.y / 1080.0;
	vec2 c = uv - 0.5;
	float r = length(c * vec2(res.x / res.y, 1.0));

	// Aberración radial: 0 en el centro, aberration_px en las esquinas (r ≈ 1).
	float ab_px = mix(aberration_px, 2.0, crt_amount) * k1080 * smoothstep(0.15, 1.0, r);
	vec2 dir = normalize(c + 1e-5) * ab_px * SCREEN_PIXEL_SIZE;
	vec3 col;
	col.r = texture(screen_tex, uv + dir).r;
	col.g = texture(screen_tex, uv).g;
	col.b = texture(screen_tex, uv - dir).b;

	// Gradación (la imagen ya viene tonemapeada por AgX).
	vec3 g = col;
	if (use_lut) {
		g = apply_lut(clamp(g, 0.0, 1.0));
	} else {
		float l = dot(g, vec3(0.2126, 0.7152, 0.0722));
		vec3 tint = mix(shadow_tint, highlight_tint, smoothstep(0.05, 0.6, l));
		g *= mix(vec3(1.0), tint, grade_strength);
		g = mix(g, g * g * (3.0 - 2.0 * g), s_curve);
		g = black_lift + g * (1.0 - black_lift);
	}
	col = g;

	// Vigilancia: algo de desaturación, barrido y corte de bandas.
	if (crt_amount > 0.0) {
		float l = dot(col, vec3(0.2126, 0.7152, 0.0722));
		vec3 cc = mix(vec3(l), col, crt_saturation);
		float line = 0.5 + 0.5 * sin(uv.y * res.y * 3.14159 / max(2.0 * k1080, 1.0));
		cc *= 1.0 - scanline_opacity * line;
		cc *= 1.0 - 0.04 * sin(uv.y * 6.0 - TIME * 2.3); // barrido lento de la señal
		cc = mix(cc, cc * vec3(0.92, 1.04, 0.98), 0.5);  // fósforo frío
		col = mix(col, cc, crt_amount);
	}

	// Grano: celda de grain_size_px a 1080p, animado a grain_fps, más fuerte en sombras.
	float frame = floor(TIME * grain_fps);
	vec2 cell = floor(FRAGCOORD.xy / max(grain_size_px * k1080, 1.0));
	float n = hash13(vec3(cell, frame)) + hash13(vec3(cell + 7.0, frame)) - 1.0;
	float l2 = dot(col, vec3(0.2126, 0.7152, 0.0722));
	float ga = mix(grain_amount, crt_grain, crt_amount) * mix(1.25, 0.45, smoothstep(0.0, 0.7, l2));
	col += n * ga;

	// Viñeta.
	float v = mix(vignette, crt_vignette, crt_amount);
	col *= 1.0 - v * smoothstep(vignette_softness * 0.45, vignette_softness * 1.15, r);

	// Piloto REC de «Mirar» (arriba a la izquierda, late cada segundo).
	if (crt_amount > 0.0) {
		vec2 px = FRAGCOORD.xy / k1080;
		float dotm = 1.0 - smoothstep(9.0, 11.0, length(px - vec2(60.0, 60.0)));
		float blink = step(0.5, fract(TIME));
		col = mix(col, rec_color.rgb * 1.2, dotm * blink * crt_amount);
	}

	COLOR = vec4(max(col, 0.0), 1.0);
}
