// dy_fur_fin — cuerpo común de las aletas de silueta del pelo (T-064b). Autora: Ximena Rauch.
// Lo incluyen dy_fur_fin.gdshader (alpha hash, por defecto) y dy_fur_fin_scissor.gdshader (repuesto).
// Receta: research/knowledge/fur-pipeline.md §3b (Carlos). Malla: tools/lib/blender/fur_fins.py (Miriam).
//
// Porqué físico: las capas (dy_fur_shell) vistas a ras son planos casi paralelos a la mirada; dejan
// huecos y el contorno se ve «afeitado». En el contorno real la luz atraviesa hebras sueltas: eso es
// lo que pintan las aletas, tiras perpendiculares a la piel que solo existen donde la piel es silueta.
//
// Datos de la malla (glb de fur_fins.py):
//   NORMAL      = normal suavizada de la superficie en la raíz (la misma de las capas).
//   COLOR.rgb   = normal de la aleta (n·0,5+0,5), en ejes de Godot; en ejes de Blender (Z arriba) en los glb viejos (fin_normal_zup = true).
//   COLOR.a     = altura en la aleta: 0 en la raíz, 1 en la punta.
//   UV          = UV de la raíz (lee fur_density / fur_flow / fur_tip como las capas).
//   UV2         = (u = mechones a lo largo de la arista, v = altura invertida por glTF; no se usa).
// Sin blend: alpha hash o scissor, con depth. Sin ordenamiento de alfa.

render_mode cull_disabled, depth_draw_opaque, diffuse_lambert_wrap, specular_schlick_ggx;

// --- Silueta y fundido ---
// |N·V| de la piel por debajo del cual la aleta está entera (silueta pura).
uniform float sil_inner : hint_range(0.0, 0.5) = 0.06;
// |N·V| de la piel a partir del cual la aleta ya no existe (de frente la tapan las capas).
uniform float sil_outer : hint_range(0.05, 1.0) = 0.38;
// Peso del fundido por cara de la aleta (Romanick: max(0, 2|N_aleta·V| − 1)). 0 = sin fundido por cara.
uniform float face_fade : hint_range(0.0, 1.0) = 1.0;
// Opacidad global de las aletas (1 = la máscara de mechón manda).
uniform float fin_opacity : hint_range(0.0, 1.5) = 1.0;
// Normal de la aleta en COLOR.rgb. T-064c: los glb nuevos (tento_fins_head_skin.glb, skineado) ya la traen en ejes
// de Godot: false por defecto. Los viejos (tento_fins_head.glb, fur_fins.py de T-064b) la traen en ejes de
// Blender (Z arriba) y necesitan true en su material: se pasa a Y arriba de Godot.
uniform bool fin_normal_zup = false;

// --- Largo (coherente con dy_fur_shell) ---
// Largo del pelo en metros. La aleta se escala a este largo desde el horneado.
uniform float fur_length : hint_range(0.0, 0.08) = 0.03;
// Largo con el que se hornearon las aletas (fur_fins.py --fur-length).
uniform float fin_baked_length : hint_range(0.001, 0.08) = 0.03;
// Caída por gravedad de la punta (m), igual que las capas.
uniform float droop : hint_range(0.0, 0.03) = 0.006;

