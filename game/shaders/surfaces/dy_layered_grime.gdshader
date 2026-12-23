// dy_layered_grime — material de capas del estudio DarkYneo (guía §A6, primera pasada T-037.A4).
// Autora: Ximena Rauch (look-dev). Todo procedural hasta que lleguen las texturas de Miri (T-037.A2):
// cuando lleguen, base_albedo / base_normal sustituyen al ruido de la capa base y el resto de capas
// (desgaste, suciedad por altura, humedad, grietas) se mantiene.
//
// Capas, de abajo arriba (porqué físico entre paréntesis):
//   1. Base por tipo de superficie (hormigón, baldosa hidráulica, cajón, azulejo/ladrillo, pintura, tela).
//   2. Desgaste: pigmento gastado y esquinas saltadas (la abrasión se come primero lo que sobresale).
//   3. Suciedad por altura: el polvo y el carbón se acumulan abajo y en las juntas (gravedad + escoba).
//   4. Humedad: oscurece el albedo y baja la rugosidad (el agua llena los poros: menos difusión).
//   5. Micro-relieve por bump de derivadas: rompe la luz rasante de L1 y de los focos.
// Variación por instancia: hash de NODE_POSITION_WORLD (dos losas vecinas nunca son iguales, §B6 M1).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

// Tipo de superficie: 0 hormigón/suelo · 1 baldosa hidráulica (losa tapada) · 2 cajón abierto (ms_pit
// + angular oxidado) · 3 pared (azulejo abajo, ladrillo arriba) · 4 metal pintado gastado (casco, tubo,
// vara) · 5 tela vieja (chaleco, arnés).
uniform int surface_kind : hint_range(0, 5) = 0;
// Coordenadas de objeto en vez de mundo. Obligatorio en personajes animados (el ruido no «nada»).
uniform bool object_space = false;
// Provisional (techo de 5,1 m de la sala de prototipo): no dibujar las caras que miran hacia arriba,
// para que la cámara de «Mirar», que está a 14,5 m, vea la sala. Quitar cuando el techo suba a 16 m.
uniform bool hide_up_faces = false;

group_uniforms base;
// Color base (sRGB). Tokens: dy_concrete #5E5C58, ms_pit #34312C, ms_wall_tile #C9C2AE…
uniform vec4 base_color : source_color = vec4(0.369, 0.361, 0.345, 1.0);
// Segundo color del tipo (pigmento A de la baldosa, ladrillo de la pared, óxido del metal…).
uniform vec4 accent_color : source_color = vec4(0.478, 0.290, 0.227, 1.0);
// Tercer color (pigmento B de la baldosa, junta, metal desnudo bajo la pintura…).
uniform vec4 accent2_color : source_color = vec4(0.369, 0.416, 0.400, 1.0);
// Rugosidad media de la capa base. La variación (±) la añade el ruido.
uniform float base_roughness : hint_range(0.0, 1.0) = 0.82;
// Amplitud de la variación de rugosidad (§B6 M1: ninguna superficie cercana con rugosidad constante).
uniform float roughness_variation : hint_range(0.0, 0.5) = 0.18;
// Metálico de la capa base (0 salvo metal).
uniform float base_metallic : hint_range(0.0, 1.0) = 0.0;
// Escala del ruido de mancha, en ciclos por metro.
uniform float blotch_scale : hint_range(0.05, 8.0) = 0.9;
// Cuánto oscila el valor de la base entre manchas (0 = color plano, prohibido).
uniform float blotch_strength : hint_range(0.0, 1.0) = 0.35;

