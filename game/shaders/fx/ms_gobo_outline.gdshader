// ms_gobo_outline — esquinas del selector sobre la losa objetivo (guía v2.1 §B4, GDD §6.2).
// Autora: Ximena Rauch (look-dev), T-037.A4; T-079h (decisión de Johannes, design/reviews/T-079h-highlight.md):
// el marco blanco cerrado pasa a cuatro esquinas en L de neón cian apagado. El selector principal es la luz real
// (GoboLight, SpotLight3D con recorte cuadrado): las esquinas solo marcan el objetivo cuando Tento tapa el foco.
// T-079r (revisión de Carla, art/reviews/minesweeper3d/T-079q.md): las L parecían líneas vectoriales de UI.
// Ahora el tubo es un hilo fino y tenue, y casi todo lo que se ve es su DERRAME: halación cercana (el brillo que
// se come el borde en la película) y un velo ancho que cae sobre la baldosa hacia dentro, más fuerte junto a las
// esquinas. El borde del gobo (la luz real) lo difumina board.tscn (proyector más blando y más niebla).
// Regla de color: cian = «dónde miro»; ámbar = «lo que he marcado» (baliza). No se mezclan.
// Uniforms que alimenta board.gd: fill_alpha y outline_ratio (este ya no manda el grosor). GoboLight: flagged y pulse.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

// Color de la luz (lo copia GoboLight; se mantiene por compatibilidad, las esquinas usan corner_color).
uniform vec4 gobo_color : source_color = vec4(0.749, 0.847, 0.902, 1.0);
// Esquinas sin baliza: cian apagado #6FB7C9.
uniform vec4 corner_color : source_color = vec4(0.435, 0.718, 0.788, 1.0);
// Esquinas con baliza: ámbar apagado (ms_gobo_flag #FFC25A rebajado).
uniform vec4 corner_color_flag : source_color = vec4(0.62, 0.42, 0.17, 1.0);
// 0 = cian, 1 = ámbar. Lo pone GoboLight.set_spot_state().
uniform float flagged : hint_range(0.0, 1.0) = 0.0;
// Relleno de la losa que manda board.gd (tapada 0,05; abierta 0,02; destello 0,35). Casi nulo a propósito.
uniform float fill_alpha : hint_range(0.0, 1.0) = 0.05;
// Heredado de board.gd (margen del quad sobre la losa). Ya no define el grosor.
uniform float outline_ratio : hint_range(0.0, 0.2) = 0.04;
// Medio grosor del hilo del tubo, en fracción del medio lado (0,007 ≈ 7 mm a cada lado). T-079r: antes 0,0152.
uniform float line_ratio : hint_range(0.002, 0.05) = 0.007;
// Largo de cada brazo de la L, fracción del lado (T-079r: 22 % → 16 %).
uniform float arm_ratio : hint_range(0.05, 0.5) = 0.16;
// Caída a lo largo del brazo: la punta conserva esta fracción del brillo del vértice (luz que se apaga, no trazo).
uniform float arm_tip_level : hint_range(0.0, 1.0) = 0.25;
// Retranqueo del tubo desde el borde del quad (fracción del medio lado): deja sitio a la halación por fuera.
uniform float tube_inset : hint_range(0.0, 0.1) = 0.035;
// Energía HDR del hilo del tubo. T-079r: 1,8 → 0,3; el ojo lee el derrame, no la línea.
uniform float outline_energy : hint_range(0.0, 6.0) = 0.3;
// Halación cercana: radio (fracción del medio lado, 0,035 ≈ 3,5 cm) y energía. Es el halo que difumina el hilo.
// Ojo: la sala va muy expuesta (AgX + exposición alta), así que 0,1 ya se ve claro a cámara de juego.
uniform float halo_radius : hint_range(0.005, 0.2) = 0.055;
uniform float halo_energy : hint_range(0.0, 3.0) = 0.2;
// Derrame: charco blando centrado en el vértice de cada L (no a lo largo del borde, que dibujaba un marco).
uniform float spill_radius : hint_range(0.05, 0.8) = 0.24;
uniform float spill_energy : hint_range(0.0, 1.0) = 0.10;
// Velo del borde del gobo a lo largo de todo el perímetro. 0 por defecto: con la exposición de la sala dibuja un marco.
uniform float edge_wash : hint_range(0.0, 1.0) = 0.0;
// Energía del relleno (por fill_alpha).
uniform float fill_energy : hint_range(0.0, 2.0) = 0.25;
// Respiración y parpadeo que escribe GoboLight (1 = nominal; ±8 % a 0,5 Hz; 0 en los cortes del neón).
uniform float pulse : hint_range(0.0, 1.5) = 1.0;
// Imperfección: el tubo no brilla igual en toda su longitud.
uniform float tube_unevenness : hint_range(0.0, 0.5) = 0.18;
// Grano del derrame (rompe las bandas del degradado en 8 bits y le quita limpieza de UI).
uniform float spill_grain : hint_range(0.0, 0.3) = 0.08;