// --- Máscara de mechón procedural (UV2.x) ---
// Hebras por unidad de UV2.x (una unidad ≈ un mechón por arista).
uniform float strands_per_unit : hint_range(1.0, 40.0) = 9.0;
// Grosor de la hebra en la raíz (fracción de su celda).
uniform float strand_thickness : hint_range(0.1, 1.0) = 0.7;
// Inclinación lateral de cada hebra en la punta (fracción de celda): rompe la tira recta.
uniform float strand_lean : hint_range(0.0, 2.0) = 0.8;
// Variación de largo entre hebras (0 = todas iguales, cartón).
uniform float length_jitter : hint_range(0.0, 1.0) = 0.6;
// Fracción media de hebras que faltan (pelo ralo, roce). Cada mechón la varía (ver tuft_variation).
uniform float strand_gaps : hint_range(0.0, 0.9) = 0.25;
// T-064f: factor sobre fur_length para las aletas (la directora pidió ~1,5x: a cámara de juego medían un píxel).
uniform float fin_length_mul : hint_range(0.5, 3.0) = 1.5;
// T-064f: mechones de varias hebras (hebras por mechón) y cuánto cambian entre sí en largo y densidad.
uniform float tuft_size : hint_range(1.0, 12.0) = 4.0;
// 0 = todos los mechones iguales; 1 = unos largos y ralos, otros cortos y densos.
uniform float tuft_variation : hint_range(0.0, 1.0) = 0.8;
// T-064f: cuánto de color de punta conservan las aletas (0 = tintadas como la raíz, evita el halo claro en sombra).
uniform float fin_tip_mix : hint_range(0.0, 1.0) = 0.15;

// --- Color (mismo lenguaje que dy_fur_shell) ---
// Color de raíz (Tento: #1C1D21).
uniform vec4 root_color : source_color = vec4(0.110, 0.114, 0.129, 1.0);
// Color de punta (Tento: #454950). Lo sustituye fur_tip si use_baked_maps.
uniform vec4 tip_color : source_color = vec4(0.271, 0.286, 0.314, 1.0);
// Brillo de borde (sheen de terciopelo), como en las capas.
uniform float sheen : hint_range(0.0, 1.0) = 0.3;
// Translucidez de la punta a contraluz: en la silueta es lo que más se ve.
uniform vec3 backlight_color : source_color = vec3(0.10, 0.08, 0.07);
// Especular dieléctrico del pelo (0,35 = queratina mate), como fur_specular de las capas.
uniform float fur_specular : hint_range(0.0, 1.0) = 0.35;
// Escala del grano del alpha hash (1 = un píxel; más alto = grano más fino y más estable).
uniform float alpha_hash_scale : hint_range(0.1, 4.0) = 1.0;
// Umbral del recorte en la variante scissor.
uniform float alpha_scissor : hint_range(0.0, 1.0) = 0.35;

// --- T-050c: mapas horneados del groom, mismos que dy_fur_shell (UV de la raíz). ---
// Interruptor maestro: con false no se lee ningún mapa.
uniform bool use_baked_maps = false;
// Flujo (DATO, lineal): aquí solo se usa A = largo normalizado (sin TANGENT no hay peinado).
uniform sampler2D fur_flow : hint_default_black, filter_linear_mipmap, repeat_disable;
// Densidad (DATO, lineal): R = fracción de hebras que existen, G = ID de mechón.
uniform sampler2D fur_density : hint_default_white, filter_linear_mipmap, repeat_disable;
// Color de punta horneado (COLOR, sRGB).
uniform sampler2D fur_tip : source_color, hint_default_white, filter_linear_mipmap, repeat_disable;

varying vec3 v_surf_n;   // normal de la piel, vista
varying vec3 v_fin_n;    // normal de la aleta, vista
varying float v_h;       // altura 0..1

float fin_hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

