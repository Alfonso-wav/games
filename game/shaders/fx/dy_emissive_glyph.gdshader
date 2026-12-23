// dy_emissive_glyph — números y letras emisivos (guía §A6 y §B5.2). Primera pasada T-037.A4.
// Autora: Ximena Rauch (look-dev).
// Mientras llegan los tubos de neón modelados (B5.1), se aplica al TextMesh doble de Fernando y lo
// trata como una «letra de canal» de rótulo: la cara frontal emite y los laterales son chapa de
// hierro oscura que SÍ recibe luz. Eso arregla el «1» de canto que se leía «11»: antes los laterales
// brillaban igual que la cara y el canto parecía un segundo dígito; ahora el canto es metal en sombra.
// Nitidez: la emisión va casi en color puro y a energía moderada, para que AgX no la lave a blanco y
// el glow no la emborrone (el halo lo da el decal de charco, no el bloom).
shader_type spatial;
// cull_disabled + descarte geométrico: el TextMesh trae tapas interiores (las dos caras pegadas en
// z = 0) y su orden de vértices no es fiable; con cull_back se veía la tapa interior del dígito
// trasero, en espejo, junto al delantero (el «1» se leía «11» o «Π», L-073). Ahora se descartan las
// tapas interiores y las exteriores que no miran a la cámara, sin depender del winding.
// v4 (T-049t): el tubo sin gas es vidrio de verdad y deja ver lo de detrás (D2), así que el material escribe
// ALPHA y va por el pipeline transparente; depth_draw_always para que la cara sana siga tapando como antes.
// v5 (T-049t-v5, revisión de Carla T-037.22t): vidrio humo frío casi negro y más transparente, hilo un 15 %
// más fino y núcleo lila más vivo; el tubo SANO usa la misma construcción de hilo (núcleo blanco-cálido
// estrecho por el eje -> color del número -> caída hacia el vidrio; el halo lo pone el glow), no un relleno
// macizo; el frente del gas a medias es irregular (ruido de pocos píxeles), no un corte diagonal.
// v6 (T-049t-v6, revisión de Carla T-037.22u): (1) el reflejo de la bombilla cálida en el vidrio muerto se
// enfría: el vidrio humo lleva un baño metálico parcial con F0 frío, así el especular toma su tinte y deja
// de leerse marrón; (2) con gas_loss = 1 los halos del hilo y el punto del electrodo caen a ~0 y toda la
// emisión se recorta al trazo (nada brilla fuera de la tinta: la mancha roja era bloom del electrodo);
// (3) núcleo lila más saturado (antes rojo + lila = rosa); (4) el frente del gas a medias es una banda de
// ~12 % del alto del glifo con degradado de intensidad, para que el frente muera en vez de cortar.
// v7 (T-114e, Miriam; ajustes 1 y 2 de T-114c, research T-200): píxel LED en la cara frontal de los
// cubos del número voxel. Cada cubo es una celda: marco en chapa sin emisión, caída hacia el borde (0,55 del
// centro), núcleo blanqueado, variación ±12 % (solo atenúa) y como mucho UNA celda muerta por dígito, que
// elige tile.gd y llega por instance uniform. Por debajo de ~4 px por celda funde a relleno plano (moiré).
render_mode blend_mix, depth_draw_always, cull_disabled, diffuse_burley, specular_schlick_ggx;

// Color del número (tabla §B5.4). El código lo pone por número.
uniform vec4 glyph_color : source_color = vec4(0.24, 0.545, 1.0, 1.0);
// Energía HDR del núcleo. Guía 3–5; bajada a 1,7 en la v1 porque con AgX a 3 el azul y el rosa se lavaban a blanco.
uniform float emission_energy : hint_range(0.0, 8.0) = 1.7;
// Cuánto se aclara el centro del trazo respecto al borde (tubo grueso / LED difuso).
uniform float core_whiten : hint_range(0.0, 0.5) = 0.0;
// Fracción de emisión que conserva el bisel/canto respecto a la cara (guía: 50 %).
uniform float edge_emission_ratio : hint_range(0.0, 1.0) = 0.0;
// Polvo: manchas que apagan el tubo (guía 5–10 %).
uniform float dust_amount : hint_range(0.0, 0.3) = 0.08;
// Color de la chapa de los laterales (dy_iron oscurecido por hollín).
uniform vec4 casing_color : source_color = vec4(0.05, 0.048, 0.05, 1.0);
// Rugosidad de la chapa.
uniform float casing_roughness : hint_range(0.0, 1.0) = 0.7;
// Multiplicador del encendido (0 apagado, 1 encendido). Parpadeo de encendido (spec V.7).
// T-037.19 (Fernando): instance uniform, porque el material se comparte entre losas del mismo color.
instance uniform float power : hint_range(0.0, 1.0) = 1.0;
// T-037.19 (Fernando, D2): disuelto con ruido cuando Tento cruza el glifo (0 entero, 1 al máximo).
// v4 (T-049t): el gas se retira hacia el electrodo vivo y deja un hilo fino de plasma por el eje.
instance uniform float gas_loss : hint_range(0.0, 1.0) = 0.0;