group_uniforms textures;
// Capa base pintada (texturas de Miri, T-037.A2). Si está activa, sustituye al color/relieve procedural
// de la base; desgaste, suciedad, humedad y variación por instancia siguen encima.
uniform bool use_textures = false;
uniform sampler2D tex_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
// ORM: R oclusión, G rugosidad, B metal.
uniform sampler2D tex_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
// Máscara de charcos opcional (blanco = charco).
uniform sampler2D tex_puddle : hint_default_black, filter_linear_mipmap, repeat_enable;
uniform bool use_puddle_mask = false;
// Metros que cubre una repetición de la textura (losa: 1,9 m; suelo: 4 m).
uniform float tex_size_m : hint_range(0.25, 16.0) = 1.9;
// true = coordenadas de objeto (losas, encajan con la pieza); false = mundo (suelo, paredes).
uniform bool tex_object_uv = true;
// Fuerza del mapa de normales.
uniform float tex_normal_strength : hint_range(0.0, 2.0) = 1.0;
// Invertir el verde del mapa de normales. Las texturas de Miri salen en convención OpenGL (comprobado
// en T-037.11 por correlación de derivadas: −0,8 en las seis), así que va en false. Solo para DirectX.
uniform bool tex_normal_flip_y = false;
// Segunda variante de dibujo (hydraulic_tile_b). Si hay variante, cada instancia elige A o B por hash.
uniform bool use_variant_b = false;
uniform sampler2D tex_albedo_b : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_normal_b : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_orm_b : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
// Proporción de instancias con la variante B.
uniform float variant_b_ratio : hint_range(0.0, 1.0) = 0.4;
/// T-146d: multiplicador de la textura de albedo (1 = sin cambio). Sube la losa para que el traje oscuro se lea.
uniform float tex_albedo_gain : hint_range(0.5, 4.0) = 1.0;
// Giro por instancia en pasos de 90° (solo con coordenadas de objeto): el mismo dibujo nunca repite fase.
uniform bool rotate_per_instance = true;

group_uniforms decals;
// Atlas de decals de Miri (decals_v1, 4 × 4 celdas de 512 px). Índices: 0 humedad · 1 corona de humedad ·
// 2–3 goteos · 4–6 grietas · 7 mancha pequeña · 8–11 plantillas de texto. Una consulta por fragmento.
uniform bool use_decals = false;
uniform sampler2D decal_atlas : source_color, filter_linear_mipmap, repeat_disable;
// Qué celdas puede usar esta superficie (bit i = celda i). Suelo: humedad + grietas; pared: todo.
uniform int decal_mask = 4095;
// Lado de la rejilla de dispersión (m). Cada casilla tiene como mucho un decal.
uniform float decal_cell_m : hint_range(0.5, 12.0) = 3.0;
// Probabilidad de que una casilla tenga decal.
uniform float decal_density : hint_range(0.0, 1.0) = 0.35;
// Tamaño del decal respecto a la casilla (mín, máx).
uniform vec2 decal_scale = vec2(0.45, 0.9);
// Opacidad global del decal.
uniform float decal_opacity : hint_range(0.0, 1.0) = 0.85;
// Las plantillas de texto solo por debajo de esta altura (m, mundo): se pintan a mano, a la altura del brazo.
uniform float decal_stencil_max_y : hint_range(0.0, 20.0) = 4.5;

group_uniforms wear;
// Desgaste del pigmento o la pintura (0 nuevo, 1 casi borrado).
uniform float wear_amount : hint_range(0.0, 1.0) = 0.45;
// Densidad de grietas finas (0 ninguna).
uniform float crack_amount : hint_range(0.0, 1.0) = 0.5;
// Color de la grieta y de la junta (dy_soot #1C1D21).
uniform vec4 crack_color : source_color = vec4(0.110, 0.114, 0.129, 1.0);

group_uniforms grime;
// Color de la suciedad que se multiplica (dy_grime #2A241D).
uniform vec4 grime_color : source_color = vec4(0.165, 0.141, 0.114, 1.0);
// Cantidad de suciedad global.
uniform float grime_amount : hint_range(0.0, 1.0) = 0.45;
// Altura (m) hasta la que sube la suciedad de suelo en paredes y personajes.
uniform float grime_height_m : hint_range(0.0, 4.0) = 1.2;

group_uniforms wet;
// Proporción de superficie mojada (charcos en suelos, humedad que sube en paredes).
uniform float wet_amount : hint_range(0.0, 1.0) = 0.3;
// Rugosidad del agua (dy_wet_surface: 0,05).
uniform float wet_roughness : hint_range(0.0, 0.3) = 0.14;
// Cuánto oscurece el agua el albedo.
uniform float wet_darken : hint_range(0.0, 1.0) = 0.55;

group_uniforms detail;
// Fuerza del micro-relieve (bump de derivadas). Más de 1,5 «hierve» a distancia.
uniform float bump_strength : hint_range(0.0, 3.0) = 0.8;
// Escala del micro-relieve en ciclos por metro.
uniform float bump_scale : hint_range(1.0, 120.0) = 22.0;