// Una hebra por celda de u: se afina hacia la punta y se inclina un poco. Devuelve cobertura 0..1.
float fin_strand(float u, float h, float len_mul, float seed) {
	float g = u * strands_per_unit;
	float id = floor(g);
	float r1 = fin_hash12(vec2(id, seed));
	float r2 = fin_hash12(vec2(id + 11.0, seed * 1.7));
	float r3 = fin_hash12(vec2(id + 23.0, seed + 5.0));
	// Mechón: dos azares por grupo de hebras. Uno manda sobre el largo, el otro sobre la densidad (huecos).
	float tid = floor(id / tuft_size);
	float t1 = fin_hash12(vec2(tid + 3.0, seed * 2.3));
	float t2 = fin_hash12(vec2(tid + 71.0, seed + 9.0));
	float tuft_len = mix(1.0, mix(0.35, 1.0, t1), tuft_variation);      // largos y cortos
	float tuft_gap = mix(strand_gaps, mix(0.02, 0.7, 1.0 - t1 * 0.6 - t2 * 0.4), tuft_variation); // los cortos densos, los largos escasos
	tuft_gap = mix(tuft_gap, 0.75 * (1.0 - t1) + 0.02, tuft_variation * 0.5);
	if (r3 < tuft_gap) {
		return 0.0;
	}
	float len = mix(1.0, 1.0 - length_jitter, r1) * len_mul * tuft_len;
	if (h > len) {
		return 0.0;
	}
	float k = h / max(len, 1e-3);
	float x = fract(g) - 0.5 - (r2 - 0.5) * 0.5 - (r2 - 0.5) * strand_lean * k * k;
	float w = strand_thickness * 0.5 * (1.0 - k);
	float px = max(fwidth(g), 1e-4);
	return clamp((w - abs(x)) / px + 0.5, 0.0, 1.0);
}

void vertex() {
	float h = COLOR.a;
	v_h = h;
	// Escalar al largo actual: la aleta está extruida por NORMAL hasta fin_baked_length.
	VERTEX -= NORMAL * fin_baked_length * h * (1.0 - fur_length * fin_length_mul / fin_baked_length);
	VERTEX.y -= droop * h * h;
	vec3 fn = COLOR.rgb * 2.0 - 1.0;
	if (fin_normal_zup) {
		fn = vec3(fn.x, fn.z, -fn.y);
	}
	v_surf_n = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_fin_n = normalize((MODELVIEW_MATRIX * vec4(fn, 0.0)).xyz);
}

void fragment() {
	vec3 sn = normalize(v_surf_n);
	float ndv = abs(dot(sn, VIEW));
	float sil = 1.0 - smoothstep(sil_inner, sil_outer, ndv);
	float face = mix(1.0, max(0.0, 2.0 * abs(dot(normalize(v_fin_n), VIEW)) - 1.0), face_fade);
	float h = v_h;
	float len_mul = 1.0;
	float dens = 1.0;
	vec3 tip = tip_color.rgb;
	if (use_baked_maps) {
		len_mul = textureLod(fur_flow, UV, 0.0).a;
		dens = texture(fur_density, UV).r;
		tip = texture(fur_tip, UV).rgb;
	}
	// Dos familias de hebras desfasadas: sin repetición visible en la tira.
	float m = max(fin_strand(UV2.x, h, len_mul, 1.0), fin_strand(UV2.x * 1.37 + 0.31, h, len_mul * 0.9, 7.0));
	if (use_baked_maps && fin_hash12(vec2(floor(UV2.x * strands_per_unit), 41.0)) > dens) {
		m = 0.0;
	}
	float alpha = sil * face * m * fin_opacity;
	// T-064f: tintadas como la raíz; la punta clara solo entra en fin_tip_mix para que no haya halo en sombra.
	vec3 col = mix(root_color.rgb, tip, smoothstep(0.25, 0.95, h) * fin_tip_mix);
	ALBEDO = col * mix(0.55, 1.0, h); // oclusión: la raíz queda dentro del manto de las capas
	ROUGHNESS = mix(0.85, 0.6, h);
	SPECULAR = fur_specular;
	// La luz se calcula con la normal de la PIEL, no con la de la aleta: así casa con las capas.
	NORMAL = sn;
	RIM = sheen * h * 0.5; // el brillo de borde queda para la luz de contra, no para el ambiente
	RIM_TINT = 0.5;
	BACKLIGHT = backlight_color * h;
	ALPHA = clamp(alpha, 0.0, 1.0);
#ifdef FIN_SCISSOR
	ALPHA_SCISSOR_THRESHOLD = alpha_scissor;
#else
	ALPHA_HASH_SCALE = alpha_hash_scale;
#endif
}