// --- v7 (T-114e): píxel LED por cubo. Solo la cara frontal (v_cap) de los glifos voxel. ---
// Activa la rama de celdas. tile.gd la enciende solo con glyph_3d.voxel.
uniform bool use_cell_mask = false;
// Paso de la rejilla en metros de objeto (alto del glifo / 7). Los cubos están centrados en múltiplos de cell_m.
uniform float cell_m : hint_range(0.01, 0.5) = 0.057;
// Ancho del marco oscuro de la celda (fracción del lado; T-114c: 0,09). En chapa, sin emisión.
uniform float cell_frame : hint_range(0.0, 0.3) = 0.09;
// Ancho de la caída de brillo desde el marco hacia dentro (fracción del lado; T-114c: 0,10).
uniform float cell_soft : hint_range(0.0, 0.4) = 0.10;
// Brillo junto al marco respecto al centro (T-114c: 0,55).
uniform float cell_edge_level : hint_range(0.0, 1.0) = 0.55;
// Radio del núcleo blanqueado (fracción del lado, desde el centro; T-114c: 0,30). Cuánto blanquea: core_whiten.
uniform float cell_core_radius : hint_range(0.05, 0.5) = 0.30;
// Variación de brillo entre celdas (±; T-114c: ≤ 0,12 para no romper el 6/8 en deuteranopía). Nunca sube del look T-146.
uniform float cell_var : hint_range(0.0, 0.2) = 0.12;
// Brillo de la celda muerta (T-114c: ≥ 0,5). Sin parpadeo.
uniform float dead_cell_level : hint_range(0.0, 1.0) = 0.5;
// Píxeles de pantalla por celda por debajo de los cuales se funde a relleno plano (anti-moiré; T-200: ~4).
uniform float cell_min_px : hint_range(1.0, 16.0) = 4.0;
// Semilla por número (la pone tile.gd): cambia el reparto de la variación entre dígitos.
instance uniform float number_seed = 0.0;
// Celda muerta (columna, fila) en unidades de cell_m del espacio de objeto, o fuera de rango (-99) si no hay.
instance uniform vec2 dead_cell = vec2(-99.0, -99.0);

