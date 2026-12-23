// Resaltado de la losa objetivo (brief VFX §A, T-012). Marco con esquinas redondeadas y velo interior.
// Sin sombreado y sin sombras. Board controla los parámetros cada frame (así el pulso se congela
// con la pausa): color (#FFD23F tapada, #FF5A3C con bandera), fill_alpha (velo; 0 = solo contorno,
// como en las losas abiertas) y outline_ratio (grosor del marco / lado del quad).
// Con fill_alpha cerca de 1 (destello de acción bloqueada) el marco se aclara, como la «energía 3,0».
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

uniform vec4 color : source_color = vec4(1.0, 0.824, 0.247, 1.0);
uniform float fill_alpha = 0.12;
uniform float outline_ratio = 0.04;
// Radio de las esquinas (0,06 m) en fracción del lado del quad (1,98 m).
uniform float corner_ratio = 0.03;
// Cuánto se aclara el marco con el destello (0 = nada).
uniform float flash_lighten = 0.4;
// T-027 v3: ganancia antes del tonemap Filmic, que oscurece y desatura el marco (sin ella el rojo de la bandera lo supera en croma).
uniform float frame_gain = 1.2;
// Y empuja el tono hacia #FFD23F: Filmic lo vira a verde-amarillo (h 98) y le quita croma.
uniform vec3 frame_tint = vec3(1.0, 0.9, 0.45);

void fragment() {
	vec2 p = abs(UV - vec2(0.5));
	vec2 q = p - vec2(0.5 - corner_ratio);
	// Distancia con signo al rectángulo redondeado (negativa dentro).
	float sd = length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - corner_ratio;
	float aa = max(fwidth(sd), 0.0005);
	float inside = 1.0 - smoothstep(-aa, aa, sd);
	float in_frame = smoothstep(-outline_ratio - aa, -outline_ratio + aa, sd);
	float frame = inside * in_frame;
	float veil = inside * (1.0 - in_frame) * fill_alpha;
	float flash = smoothstep(0.6, 1.0, fill_alpha);
	vec3 col = mix(color.rgb, vec3(1.0), flash * flash_lighten * frame);
	ALBEDO = col * frame_gain * mix(vec3(1.0), frame_tint, 1.0 - flash * flash_lighten);
	ALPHA = max(frame, veil);
}