float hash11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

float hash21(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

// Distancia de p al segmento a-b.
float seg_dist(vec2 p, vec2 a, vec2 b) {
	vec2 pa = p - a;
	vec2 ba = b - a;
	float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
	return length(pa - ba * h);
}

void fragment() {
	vec2 q = UV - 0.5;
	vec2 d = abs(q) * 2.0; // 0 centro, 1 borde del quad (cuadrante plegado)
	float aa = max(fwidth(d.x), fwidth(d.y));
	// Línea central del tubo y arranque de cada brazo.
	float c = 1.0 - tube_inset;
	float a0 = c - arm_ratio * 2.0;
	float dist = min(seg_dist(d, vec2(c, a0), vec2(c, c)), seg_dist(d, vec2(a0, c), vec2(c, c)));
	// Hilo del tubo: fino y con el filo ablandado (nunca más duro que 1,5 píxeles).
	float core = 1.0 - smoothstep(0.0, line_ratio * 2.5 + aa * 1.5, dist);
	// Halación: exponencial corta alrededor del hilo.
	float halo = exp(-dist / halo_radius);
	// Derrame: charco en el vértice de la L, cuadrático para que no tenga borde (por fuera lo corta el quad).
	float cd = length(d - vec2(c));
	float spill = exp(-(cd * cd) / (spill_radius * spill_radius));
	// Velo del borde del gobo: todo el perímetro interior, más suave que en las esquinas.
	float m = max(d.x, d.y);
	float wash = smoothstep(0.55, c, m) * (1.0 - smoothstep(c, 1.0, m)) * edge_wash;
	// Fundido en el borde del quad para que no se vea el corte del plano.
	float rim_fade = 1.0 - smoothstep(0.94, 1.0, m);
	// Cada esquina con su propio brillo (tubos distintos), y un poco de grano a lo largo.
	float corner_id = (q.x > 0.0 ? 1.0 : 0.0) + (q.y > 0.0 ? 2.0 : 0.0);
	float tube = 1.0 - tube_unevenness * hash11(corner_id * 7.0 + 3.0);
	tube *= 1.0 - tube_unevenness * 0.5 * hash11(floor((q.x + q.y) * 160.0) + corner_id * 31.0);
	float grain = 1.0 + spill_grain * (hash21(floor(UV * 420.0)) - 0.5) * 2.0;
	vec3 cc = mix(corner_color.rgb, corner_color_flag.rgb, flagged);
	float arm_fade = mix(1.0, arm_tip_level, smoothstep(0.0, arm_ratio * 2.0, cd));
	float glow = (halo * halo_energy * arm_fade + (spill + wash) * spill_energy) * grain * rim_fade;
	vec3 col = cc * (core * outline_energy * arm_fade + glow) * tube;
	// Relleno casi nulo de la luz (no del cian): solo dentro, sin tocar las esquinas.
	float inside = 1.0 - smoothstep(0.80, c, m);
	col += gobo_color.rgb * inside * min(fill_alpha, 0.35) * fill_energy;
	ALBEDO = col * pulse;
}