// --- v4: neón que pierde gas (research/knowledge/tech-artist.md, lección 11, «neón que pierde gas») ---
// Distancia al borde del trazo horneada por número (0 borde, 1 eje). Sin ella el hilo cae a un brillo
// uniforme y tenue. Se hornea con art/plans/T-049t_glyph_probe.gd -> res://materials/glyph_sdf/.
uniform sampler2D stroke_sdf : hint_default_black, filter_linear, repeat_disable;
uniform bool use_stroke_sdf = false;
// Rectángulo del SDF en espacio de objeto del TextMesh (x, y mínimos; ancho, alto), en metros.
uniform vec4 stroke_sdf_rect = vec4(-0.3, -0.4, 0.6, 0.8);
// Radio del hilo de plasma como fracción del medio ancho del tubo (Getty: «línea más fina»; 15–25 %).
uniform float thread_radius : hint_range(0.05, 0.5) = 0.17; // v5: 0,2 -> 0,17 (15 % más fino)
// Energía del hilo respecto a emission_energy en el extremo vivo (el área es tan pequeña que la media queda ~7 %).
uniform float thread_energy : hint_range(0.0, 2.0) = 0.7;
// Cuánto vira el núcleo del hilo a lila/azul (mercurio frío, aire); el halo conserva el tono del número.
uniform float thread_hue_shift : hint_range(0.0, 1.0) = 0.78; // v6: 0,4 -> 0,78 (se leía rosa)
// Serpenteo lateral del hilo, en fracción del SDF (décimas del radio del tubo).
uniform float thread_wander : hint_range(0.0, 0.03) = 0.006;
// Dirección (en el rectángulo del glifo, y arriba) hacia el electrodo vivo. El otro extremo queda casi muerto.
uniform vec2 live_dir = vec2(0.35, 1.0);
// Brillo del extremo muerto respecto al vivo.
uniform float dead_end_level : hint_range(0.0, 1.0) = 0.04;
// Parpadeo de ruido 1D en una sola zona del tubo: frecuencia (Hz) y centro de la zona a lo largo del eje (0 muerto, 1 vivo).
uniform float flicker_hz : hint_range(0.5, 2.0) = 1.2;
uniform float flicker_zone : hint_range(0.0, 1.0) = 0.55;
// Opacidad del vidrio humo: en el eje (se ve a Tento detrás, D2) y en los bordes (más grueso a la vista, más oscuro).
uniform float glass_alpha_center : hint_range(0.0, 1.0) = 0.16; // v5: 0,38 -> 0,16
uniform float glass_alpha_edge : hint_range(0.0, 1.0) = 0.55; // v5: 0,9 -> 0,55
// v5: tinte del vidrio humo (frío, casi negro, un punto violeta). Va al albedo: el color lo pone lo de detrás.
uniform vec4 glass_tint : source_color = vec4(0.03, 0.028, 0.045, 1.0);
// v5: brillo extra del núcleo lila del hilo muerto.
uniform float thread_core_boost : hint_range(0.5, 3.0) = 1.45;
// v5, tubo sano: radio del núcleo blanco-cálido (fracción del medio ancho del trazo), cuánto blanquea y nivel
// del cuerpo junto al vidrio (el color del número cae hacia el borde: no es un relleno plano).
uniform float healthy_core_radius : hint_range(0.05, 0.6) = 0.26;
uniform float healthy_core_white : hint_range(0.0, 1.0) = 0.75;
uniform float healthy_rim_level : hint_range(0.0, 1.0) = 0.22;
// v5: anchura (en el eje del tubo, 0..1) y escala del ruido del frente del gas a medias.
uniform float front_jitter : hint_range(0.0, 0.2) = 0.045;
uniform float front_noise_scale : hint_range(4.0, 80.0) = 34.0;
// v6: anchura de la banda de transición del frente (en el eje del tubo ~ alto del glifo; 0,10–0,15 = 10–15 %).
uniform float front_band : hint_range(0.02, 0.3) = 0.13;
// v6: color del baño frío del vidrio muerto (F0 del especular). Enfría el reflejo de luces cálidas.
uniform vec4 glass_coat : source_color = vec4(0.36, 0.42, 0.6, 1.0);
// v6: cuánto metal tiene ese baño (0 vidrio dieléctrico puro, especular blanco; 1 todo tintado y sin difuso).
uniform float glass_coat_metal : hint_range(0.0, 1.0) = 0.4;

varying float v_cap;
varying float v_nz;
varying float v_facing;
varying vec2 v_lp;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}
float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), u.x),
			mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}

void vertex() {
	// TextMesh: tapas con normal ±Z en espacio de objeto, laterales con normal en XY.
	v_cap = smoothstep(0.7, 0.95, abs(NORMAL.z));
	v_nz = NORMAL.z;
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_facing = dot(wn, normalize(CAMERA_POSITION_WORLD - wp));
	v_lp = VERTEX.xy;
}

float noise1(float x) {
	float i = floor(x);
	float f = fract(x);
	return mix(hash12(vec2(i, 7.13)), hash12(vec2(i + 1.0, 7.13)), f * f * (3.0 - 2.0 * f));
}

