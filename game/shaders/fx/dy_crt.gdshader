// dy_crt — pantalla de tubo de rayos catódicos (guía v2.1 §B7, L3). Autora: Ximena Rauch (look-dev), T-037.11.
// Porqué físico de cada capa:
//   · Curvatura: el vidrio del tubo es un casquete; la imagen se dobla hacia las esquinas y el borde
//     queda en negro (la máscara de sombra no llega).
//   · Líneas de barrido: el haz pinta líneas horizontales con hueco entre ellas.
//   · Máscara de apertura: tríadas RGB de fósforo, visibles solo de cerca.
//   · Parpadeo y barra rodante: la red a 50 Hz contra la cámara deja una banda clara que sube despacio.
//   · Persistencia: el fósforo arrastra un poco hacia la derecha (el haz va de izquierda a derecha).
//   · T-057 Ancho del haz: un haz más intenso es más ancho (el spot del cañón crece con la corriente),
//     así que las líneas brillantes engordan y tapan su hueco y las oscuras quedan finas.
//   · T-057 Halación: la luz del fósforo se dispersa en el grosor del vidrio frontal y vuelve como un
//     halo suave alrededor de lo brillante. Va DESPUÉS de líneas y máscara: el vidrio no tiene rejilla.
//     (Ideas de TSUISHI/CRTshader, MIT; implementación propia.)
//   · T-067 Antimoaré: cuando el paso de línea cae por debajo de ~2 px de pantalla, las líneas y la
//     máscara RGB se funden hacia su media (fwidth de uv.y): de lejos el tubo es un brillo parejo, de cerca
//     conserva barrido y tríadas. Sin esto, la rejilla de 220 líneas batía con la rejilla de píxeles.
//   · El vidrio refleja la sala (rugosidad baja), así que la pantalla nunca es un plano emisivo muerto.
// La emisión del fósforo va ≤ 1,7 (L-076: AgX lava a blanco los emisivos saturados).
shader_type spatial;
render_mode blend_mix, cull_back, diffuse_burley, specular_schlick_ggx;

// Contenido (SubViewport con los textos de narrativa §4.3). Negro = fósforo apagado.
uniform sampler2D content : source_color, filter_linear, repeat_disable;
// Color del fósforo (P1 verde, P4 blanco frío…). Multiplica al contenido en luminancia.
uniform vec4 phosphor : source_color = vec4(0.49, 1.0, 0.75, 1.0);
// Energía de emisión del fósforo encendido.
uniform float energy : hint_range(0.0, 3.0) = 1.5;
// Brillo del fósforo «apagado» (el gris verdoso del tubo encendido sin señal).
uniform float black_level : hint_range(0.0, 0.2) = 0.01;
// Curvatura del tubo (0 plano).
uniform float curvature : hint_range(0.0, 0.5) = 0.18;
// Número de líneas de barrido visibles.
uniform float scanlines : hint_range(60.0, 600.0) = 220.0;
// Profundidad de las líneas (0 sin líneas).
uniform float scanline_depth : hint_range(0.0, 1.0) = 0.45;
// Intensidad de la máscara RGB (tríadas).
uniform float mask_amount : hint_range(0.0, 1.0) = 0.25;
// Parpadeo general (variación de brillo a 8–14 Hz con ruido).
uniform float flicker : hint_range(0.0, 0.5) = 0.06;
// Barra rodante: amplitud y velocidad (pantallas por segundo).
uniform float roll_amount : hint_range(0.0, 0.5) = 0.12;
uniform float roll_speed : hint_range(-1.0, 1.0) = 0.11;
// Nieve (ruido de señal). 1 = solo nieve (M4).
uniform float snow : hint_range(0.0, 1.0) = 0.012;
// Persistencia horizontal del fósforo, en fracción del ancho.
uniform float ghost : hint_range(0.0, 0.02) = 0.004;
// Inestabilidad horizontal (líneas que se desplazan a tirones).
uniform float jitter : hint_range(0.0, 0.02) = 0.002;
// Semilla por pantalla, para que no parpadeen a la vez.
uniform float seed : hint_range(0.0, 100.0) = 0.0;
// T-057: ancho del haz (sigma en fracción de línea) para fósforo apagado y a plena luminancia.
uniform float beam_min : hint_range(0.05, 0.5) = 0.17;
uniform float beam_max : hint_range(0.1, 0.8) = 0.42;
// T-057: halación (luz del fósforo dispersada en el vidrio): cantidad, radio (fracción del ancho) y umbral de luminancia.
uniform float halation_amount : hint_range(0.0, 1.5) = 0.8;
uniform float halation_radius : hint_range(0.0, 0.05) = 0.02;
uniform float halation_threshold : hint_range(0.0, 1.0) = 0.1;
// Rugosidad del vidrio frontal.
// T-067: líneas de barrido por píxel de pantalla desde las que las líneas empiezan a fundirse (0,35 = paso 2,9 px)
// y a las que ya han desaparecido (0,8 = paso 1,25 px).
uniform float moire_fade_start : hint_range(0.1, 1.0) = 0.35;
uniform float moire_fade_end : hint_range(0.2, 2.0) = 0.8;
uniform float glass_roughness : hint_range(0.0, 1.0) = 0.12;