group_uniforms geometry;
// Lado visible de la losa (m) para el marco del cajón y el dibujo de la baldosa.
uniform float tile_size_m : hint_range(0.5, 4.0) = 1.9;
// Altura local de la cara superior de la losa tapada (m).
uniform float tile_top_y : hint_range(-1.0, 1.0) = 0.05;
// Altura (m, mundo) a la que el azulejo da paso al ladrillo en las paredes.
uniform float wall_tile_top_m : hint_range(0.5, 10.0) = 3.0;
// Lado del azulejo de pared (m de juego: 15 cm reales × 6,67).
uniform float wall_tile_m : hint_range(0.2, 2.0) = 1.0;
// Escurrimientos verticales de agua en el ladrillo (el agua baja por el muro y deja cal y verdín).
uniform float wall_streaks : hint_range(0.0, 1.0) = 0.6;
// Franja de salitre (m, mundo): la sal cristaliza donde se evapora el frente de humedad que sube.
uniform float saltpetre_line_m : hint_range(0.0, 8.0) = 2.4;
// Ancho del angular de hierro del cajón (m).
uniform float pit_frame_m : hint_range(0.0, 0.3) = 0.09;

varying vec3 v_pos;      // posición en el espacio elegido (mundo u objeto)
varying vec3 v_nrm;      // normal en ese mismo espacio
varying vec3 v_world;    // siempre mundo (altura para suciedad/humedad)
varying vec3 v_local;    // siempre objeto (marco del cajón, dibujo de la baldosa)
varying vec3 v_lnrm;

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

float fbm(vec2 p) {
	float a = 0.5;
	float s = 0.0;
	for (int i = 0; i < 5; i++) {
		s += a * vnoise(p);
		p = p * 2.03 + vec2(17.1, 5.7);
		a *= 0.5;
	}
	return s;
}

// Proyección plana según la normal dominante (sin costuras visibles en cajas y muros).
vec2 planar(vec3 p, vec3 n) {
	vec3 an = abs(n);
	if (an.y > an.x && an.y > an.z) return p.xz;
	if (an.x > an.z) return p.zy;
	return p.xy;
}

// Marco cotangente (Schüler) a partir de derivadas de pantalla: T = dp/du, B = dp/dv para CUALQUIER
// proyección (planar, objeto, girada). No depende de las tangentes de la malla (las de BoxMesh no
// coinciden con nuestras coordenadas planas: de ahí la sospecha de normales «invertidas» de la fase 1).
mat3 cotangent_frame(vec3 n, vec3 p, vec2 uv) {
	vec3 dp1 = dFdx(p);
	vec3 dp2 = dFdy(p);
	vec2 duv1 = dFdx(uv);
	vec2 duv2 = dFdy(uv);
	vec3 dp2perp = cross(dp2, n);
	vec3 dp1perp = cross(n, dp1);
	vec3 t = dp2perp * duv1.x + dp1perp * duv2.x;
	vec3 b = dp2perp * duv1.y + dp1perp * duv2.y;
	float invmax = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-12));
	return mat3(t * invmax, b * invmax, n);
}

// Coordenadas planas legibles: u hacia la derecha del que mira la cara, v hacia abajo (como la imagen).
// Así las plantillas de texto no salen en espejo y los goteos caen hacia el suelo.
vec2 planar_readable(vec3 p, vec3 n) {
	vec3 an = abs(n);
	if (an.y > an.x && an.y > an.z) return p.xz;
	if (an.x > an.z) return vec2(-p.z * sign(n.x), -p.y);
	return vec2(p.x * sign(n.z), -p.y);
}