void fragment() {
	// Tapa interior (normal −Z de objeto: pegada a la otra cara) o tapa exterior de espaldas: fuera.
	if (v_nz < -0.5 || (v_cap > 0.5 && v_facing < 0.0)) {
		discard;
	}
	// Coordenadas del glifo (0..1, y arriba) y distancia al borde del trazo.
	vec2 g = (v_lp - stroke_sdf_rect.xy) / max(stroke_sdf_rect.zw, vec2(1e-4));
	float sdf = 0.75;
	float sdf_w = 0.75;
	if (use_stroke_sdf) {
		vec2 tuv = vec2(g.x, 1.0 - g.y);
		sdf = textureLod(stroke_sdf, tuv, 0.0).r;
		// Serpenteo: el hilo se desplaza unas décimas del radio, despacio, sin celdas.
		float wob = (noise1(g.y * 4.0 + TIME * 0.3) - 0.5) * 2.0 * thread_wander;
		sdf_w = textureLod(stroke_sdf, tuv + vec2(wob, 0.0), 0.0).r;
	}
	// A lo largo del tubo: 0 extremo muerto, 1 electrodo vivo.
	vec2 ld = normalize(live_dir);
	float along = clamp(dot(g - 0.5, ld) / (0.5 * (abs(ld.x) + abs(ld.y))) * 0.5 + 0.5, 0.0, 1.0);
	// La tinta ocupa el centro del rectángulo (margen del 20 %): se reparte el gradiente solo sobre ella.
	along = smoothstep(0.2, 0.8, along);
	// El gas se retira desde el extremo muerto hacia el vivo según gas_loss; con 1 queda solo el hilo.
	float starve = 0.0;
	if (gas_loss > 0.0) {
		float front = gas_loss * 1.25;
		// v5: frente irregular de pocos píxeles (dos octavas de ruido en el plano del glifo + deriva lenta).
		float fj = vnoise(g * front_noise_scale + vec2(0.0, TIME * 0.15)) * 0.65
				+ vnoise(g * front_noise_scale * 2.7 + 11.0) * 0.35;
		float fa = along + (fj - 0.5) * 2.0 * front_jitter;
		// v6: banda ancha (front_band) centrada donde estaba la v5, con cola de intensidad (pow): el gas
		// se va apagando antes de morir. Con gas_loss -> 1 se fuerza el muerto entero.
		float fc = front - 0.14;
		float sv = smoothstep(fc - front_band * 0.5, fc + front_band * 0.5, fa);
		starve = 1.0 - pow(sv, 0.6);
		starve = max(starve, smoothstep(0.9, 1.0, gas_loss));
	}
	float dust = smoothstep(0.55, 0.8, vnoise(v_lp * 9.0) * 0.7 + vnoise(v_lp * 31.0) * 0.3);
	float lit = mix(edge_emission_ratio, 1.0, v_cap) * (1.0 - dust_amount * dust * 1.5) * power;
	lit *= (1.0 - starve);
	vec3 core = mix(glyph_color.rgb, vec3(1.0), core_whiten);
	// v5, tubo sano: misma anatomía que el hilo del muerto. Núcleo estrecho blanco-cálido por el eje, cuerpo
	// del color del número que cae hacia el vidrio y halo del glow. Sin SDF, relleno como antes.
	vec3 healthy = core;
	if (use_stroke_sdf) {
		float hd = 1.0 - sdf_w;
		float haa = fwidth(hd) + 0.01;
		float h_core = 1.0 - smoothstep(healthy_core_radius * 0.4 - haa, healthy_core_radius + haa, hd);
		float h_body = exp(-pow(hd / 0.62, 2.0));
		vec3 warm_white = vec3(1.0, 0.86, 0.7) * max(max(core.r, core.g), core.b);
		vec3 body = core * mix(healthy_rim_level, 1.0, h_body);
		healthy = mix(body, warm_white * 1.9, h_core * healthy_core_white);
	}
	// Cara: albedo casi negro (el color es todo emisión, la sombra no la apaga). Canto: chapa.
	ALBEDO = mix(casing_color.rgb, glyph_color.rgb * 0.05, v_cap);
	METALLIC = mix(0.4, 0.0, v_cap);
	ROUGHNESS = mix(casing_roughness + 0.2 * vnoise(v_lp * 20.0), 0.5, v_cap);
	SPECULAR = 0.3;
	// v7 (T-114e): píxel LED. UV es 0..1 por quad (VoxelGlyph._quad); el id sale de v_lp (objeto, no vista).
	if (use_cell_mask && v_cap > 0.5) {
		vec2 e = min(UV, 1.0 - UV);
		float d = min(e.x, e.y); // Chebyshev: el borde rima con el cubo
		float aa = fwidth(d) + 0.002;
		float lit_c = smoothstep(cell_frame - aa, cell_frame + aa, d);
		float fall = smoothstep(cell_frame, cell_frame + cell_soft + aa, d);
		vec2 id = floor(v_lp / cell_m + 0.5);
		float h = hash12(id + vec2(number_seed, number_seed * 0.61));
		float vv = 1.0 + cell_var * (h * 2.0 - 1.0);
		float is_dead = step(abs(id.x - dead_cell.x) + abs(id.y - dead_cell.y), 0.5);
		float k_cell = min(vv * mix(1.0, dead_cell_level, is_dead), 1.0);
		float r = length(UV - 0.5);
		float core_k = (1.0 - smoothstep(0.0, cell_core_radius, r)) * core_whiten;
		// Cobertura: píxeles por celda. Por debajo de cell_min_px, todo el detalle funde a la media plana.
		vec2 duv = fwidth(UV);
		float px = 1.0 / max(max(duv.x, duv.y), 1e-5);
		float cov = smoothstep(cell_min_px * 0.5, cell_min_px, px);
		// Media de marco x caída con los valores por defecto (~0,60, integrada a mano): el relleno lejano no salta.
		float flat_k = (1.0 - 2.0 * cell_frame) * (1.0 - 2.0 * cell_frame) * mix(cell_edge_level, 1.0, 0.72);
		float k_near = k_cell * mix(cell_edge_level, 1.0, fall) * lit_c;
		healthy = mix(glyph_color.rgb, mix(glyph_color.rgb, vec3(1.0), core_k), cov);
		lit *= mix(flat_k, k_near, cov);
		// Marco: chapa de la carcasa (albedo y rugosidad), sin emisión.
		float frame = (1.0 - lit_c) * cov;
		ALBEDO = mix(ALBEDO, casing_color.rgb, frame);
		ROUGHNESS = mix(ROUGHNESS, casing_roughness, frame);
	}
	float dead = starve * v_cap;
	// --- Hilo de plasma: núcleo nítido + halo apretado + halo ancho (no iguales: si no, queda plano) ---
	float d_axis = 1.0 - sdf_w; // 0 en el eje, 1 en el borde del trazo
	float aa = fwidth(d_axis) + 0.01;
	float t_core = 1.0 - smoothstep(thread_radius * 0.55 - aa, thread_radius + aa, d_axis);
	float t_tight = exp(-pow(d_axis / (thread_radius * 2.2), 2.0));
	float t_wide = exp(-pow(d_axis / 0.9, 2.0));
	// v6: con el gas casi agotado no queda gas que difunda: halos y punto del electrodo caen a ~0.
	float halo_k = 1.0 - smoothstep(0.75, 1.0, gas_loss);
	t_tight *= halo_k;
	t_wide *= halo_k;
	// Un extremo vivo (con el punto brillante frente al electrodo) y el otro casi muerto.
	float endp = mix(dead_end_level, 1.0, pow(along, 2.2)) + mix(0.15, 1.2, halo_k) * smoothstep(0.88, 1.0, along);
	// Parpadeo de ruido 1D (0,5–2 Hz) con caídas a ~30 %, solo en una zona del tubo.
	float n1 = noise1(TIME * flicker_hz);
	float n2 = noise1(TIME * flicker_hz * 2.7 + 19.0);
	float fl = mix(1.0, 0.3, smoothstep(0.55, 0.78, n1)) * (0.88 + 0.12 * n2);
	float zone = 1.0 - smoothstep(0.08, 0.2, abs(along - flicker_zone));
	float flick = mix(1.0, fl, zone);
	vec3 thread_col = mix(core, vec3(0.5, 0.3, 1.0) * max(dot(core, vec3(0.333)), 0.35) * 1.7, thread_hue_shift);
	vec3 plasma = (thread_col * thread_core_boost * t_core + core * (0.35 * t_tight + 0.07 * t_wide)) * endp * flick;
	// --- Vidrio humo: más oscuro y más opaco en los bordes; depósito negro frente al extremo muerto ---
	float centre = smoothstep(0.08, 0.7, sdf);
	// v5: humo frío casi negro (antes gris con un punto del color del número: con luz cálida daba cuero).
	vec3 smoke = mix(glass_tint.rgb * 0.45, glass_tint.rgb, centre);
	smoke *= mix(0.35, 1.0, smoothstep(0.0, 0.14, along));
	ALBEDO = mix(ALBEDO, smoke, dead);
	// v6: baño frío. Con metal parcial el especular toma el color del albedo; el albedo muerto pasa a mezcla
	// humo + baño para que el reflejo de la bombilla salga azul pizarra, no ámbar. El difuso baja con el metal.
	ALBEDO = mix(ALBEDO, mix(smoke, glass_coat.rgb * 0.5, glass_coat_metal), dead);
	METALLIC = mix(METALLIC, glass_coat_metal, dead);
	ROUGHNESS = mix(ROUGHNESS, 0.16, dead);
	SPECULAR = mix(SPECULAR, 0.4, dead);
	float glass_a = mix(glass_alpha_edge, glass_alpha_center, centre);
	ALPHA = mix(1.0, max(glass_a, t_core * 0.9), dead);
	// v6: toda la emisión se recorta a la tinta (sdf > 0): fuera del trazo no brilla nada.
	float ink = use_stroke_sdf ? smoothstep(0.0, 0.04, sdf) : 1.0;
	EMISSION = (healthy * emission_energy * lit + plasma * emission_energy * thread_energy * power * dead) * ink;
}