float h11(float x) { return fract(sin(x * 127.1 + seed * 31.7) * 43758.5453); }
float h21(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233)) + seed) * 43758.5453); }

void fragment() {
	vec2 uv = UV;
	// Curvatura en barril.
	vec2 c = uv * 2.0 - 1.0;
	c *= 1.0 + curvature * dot(c, c) * vec2(0.6, 0.8) * 0.5;
	uv = c * 0.5 + 0.5;
	float inside = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
	// Esquinas redondeadas y caída de brillo hacia el borde (el haz llega más oblicuo).
	vec2 e = smoothstep(vec2(0.0), vec2(0.04), uv) * smoothstep(vec2(0.0), vec2(0.04), 1.0 - uv);
	float edge = e.x * e.y;
	float t = TIME;
	float line = floor(uv.y * scanlines);
	// Tirones de línea: unas pocas líneas por segundo se desplazan.
	float tear = step(0.985, h21(vec2(line, floor(t * 12.0)))) * (h11(line) - 0.5) * 0.03;
	vec2 suv = uv + vec2(tear + (h11(floor(t * 30.0)) - 0.5) * jitter, 0.0);
	vec3 src = texture(content, suv).rgb;
	src = max(src, texture(content, suv - vec2(ghost, 0.0)).rgb * 0.45);
	src = max(src, texture(content, suv - vec2(ghost * 2.5, 0.0)).rgb * 0.15);
	float lum = dot(src, vec3(0.299, 0.587, 0.114));
	// El rojo de REC conserva su color; lo demás es fósforo monocromo.
	float red = clamp((src.r - max(src.g, src.b)) * 2.0, 0.0, 1.0);
	vec3 img = mix(phosphor.rgb * lum, src, red);
	// Nieve.
	float n = h21(floor(uv * vec2(320.0, 240.0)) + floor(t * 24.0) * 1.37);
	img = mix(img, phosphor.rgb * n * 0.8, snow);
	img += phosphor.rgb * black_level;
	// Líneas de barrido con ancho de haz según luminancia (T-057): perfil gaussiano por línea.
	float dy = fract(uv.y * scanlines) - 0.5;
	float bw = mix(beam_min, beam_max, sqrt(clamp(lum, 0.0, 1.0)));
	float beam = exp(-0.5 * dy * dy / (bw * bw));
	// T-067: líneas por píxel de pantalla; por encima del umbral el perfil se sustituye por su media (gaussiana integrada).
	float lpp = fwidth(uv.y) * scanlines;
	float moire = smoothstep(moire_fade_start, moire_fade_end, lpp);
	float beam_avg = min(bw * 2.5066 * 1.25, 1.25);
	img *= mix(1.0, mix(beam * 1.25, beam_avg, moire), scanline_depth);
	// Máscara de apertura (tríadas verticales): solo de cerca; de lejos se funde con la misma banda.
	float px = fract(FRAGCOORD.x / 3.0);
	vec3 mask = vec3(step(px, 0.333), step(0.333, px) * step(px, 0.666), step(0.666, px));
	img *= mix(vec3(1.0), mix(mask * 2.2 + 0.2, vec3(1.0), moire), mask_amount);
	// Parpadeo y barra rodante.
	float fl = 1.0 - flicker * (0.5 + 0.5 * sin(t * 71.0 + seed)) * h11(floor(t * 11.0));
	float roll = 1.0 + roll_amount * smoothstep(0.12, 0.0, abs(fract(uv.y - t * roll_speed) - 0.5));
	// Halación (T-057): 8 muestras en anillo + 4 a medio radio del contenido, con umbral, sin rejilla.
	vec3 hal = vec3(0.0);
	for (int k = 0; k < 8; k++) {
		float a = float(k) * 0.785398 + 0.39;
		vec2 o = vec2(cos(a), sin(a) * 1.333) * halation_radius;
		hal += texture(content, suv + o).rgb;
		if (k < 4) { hal += texture(content, suv + o * 0.45).rgb * 1.5; }
	}
	hal /= 14.0;
	float hl = max(dot(hal, vec3(0.299, 0.587, 0.114)) - halation_threshold, 0.0) / max(1.0 - halation_threshold, 0.01);
	img += mix(phosphor.rgb, hal / max(max(hal.r, max(hal.g, hal.b)), 1e-3), red * 0.5) * hl * halation_amount;
	img *= fl * roll * edge * inside;
	ALBEDO = vec3(0.01, 0.012, 0.012);
	ROUGHNESS = glass_roughness;
	METALLIC = 0.0;
	SPECULAR = 0.6;
	EMISSION = img * energy;
}