// Grieta fina: la isolínea 0,5 de un fbm deformado.
float crack(vec2 p, float width) {
	float n = fbm(p + 0.6 * vec2(fbm(p * 1.7), fbm(p * 1.7 + 9.2)));
	return 1.0 - smoothstep(0.0, width, abs(n - 0.5));
}

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_local = VERTEX;
	v_lnrm = NORMAL;
	v_pos = object_space ? VERTEX : v_world;
	v_nrm = object_space ? NORMAL : normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	if (hide_up_faces && v_nrm.y > 0.5) {
		discard;
	}
	float inst = hash12(NODE_POSITION_WORLD.xz * 0.731 + NODE_POSITION_WORLD.y);
	vec2 uv = planar(v_pos, v_nrm) + inst * 37.0;
	float blotch = fbm(uv * blotch_scale);
	float fine = fbm(uv * bump_scale * 0.25);

	vec3 col = base_color.rgb;
	float rough = base_roughness;
	float metal = base_metallic;
	float height = fbm(uv * bump_scale);          // relieve base
	float cavity = 0.0;                            // juntas y grietas: más suciedad, menos luz

	if (surface_kind == 1) {
		// Baldosa hidráulica: 2 × 2 piezas de 0,95 m con un motivo original de dos pigmentos.
		vec2 lp = v_local.xz / (tile_size_m * 0.5);       // −1..1 en la cara de la losa
		vec2 q = fract(lp * 0.5 * 2.0 + 0.5 * 2.0);       // una pieza = 0..1
		vec2 c = q - 0.5;
		float diamond = abs(c.x) + abs(c.y);
		float ring = abs(length(c) - 0.36);
		float corner = length(min(q, 1.0 - q));
		float pa = max(1.0 - smoothstep(0.20, 0.215, diamond), 1.0 - smoothstep(0.15, 0.165, corner));
		float pb = (1.0 - smoothstep(0.035, 0.045, ring)) * (1.0 - pa);
		// Pigmento gastado: el paso de la escoba borra el color en manchas.
		float worn = smoothstep(0.35, 0.75, fbm(uv * 3.1 + 4.0) + wear_amount * 0.45 - 0.2);
		vec3 pig = mix(base_color.rgb, accent_color.rgb, pa * (1.0 - worn * 0.7));
		pig = mix(pig, accent2_color.rgb, pb * (1.0 - worn * 0.7));
		col = pig;
		// Junta entre piezas, rellena de cal sucia.
		float joint = 1.0 - smoothstep(0.004, 0.012, min(min(q.x, 1.0 - q.x), min(q.y, 1.0 - q.y)));
		col = mix(col, vec3(0.62, 0.60, 0.55), joint * 0.7);
		cavity += joint * 0.6;
		// Esquinas saltadas: la capa de color de 2 cm deja ver el cemento gris de debajo.
		float edge = max(abs(lp.x), abs(lp.y));
		float chip = smoothstep(0.86, 0.94, edge + 0.12 * fbm(uv * 9.0)) * step(0.55, fbm(uv * 2.3 + inst * 5.0));
		col = mix(col, vec3(0.40, 0.39, 0.37), chip);
		cavity += chip * 0.4;
		// Lados de la losa: cemento prensado, capa de color solo en los 2 cm de arriba.
		if (abs(v_lnrm.y) < 0.5) {
			col = mix(vec3(0.38, 0.37, 0.35), base_color.rgb, step(tile_top_y - 0.02, v_local.y));
		}
		rough = 0.72;
		// Suciedad en el borde, donde roza el marco y se acumula el carbón.
		cavity += smoothstep(0.80, 1.0, edge) * 0.5;
	} else if (surface_kind == 2) {
		// Cajón abierto: cemento crudo oscuro (ms_pit) + angular de hierro oxidado en el borde.
		vec2 lp = abs(v_local.xz);
		float edge = max(lp.x, lp.y);
		float frame = step(tile_size_m * 0.5 - pit_frame_m, edge);
		float coal = fbm(uv * 5.0 + 2.0);
		col = base_color.rgb * mix(0.75, 1.2, coal);
		if (frame > 0.5) {
			float rust = smoothstep(0.35, 0.7, fbm(uv * 6.0) + 0.15);
			col = mix(vec3(0.549, 0.561, 0.576) * 0.55, mix(accent_color.rgb, vec3(0.604, 0.353, 0.180), fine), rust);
			metal = mix(0.5, 0.1, rust);
			rough = mix(0.6, 0.9, rust);
		}
		cavity += smoothstep(0.75, 0.86, edge) * (1.0 - frame) * 0.8;
	} else if (surface_kind == 3) {
		// Pared: azulejo de baño amarillento abajo, ladrillo con salitre arriba.
		vec2 wp = planar(v_world, v_nrm);
		if (v_world.y < wall_tile_top_m) {
			vec2 t = fract(wp / wall_tile_m);
			vec2 id = floor(wp / wall_tile_m);
			float joint = 1.0 - smoothstep(0.012, 0.025, min(min(t.x, 1.0 - t.x), min(t.y, 1.0 - t.y)));
			float tint = hash12(id) * 0.12;
			col = base_color.rgb * (0.92 + tint);
			rough = 0.25 + 0.3 * hash12(id + 3.0); // vidriado: brilla, pero cada pieza distinta
			// Azulejos saltados: yeso a la vista.
			float missing = step(0.93, hash12(id + 11.0));
			float chipped = missing * smoothstep(0.3, 0.6, fbm(wp * 4.0));
			col = mix(col, vec3(0.55, 0.52, 0.47), chipped);
			rough = mix(rough, 0.95, chipped);
			col = mix(col, crack_color.rgb, joint);
			rough = mix(rough, 0.9, joint);
			cavity += joint * 0.5 + chipped * 0.3;
		} else {
			vec2 bsz = vec2(1.6, 0.47);
			vec2 bp = wp / bsz;
			bp.x += 0.5 * mod(floor(bp.y), 2.0);
			vec2 t = fract(bp);
			vec2 id = floor(bp);
			float mortar = 1.0 - smoothstep(0.03, 0.06, min(min(t.x, 1.0 - t.x) * bsz.x, min(t.y, 1.0 - t.y) * bsz.y) * 4.0);
			col = accent_color.rgb * (0.8 + 0.4 * hash12(id));
			float salt = smoothstep(0.55, 0.8, fbm(wp * 0.8 + 3.0));
			col = mix(col, vec3(0.741, 0.714, 0.651), salt * 0.6); // ms_saltpetre
			col = mix(col, vec3(0.30, 0.29, 0.27), mortar);
			rough = 0.9;
			cavity += mortar * 0.6;
			// Escurrimientos: bandas verticales estiradas (ruido 1:25), más densas bajo las juntas altas.
			float st = fbm(vec2(wp.x * 2.2, v_world.y * 0.09) + inst * 3.0);
			float streak = smoothstep(0.58, 0.72, st) * wall_streaks;
			col = mix(col, col * vec3(0.55, 0.60, 0.52), streak * 0.7);   // verdín y agua
			rough = mix(rough, 0.35, streak * 0.6);
			// Cal arrastrada al pie de cada escurrimiento.
			col = mix(col, vec3(0.70, 0.68, 0.62), streak * smoothstep(0.9, 0.0, fract(v_world.y * 0.13)) * 0.25);
		}
		// Salitre en el frente de evaporación (vale para azulejo y ladrillo): franja irregular y blanca.
		float front = saltpetre_line_m + (fbm(wp * vec2(0.35, 0.1) + 7.0) - 0.5) * 1.6;
		float salt_band = (1.0 - smoothstep(0.0, 0.45, abs(v_world.y - front))) * smoothstep(0.35, 0.65, fbm(wp * 3.0 + 1.0));
		col = mix(col, vec3(0.80, 0.78, 0.72), salt_band * 0.55);
		rough = mix(rough, 0.97, salt_band);
	} else if (surface_kind == 4) {
		// Metal pintado gastado: la pintura salta en los bordes y deja ver metal y óxido.
		float chip = smoothstep(0.55, 0.62, fbm(uv * 7.0) + wear_amount * 0.35);
		float rust = smoothstep(0.5, 0.75, fbm(uv * 3.0 + 7.0));
		vec3 paint = base_color.rgb * mix(0.7, 1.05, blotch);
		vec3 bare = mix(accent2_color.rgb, accent_color.rgb, rust);
		col = mix(paint, bare, chip);
		metal = mix(0.0, mix(0.55, 0.12, rust), chip);
		rough = mix(0.72, mix(0.5, 0.92, rust), chip);
		cavity += chip * 0.2;
	} else if (surface_kind == 5) {
		// Tela vieja: trama, decoloración por manchas y mugre en los pliegues bajos.
		vec2 w = uv * 420.0;
		float weave = 0.5 + 0.5 * sin(w.x) * sin(w.y);
		col = base_color.rgb * mix(0.78, 1.08, blotch) * mix(0.96, 1.02, weave);
		col = mix(col, col * vec3(1.08, 1.04, 0.95) + 0.03, smoothstep(0.6, 0.8, fbm(uv * 1.3)) * 0.5); // desteñido
		rough = 0.9;
		height = weave * 0.25 + height * 0.25;
	} else {
		// Hormigón / suelo / techo: mancha, poros y árido.
		col = base_color.rgb * mix(1.0 - blotch_strength, 1.0 + blotch_strength * 0.6, blotch);
		float agg = step(0.82, vnoise(uv * 38.0));
		col = mix(col, col * 1.18, agg * 0.5);
	}

	float tex_ao = 1.0;
	vec3 base_n = NORMAL;
	if (use_textures) {
		vec2 tuv = (tex_object_uv ? v_local.xz : planar(v_world, v_nrm)) / tex_size_m;
		if (tex_object_uv && rotate_per_instance) {
			// Giro de 0/90/180/270° por instancia: con 2 dibujos salen 8 losas distintas.
			int r = int(floor(fract(inst * 13.7) * 4.0));
			if (r == 1) tuv = vec2(-tuv.y, tuv.x);
			else if (r == 2) tuv = -tuv;
			else if (r == 3) tuv = vec2(tuv.y, -tuv.x);
		}
		tuv += 0.5;
		bool vb = use_variant_b && fract(inst * 5.31) < variant_b_ratio;
		vec3 ta = vb ? texture(tex_albedo_b, tuv).rgb : texture(tex_albedo, tuv).rgb;
		vec3 orm = vb ? texture(tex_orm_b, tuv).rgb : texture(tex_orm, tuv).rgb;
		vec3 tn = (vb ? texture(tex_normal_b, tuv).rgb : texture(tex_normal, tuv).rgb) * 2.0 - 1.0;
		// Variación por instancia: ±6 % de valor y un punto de tono (dos losas nunca iguales).
		col = ta * tex_albedo_gain * mix(0.94, 1.06, inst) * mix(vec3(1.0), vec3(1.03, 1.0, 0.96), fract(inst * 7.3));
		rough = orm.g;
		metal = orm.b;
		tex_ao = orm.r;
		// OpenGL: verde = arriba en la imagen = −v (en Godot la v crece hacia abajo).
		tn.y = tex_normal_flip_y ? tn.y : -tn.y;
		tn.xy *= tex_normal_strength;
		// T-574: el mapa va importado como RG (BC5): el azul no existe (llega 0 y daba z = -1, normal hacia dentro y tapa negra). Se reconstruye z.
		tn.z = sqrt(max(1.0 - dot(tn.xy, tn.xy), 0.0001));
		mat3 tbn = cotangent_frame(normalize(NORMAL), VERTEX, tuv);
		base_n = normalize(tbn * tn);
		cavity = 0.0;
		height = 0.5;
		if (use_puddle_mask) {
			float pm = texture(tex_puddle, tuv).r;
			col *= 1.0 - wet_darken * 0.6 * pm;
			rough = mix(rough, wet_roughness, pm);
		}
	}

	// Decals del atlas (humedad, goteos, grietas, plantillas), dispersos por rejilla en coordenadas legibles.
	float decal_wet = 0.0;
	if (use_decals) {
		vec2 dp = planar_readable(v_world, v_nrm) / decal_cell_m;
		vec2 cid = floor(dp);
		vec2 cf = fract(dp);
		float hh = hash12(cid + inst * 3.1 + 0.37);
		if (hh < decal_density) {
			// Elegir celda del atlas entre las permitidas (hasta 12 intentos con hashes distintos).
			int idx = -1;
			for (int k = 0; k < 6; k++) {
				int c = int(floor(hash12(cid * 1.7 + float(k) * 9.13) * 12.0));
				if (((decal_mask >> c) & 1) == 1) { idx = c; break; }
			}
			bool vertical = abs(v_nrm.y) < 0.5;
			if (idx >= 0 && !(idx >= 2 && idx <= 3 && !vertical) && !(idx >= 8 && v_world.y > decal_stencil_max_y)) {
				float sc = mix(decal_scale.x, decal_scale.y, hash12(cid + 5.5));
				vec2 off = (vec2(hash12(cid + 1.1), hash12(cid + 2.2)) - 0.5) * (1.0 - sc);
				vec2 lc = (cf - 0.5 - off) / sc + 0.5;               // 0..1 dentro del decal
				// Goteos: anclados arriba de la casilla para que caigan desde una junta.
				if (lc.x >= 0.0 && lc.x <= 1.0 && lc.y >= 0.0 && lc.y <= 1.0) {
					vec2 auv = (vec2(float(idx % 4), float(idx / 4)) + lc * 0.98 + 0.01) * 0.25;
					vec4 d = textureGrad(decal_atlas, auv, dFdx(dp) / sc * 0.25, dFdy(dp) / sc * 0.25);
					float a = d.a * decal_opacity;
					// Rosa clave (#FF00FF) del fondo del atlas: nunca se pinta.
					a *= 1.0 - smoothstep(0.75, 0.95, min(d.r, d.b) - d.g);
					if (idx <= 3 || idx == 7) {
						// Humedad: oscurece y moja (menos rugosa), no tapa el dibujo de debajo.
						col *= mix(vec3(1.0), d.rgb * 1.6 + 0.25, a);
						decal_wet = max(decal_wet, a * 0.8);
					} else if (idx <= 6) {
						col = mix(col, crack_color.rgb, a);
						cavity += a;
					} else {
						// Plantilla de pintura: se gasta con el mismo ruido que el resto.
						float w = smoothstep(0.3, 0.7, fbm(lc * 9.0 + cid));
						col = mix(col, d.rgb * 0.85, a * mix(1.0, 0.35, w));
						rough = mix(rough, 0.6, a);
					}
				}
			}
		}
	}

	// Grietas (no en tela ni en metal).
	if (surface_kind <= 3) {
		float cr = crack(uv * 0.7 + inst * 13.0, 0.012) * step(1.0 - crack_amount, fbm(uv * 0.35 + 1.3));
		col = mix(col, crack_color.rgb, cr * 0.85);
		cavity += cr;
	}

	// Suciedad por altura (mundo) y por cavidad.
	float h = clamp(1.0 - v_world.y / max(grime_height_m, 0.01), 0.0, 1.0);
	float g = grime_amount * (0.35 * blotch + 0.65 * h * h) + cavity * 0.6;
	col = mix(col, col * grime_color.rgb * 2.2, clamp(g, 0.0, 1.0) * 0.8);

	// Humedad: charcos en horizontales, humedad que sube en verticales.
	float up = clamp(v_nrm.y, 0.0, 1.0);
	float wet_h = up > 0.7 ? smoothstep(0.62 - wet_amount * 0.4, 0.66 - wet_amount * 0.4, fbm(uv * 0.45 + 21.0))
			: wet_amount * smoothstep(0.2, 0.0, (v_world.y - grime_height_m * 1.6) * 0.5 + (fbm(uv * 0.9) - 0.5));
	wet_h = clamp(max(wet_h, decal_wet), 0.0, 1.0);
	col *= 1.0 - wet_darken * wet_h;

	// Rugosidad: variación obligatoria + agua.
	rough = clamp(rough + (fine - 0.5) * 2.0 * roughness_variation + cavity * 0.1, 0.12, 1.0);
	rough = mix(rough, wet_roughness, wet_h);

	// Micro-relieve: bump de derivadas (Mikkelsen). El agua lo aplana.
	float hb = (height + cavity * 0.6) * (1.0 - wet_h * 0.9);
	vec3 dpdx = dFdx(VERTEX);
	vec3 dpdy = dFdy(VERTEX);
	vec3 r1 = cross(dpdy, base_n);
	vec3 r2 = cross(base_n, dpdx);
	float det = dot(dpdx, r1);
	vec3 grad = sign(det) * (dFdx(hb) * r1 + dFdy(hb) * r2);
	// El agua también aplana el mapa de normales (el charco es un espejo).
	base_n = normalize(mix(base_n, NORMAL, wet_h * 0.8));
	NORMAL = normalize(abs(det) * base_n - grad * bump_strength * 0.05 / max(abs(det), 1e-6) * abs(det));

	ALBEDO = clamp(col, vec3(0.012), vec3(0.94));
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = 0.3; // T-146: 0.5 -> 0.3, menos brillo plastico
	AO = clamp((1.0 - cavity * 0.6) * tex_ao, 0.2, 1.0);
	AO_LIGHT_AFFECT = 0.25;
}
