// dy_fur_shell_v2 — T-626.2 (Miriam): pelo de Tento bajo el foco duro de dark_room (T-624.4).
// Nota del CEO: «mucho más oscuro su pelaje y que se note más que tiene pelo». Sobre la v1 añade:
//  · fur_darkness: pelaje casi negro (albedo, piso de puntas y raíz ocluida).
//  · Brillo rasante Kajiya-Kay en las puntas con las luces con posición (el FocusCone): la hebra se lee por su
//    especular de fibra, no por aclarar el albedo (Scheuermann 2004, ver T-626.2-referencias.md).
//  · strand_value_variation: cada hebra con su propio valor; el foco dibuja hebras sueltas, no un fieltro.
//  · stiffness, wind_* e inertia_offset: peso de la punta, brisa lenta e inercia que escribe LookdevTento.
//  · use_density_map/use_flow_map: ranuras independientes; sin mapa, ruido procedural.
// --- Base v1 ---
// dy_fur_shell — pelo por capas (shell fur) del estudio (guía §A6). Autora: Ximena Rauch, T-037.A5.
// Prueba técnica sobre la malla actual de Tento v2; se rehace con mapas de densidad/largo/flujo
// cuando llegue Tento v3. Cada capa es una copia de la malla con piel (comparte esqueleto) y este
// material con shell_t distinto; la capa 0 es la «piel» opaca bajo el pelo.
// Porqué físico: la raíz está más oscura porque el pelo de alrededor la tapa (oclusión por capa);
// la punta es más clara porque el pelo de topo tiene punta clara (ms_fur_tip) y recibe más luz.
// El pelo se rompe en mechones (clumping) donde hay tierra: gradiente desde el suelo.
shader_type spatial;
// T-037.11: alpha to coverage con el MSAA 2× del proyecto en vez de discard binario: la hebra tiene borde
// suave de un píxel y, cuando es más fina que un píxel, se convierte en cobertura media (menos grano).
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert_wrap, specular_schlick_ggx, alpha_to_coverage;

// Altura normalizada de esta capa (0 = piel, 1 = punta). T-037.7: es instance uniform para que todas las
// capas compartan UN material (sin cambio de estado entre capas); la pone el script con
// set_instance_shader_parameter. Con 64 capas eran 128 ShaderMaterial distintos.
instance uniform float shell_t : hint_range(0.0, 1.0) = 0.0;
// Largo del pelo en metros (topo: terciopelo corto; exagerado para leerse a 2,6 m).
uniform float fur_length : hint_range(0.0, 0.08) = 0.022;
// Hebras por unidad de UV (más = pelo más fino).
uniform float density : hint_range(20.0, 3000.0) = 1100.0;
// Grosor de la hebra en la raíz (fracción de la celda).
uniform float strand_thickness : hint_range(0.1, 1.0) = 0.9;
// Escala de los mechones apelmazados (celdas de UV).
uniform float clump_scale : hint_range(1.0, 200.0) = 38.0;
// Fuerza del apelmazado (agrupa las hebras hacia el centro del mechón).
uniform float clump_strength : hint_range(0.0, 1.0) = 0.45;
// Caída por gravedad de la punta (m).
uniform float droop : hint_range(0.0, 0.03) = 0.006;
// Color de raíz (ms_fur #2B2528 oscurecido).
uniform vec4 root_color : source_color = vec4(0.10, 0.085, 0.09, 1.0);
// Color de cuerpo del pelo (ms_fur #2B2528).
uniform vec4 fur_color : source_color = vec4(0.169, 0.145, 0.157, 1.0);
// Color de punta (ms_fur_tip #6A5F5C).
uniform vec4 tip_color : source_color = vec4(0.30, 0.27, 0.26, 1.0);
// Color de la tierra seca que apelmaza el pelo bajo (dy_grime aclarado).
uniform vec4 dirt_color : source_color = vec4(0.30, 0.25, 0.19, 1.0);
// Altura (m, objeto) por debajo de la cual hay tierra en el pelo (guía: hasta 0,5 m).
uniform float dirt_height_m : hint_range(0.0, 1.5) = 0.55;
// T-037.7 imperfección: claros de densidad (pelo ralo, calvas de roce). 0 = manto uniforme de peluche.
uniform float sparse_amount : hint_range(0.0, 1.0) = 0.35;
// Escala de los claros (celdas de UV; más bajo = manchas más grandes).
uniform float sparse_scale : hint_range(1.0, 60.0) = 9.0;
// T-037.7 imperfección: polvo seco posado en las puntas (motas claras, mates).
uniform float dust_amount : hint_range(0.0, 1.0) = 0.3;
// Color del polvo (gris de cemento del sótano).
uniform vec4 dust_color : source_color = vec4(0.42, 0.40, 0.37, 1.0);
// Brillo de borde (sheen de terciopelo).
uniform float sheen : hint_range(0.0, 1.0) = 0.3;
// Translucidez del pelo a contraluz (antes BACKLIGHT fijo; ahora lo usa light()).
uniform vec3 backlight_color : source_color = vec3(0.06, 0.04, 0.035);
// Especular dieléctrico del pelo (0,5 = f0 de 4 %; 0,35 = queratina mate).
uniform float fur_specular : hint_range(0.0, 1.0) = 0.35;

// T-064f: rompe el moiré de la rejilla. Ángulo de giro de la rejilla de hebras (rad) y desplazamiento aleatorio
// de cada hebra dentro de su celda (fracción de celda; 0 = rejilla regular, la que hacía el rayado diagonal).
uniform float grid_rotation : hint_range(0.0, 1.5708) = 0.52;
uniform float strand_jitter : hint_range(0.0, 0.4) = 0.12;

// --- T-037.22 (GDD D1.1): borde ancho del contraluz T1, solo del lado de su fuente ---
// Dirección HACIA la luz T1 en mundo (basis.z de T1_HeroRim). La escribe LookdevTento cada frame.
// Vector cero = sin banda (material fuera de Tento o trucos apagados).
uniform vec3 rim_light_dir = vec3(0.0);
// Ancho máximo de la banda, en píxeles a 1080p (D1.1: ≤ 6 px). Escala con la altura del viewport.
uniform float rim_band_px : hint_range(0.0, 6.0) = 5.0;
// Ancho angular de la banda (umbral de N·V): el Fresnel ancho. Más alto = banda más gruesa a distancia.
uniform float rim_band_width : hint_range(0.05, 0.8) = 0.4;
// N·V que tiene la silueta real con normales interpoladas (no llega a 0); el límite en px cuenta desde aquí.
uniform float rim_band_edge_ndv : hint_range(0.0, 0.3) = 0.08;
// Fuerza de la banda respecto a la energía de T1 (brillo de las fibras a ras, no difuso: no lo apaga el albedo oscuro).
// T-037.22 fase 2: medido a 1080p, Tento a 4 m en planta de la bombilla (en reposo) y la cámara de juego asentada
// a 3,4 m: con T1 = 0,27 hace falta 2,2 para un borde +21 % sobre el suelo contiguo. Rango ampliado a 4.
uniform float rim_band_strength : hint_range(0.0, 4.0) = 2.2;
// Suavidad del corte de lado: la banda solo existe donde N·L > 0 (cara que mira a L4/L2).
uniform float rim_side_softness : hint_range(0.01, 0.6) = 0.3;

// --- T-050c: mapas horneados del groom (fur_bake). Apagado = pelo procedural de siempre (Tento v2). ---
// Interruptor maestro: con false no se lee ningún mapa y el resultado es idéntico al de antes.
uniform bool use_baked_maps = false;
// Flujo del groom (DATO, lineal): RG = dirección en espacio tangente (0,5 neutro; rg*2-1),
// B = apelmazado local, A = largo normalizado. Sin mipmaps en la lectura: promediar vectores los aplana.
uniform sampler2D fur_flow : hint_default_black, filter_linear_mipmap, repeat_disable;
// Densidad del groom (DATO, lineal): R = densidad (p99 = 1; fracción de hebras que existen), G = ID de mechón.
uniform sampler2D fur_density : hint_default_white, filter_linear_mipmap, repeat_disable;
// Color de punta horneado (COLOR, sRGB): sustituye a tip_color donde está el mapa.
uniform sampler2D fur_tip : source_color, hint_default_white, filter_linear_mipmap, repeat_disable;
// Cuánto se peina la punta a lo largo del flujo, en fracción de fur_length (0 = hebras rectas a la normal).
uniform float flow_bend : hint_range(0.0, 1.5) = 0.6;
// Signo de la bitangente al decodificar G. -1 = convención fur_test (V de Blender = -UV.y de Godot,
// dir = TANGENT*f.x - BINORMAL*f.y). Si el pelo se peina a contrapelo, ponlo a +1.
uniform float flow_binormal_sign : hint_range(-1.0, 1.0, 2.0) = -1.0;
// Vista de depuración: 0 = normal, 1 = flujo como color (R = f.x, G = f.y), 2 = densidad/mechón, 3 = largo/apelmazado.
uniform int baked_debug : hint_range(0, 3) = 0;

// --- T-079g: piel v3.1d de Bruno en la capa 0 y donde el pelo es ralo (hocico, palmas, pierna) ---
// Tento_game es una sola superficie: sin esto el hocico y las palmas salían con el color de raíz del pelo.
// Interruptor: false = capa 0 procedural de siempre.
uniform bool use_skin_maps = false;
// Albedo de la piel (COLOR, sRGB) horneado por Bruno.
uniform sampler2D skin_albedo : source_color, hint_default_white, filter_linear_mipmap, repeat_disable;
// ORM (DATO): R = AO horneado, G = rugosidad, B = metal (0).
uniform sampler2D skin_orm : hint_default_white, filter_linear_mipmap, repeat_disable;
// Normal de la piel (tangente, OpenGL Y+). Solo se aplica en la capa 0.
uniform sampler2D skin_normal : hint_normal, filter_linear_mipmap, repeat_disable;
// Densidad horneada (R) por debajo de la cual la capa 0 es piel desnuda; por encima, raíz oscura bajo el pelo.
uniform float skin_bare_density : hint_range(0.0, 1.0) = 0.35;
// Cuánto de la piel se ve bajo el pelo denso (0 = raíz plana; la piel tiñe la raíz).
uniform float skin_under_fur : hint_range(0.0, 1.0) = 0.35;
// Fuerza del relieve de la piel en la capa 0.
uniform float skin_normal_depth : hint_range(0.0, 2.0) = 1.0;

// --- T-079g (revisión T-079e de Carla): variación macro del manto. El topo real no es un bloque: el pelo se
// abre en mechones y se aclara donde roza (lomo, hombros) y se oscurece en los pliegues. ---
// Variación de valor por zona (ruido de baja frecuencia en UV), ± fracción. Carla: ±15 %.
uniform float macro_value_amount : hint_range(0.0, 0.4) = 0.15;
// Escala de las zonas (celdas de UV; más bajo = manchas más grandes).
uniform float macro_scale : hint_range(1.0, 20.0) = 4.0;
// Variación de valor por mechón (ID horneado o rejilla), ± fracción.
uniform float clump_value_amount : hint_range(0.0, 0.4) = 0.12;
// Cuánto sigue el manto al valor de la piel de Bruno (pigmento: el pelo nace más claro donde la piel es clara).
uniform float macro_from_skin : hint_range(0.0, 1.0) = 0.5;
// Variación de rugosidad (± absoluto) por zona y mechón: el pelo grasiento brilla, el polvoriento no.
uniform float rough_variation : hint_range(0.0, 0.4) = 0.18;
// Contraluz T1 sobre lomo y hombros (no solo el contorno): las puntas de arriba que miran a L4 lo cogen.
// Fracción de la energía de T1 (se apaga con T1: L-085).
uniform float rim_dorsal_strength : hint_range(0.0, 8.0) = 5.0;
// Desde qué inclinación cuenta como lomo (dot(normal, arriba) mundo): .x empieza, .y pleno.
// Medido T-079g a cámara de juego: con (0,05; 0,6) el lomo encorvado no llegaba; (−0,3; 0,4) cubre lomo y hombros.
uniform vec2 rim_dorsal_range = vec2(-0.3, 0.4);

// --- T-079s (T-081): legibilidad del pelo negro sin luz inventada ---
// Sheen de terciopelo con las luces reales con posición (L1 bombilla, L2 foco): solo del lado que mira a la fuente
// (N·L), así el borde aparece del lado de la bombilla y desaparece donde no hay motivo. Multiplica a sheen.
// Las direccionales (trucos T1/T3/T2) siguen con el sheen de siempre. Con la luz apagada vale 0 (L-085).
// Medido T-079s a cámara de juego: 3 no se ve (la bombilla queda a ~11 m y por delante); 12–14 da volumen a la
// coronilla y al lomo alto sin pintar la espalda que mira a cámara (allí no llega L1).
uniform float key_sheen_boost : hint_range(0.0, 20.0) = 12.0;
// Desde qué N·L nace el sheen de la clave (.x) y dónde es pleno (.y). Negativo = envuelve un poco la sombra.
uniform vec2 key_sheen_side = vec2(-0.15, 0.45);
// Piso de albedo lineal en las puntas: el pelo de topo no es negro puro (≈0,06–0,08). Es material, no luz:
// sin luz sigue negro. Se aplica según la altura en la hebra (k), la raíz conserva su oclusión.
uniform float albedo_floor : hint_range(0.0, 0.12) = 0.07;

// --- T-083a: relleno de rebote de sala sobre el lomo (lectura de forma sin aclarar el pelo) ---
// Porqué físico: la sala entera es una caja con una bombilla cálida y niebla: la espalda que da a cámara está en la
// sombra de su propio cuerpo para L1/L2 (ATTENUATION = 0, medido: ni piso de albedo ni sheen la tocan), pero recibe luz
// rebotada del techo, las paredes y el suelo. Eso no es una luz: es irradiancia difusa baja que, multiplicada por el
// albedo del pelo, deja ver los mechones y la curva del lomo. Va ligado a ALBEDO (el pelo oscuro sigue oscuro).
// Irradiancia del rebote (lineal, antes de ×albedo/π implícito). 0 = apagado. Con albedo ≈ 0,1 da ≈ 0,02–0,04 de luminancia.
uniform float bounce_energy : hint_range(0.0, 3.0) = 2.6;
// Tinte del rebote: ámbar de la bombilla rebajado por la niebla y las paredes de azulejo sucio.
uniform vec3 bounce_color : source_color = vec3(1.0, 0.78, 0.55);
// Cuánta luz rebota desde abajo (suelo oscuro) respecto a la de arriba (techo y bombilla): 0 = solo arriba.
uniform float bounce_from_below : hint_range(0.0, 1.0) = 0.25;
// Cuánto del rebote es de borde (Fresnel de terciopelo) y cuánto cubre la cara plana. 1 = solo contorno.
uniform float bounce_edge_bias : hint_range(0.0, 1.0) = 0.2;
// Exponente del borde de terciopelo (más alto = más fino).
uniform float bounce_edge_power : hint_range(0.5, 6.0) = 2.0;

// --- T-626.2: pelaje oscuro y legible bajo el foco duro ---
// Oscuridad del pelaje: 0 = color de la v1, 1 = casi negro. Baja el albedo, el piso de las puntas y aprieta la raíz.
uniform float fur_darkness : hint_range(0.0, 1.0) = 0.6;
// Variación de valor por hebra (± fracción). Sin luz no se ve; con el foco rasante separa las hebras.
uniform float strand_value_variation : hint_range(0.0, 0.8) = 0.45;
// Brillo rasante de fibra (Kajiya-Kay) con las luces con posición. Fracción de la energía de la luz.
uniform float graze_strength : hint_range(0.0, 3.0) = 0.9;
// Exponente del lóbulo primario (más alto = brillo más fino y de puntas).
uniform float graze_exponent : hint_range(4.0, 200.0) = 48.0;
// Lóbulo secundario: más ancho, teñido por el pelo y desplazado hacia la raíz (Marschner TRT aproximado).
uniform float graze_secondary : hint_range(0.0, 1.0) = 0.35;
// Desplazamiento de la tangente de cada lóbulo (primario, secundario) a lo largo de la normal.
uniform vec2 graze_shift = vec2(-0.08, 0.12);
// Color del brillo primario (fibra de queratina: casi blanco, un poco frío respecto al ámbar del foco).
uniform vec3 graze_tint : source_color = vec3(0.92, 0.95, 1.0);
// --- Movimiento ---
// Rigidez: 0 = la punta cae y se mueve libre; 1 = pelo de cepillo (droop, viento e inercia anulados).
uniform float stiffness : hint_range(0.0, 1.0) = 0.55;
// Amplitud de la brisa en metros en la punta (corriente de aire del sótano; 0 = quieto).
uniform float wind_strength : hint_range(0.0, 0.01) = 0.0012;
// Velocidad de la brisa (Hz aproximados).
uniform float wind_speed : hint_range(0.0, 4.0) = 0.6;
// Dirección de la brisa en mundo.
uniform vec3 wind_direction = vec3(1.0, 0.0, 0.3);
// Desplazamiento de inercia de la punta en mundo (m). Lo escribe LookdevTento según la velocidad del cuerpo.
uniform vec3 inertia_offset = vec3(0.0);
// --- Ranuras de mapa (independientes del horneado de Bruno) ---
// Densidad en R (0 = calva, 1 = pleno). Sin mapa: ruido procedural de claros.
uniform bool use_density_map = false;
uniform sampler2D density_map : hint_default_white, filter_linear_mipmap, repeat_disable;
// Dirección en RG (tangente, 0,5 neutro). Sin mapa: peinado procedural hacia atrás por ruido lento.
uniform bool use_flow_map = false;
uniform sampler2D flow_map : hint_default_black, filter_linear_mipmap, repeat_disable;
// Peinado procedural cuando no hay mapa de flujo ni horneado (fracción de fur_length).
uniform float procedural_flow : hint_range(0.0, 1.0) = 0.35;

varying float v_y;
// T-626.2: tangente de la hebra en vista (raíz → punta) y valor aleatorio de la hebra.
varying vec3 v_hair_dir;
varying float v_strand_v;
// De fragment() a light().
varying float v_k;
varying float v_rim_band;
varying flat vec3 v_rim_dir;
// Signo del flujo decodificado (T-050c), para la vista de depuración.
varying vec2 v_flow;
// T-079g: arriba del mundo en espacio de vista (para el rim dorsal en light()).
// T-079s (revisión T-078g de Junior): v_up_view, v_rim_dir y el giro de la rejilla son iguales en toda la malla;
// se calculan una vez por vértice en vez de por fragmento × 64 capas.
varying flat vec3 v_up_view;
varying flat vec2 v_grid_cs;
// T-079s: ruidos de baja frecuencia (claros y macro) por vértice: solo dependen de la UV y su escala es mucho mayor
// que la separación de vértices (11,5k en Tento_game). Antes, 4 vnoise = 16 hashes por fragmento y capa.
varying vec2 v_noise;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

// Ruido de valor suave (para los claros: manchas orgánicas, no celdas).
float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x),
		mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	v_y = VERTEX.y;
	v_grid_cs = vec2(cos(grid_rotation), sin(grid_rotation));
	v_up_view = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	v_rim_dir = length(rim_light_dir) > 0.0 ? normalize((VIEW_MATRIX * vec4(rim_light_dir, 0.0)).xyz) : vec3(0.0);
	// x = suma cruda de los claros (antes del smoothstep), y = zonas macro.
	v_noise = vec2(vnoise(UV * sparse_scale) + 0.3 * vnoise(UV * sparse_scale * 3.7),
		vnoise(UV * macro_scale) * 0.65 + vnoise(UV * macro_scale * 2.3 + 17.0) * 0.35);
	float t = shell_t;
	float t2 = t * t;
	float loose = 1.0 - stiffness;
	VERTEX += NORMAL * fur_length * t;
	VERTEX.y -= droop * loose * t2;
	v_flow = vec2(0.0);
	vec3 comb = vec3(0.0);
	if (use_baked_maps || use_flow_map) {
		// Peinado: la capa se desplaza en el plano tangente con curva t² (la raíz no se mueve, la punta sí).
		// LOD 0: el flujo es un vector; sus mipmaps lo acercan a 0,5 y el pelo se «despeina» de lejos.
		vec2 f = (use_flow_map ? textureLod(flow_map, UV, 0.0).rg : textureLod(fur_flow, UV, 0.0).rg) * 2.0 - 1.0;
		v_flow = f;
		comb = (TANGENT * f.x + flow_binormal_sign * BINORMAL * f.y) * flow_bend;
	} else {
		// Sin mapa: peinado lento por ruido (remolinos grandes), siempre algo hacia -BINORMAL (de la cabeza a la cola).
		vec2 f = vec2(v_noise.y - 0.5, -0.6 + (v_noise.x - 0.6) * 0.8);
		comb = (TANGENT * f.x + BINORMAL * f.y) * procedural_flow;
	}
	VERTEX += comb * fur_length * t2;
	// Brisa + inercia: en mundo, pasadas a objeto. Fase por zona de UV para que el manto no ondee en bloque.
	mat3 w2o = inverse(mat3(MODEL_MATRIX));
	float ph = TIME * wind_speed * 6.2832 + v_noise.y * 9.0 + UV.x * 23.0;
	float gust = sin(ph) * 0.6 + sin(ph * 2.31 + 1.7) * 0.4;
	vec3 wdir = length(wind_direction) > 0.0 ? normalize(wind_direction) : vec3(0.0);
	VERTEX += w2o * (wdir * wind_strength * gust + inertia_offset) * loose * t2;
	// Tangente de la hebra: derivada de la posición respecto a t (normal + peinado·2t), en vista.
	vec3 hair_obj = NORMAL * fur_length + comb * fur_length * 2.0 * max(t, 0.35);
	v_hair_dir = normalize((MODELVIEW_MATRIX * vec4(hair_obj, 0.0)).xyz);
}

void fragment() {
	float t = shell_t;
	// Rejilla girada (evita que las filas de hebras sigan los ejes de la UV) y con jitter por celda.
	float rc = v_grid_cs.x;
	float rs = v_grid_cs.y;
	mat2 grid_rot = mat2(vec2(rc, rs), vec2(-rs, rc));
	vec2 g = grid_rot * (UV * density);
	vec2 id = floor(g);
	vec2 f = fract(g) - 0.5;
	float rnd = hash12(id);
	f -= (vec2(hash12(id + 61.0), hash12(id + 83.0)) - 0.5) * 2.0 * strand_jitter;
	// Mechón: las hebras se inclinan hacia el centro de su mechón al subir.
	vec2 cg = UV * clump_scale;
	vec2 cc = (floor(cg) + 0.5) / clump_scale;
	vec2 to_c = grid_rot * ((cc - UV) * density);
	float dirt = clamp(1.0 - v_y / max(dirt_height_m, 0.01), 0.0, 1.0);
	// Mapas horneados (neutros si están apagados): largo, apelmazado, densidad e ID de mechón.
	vec4 flow_s = vec4(0.5, 0.5, 0.0, 1.0);
	vec2 dens_s = vec2(1.0, 0.0);
	vec2 clump_id = floor(cg);
	if (use_baked_maps) {
		flow_s = textureLod(fur_flow, UV, 0.0);
		dens_s = texture(fur_density, UV).rg;
		// El ID horneado manda sobre la rejilla: el color y el largo varían por mechón real del groom.
		clump_id = vec2(floor(dens_s.g * 255.0 + 0.5), 7.0);
	}
	// Apelmazado: el horneado sustituye al suelo procedural; la tierra sigue apelmazando por debajo.
	float clump_src = use_baked_maps ? max(flow_s.b, dirt) : dirt;
	float clump = clump_strength * (0.4 + 0.6 * clump_src);
	f -= to_c * clump * t * 0.15;
	float len = mix(0.55, 1.0, rnd) * mix(1.0, 0.7, dirt * hash12(clump_id));
	// Largo horneado (A): 0 = calva del groom, 1 = largo completo de fur_length.
	len *= flow_s.a;
	// Ranura de densidad propia (T-626.2): manda sobre la horneada si está enchufada.
	if (use_density_map) {
		dens_s.r = texture(density_map, UV).r;
	}
	// Densidad horneada (R): fracción de hebras que existen en esta zona.
	if ((use_baked_maps || use_density_map) && t > 0.0 && hash12(id + 29.0) > dens_s.r) {
		discard;
	}
	// Claros: donde el ruido baja, el pelo es más corto y hay hebras que faltan (roce, muda).
	float thin_area = smoothstep(0.62, 0.25, v_noise.x);
	len *= 1.0 - sparse_amount * 0.6 * thin_area;
	if (t > 0.0 && hash12(id + 17.0) < sparse_amount * thin_area * 0.7) {
		discard;
	}
	float cover = 1.0;
	if (t > 0.0) {
		float r = strand_thickness * 0.5 * (1.0 - t / len);
		if (t > len) {
			discard;
		}
		float d = length(f);
		float px = max(fwidth(d), 1e-4);
		cover = clamp((r - d) / px + 0.5, 0.0, 1.0);
		// Hebra por debajo de ~1,5 px: cobertura media del disco (π r²) en vez de acertar o fallar.
		float sub = smoothstep(0.35, 0.8, fwidth(g.x));
		cover = mix(cover, clamp(3.14159 * r * r * 1.6, 0.0, 1.0), sub);
	}
	float k = t / max(len, 0.001);
	vec3 col = mix(root_color.rgb, fur_color.rgb, smoothstep(0.0, 0.5, k));
	vec3 tip = use_baked_maps ? texture(fur_tip, UV).rgb : tip_color.rgb;
	col = mix(col, tip, smoothstep(0.55, 1.0, k));
	col = mix(col, dirt_color.rgb, dirt * 0.55 * smoothstep(0.3, 0.9, hash12(clump_id + 3.0)));
	// Polvo: solo en las puntas de algunas hebras, más arriba que abajo (el polvo cae desde el techo).
	float dust = dust_amount * step(0.72, hash12(id + 5.0)) * smoothstep(0.6, 0.95, k) * (0.5 + 0.5 * (1.0 - dirt));
	col = mix(col, dust_color.rgb, dust);
	// T-079g: variación macro. Zonas de baja frecuencia + mechón + pigmento de la piel de Bruno.
	float mz = v_noise.y;
	vec3 skin_c = vec3(0.0);
	vec3 skin_orm_s = vec3(1.0, 0.8, 0.0);
	if (use_skin_maps) {
		skin_c = texture(skin_albedo, UV).rgb;
		skin_orm_s = texture(skin_orm, UV).rgb;
		// Luminancia de la piel centrada en su media aproximada (0,08 lineal): más clara = pelo más claro.
		float sl = clamp(dot(skin_c, vec3(0.2126, 0.7152, 0.0722)) / 0.16, 0.0, 1.0);
		mz = mix(mz, sl, macro_from_skin);
	}
	float clump_v = hash12(clump_id + 41.0) * 2.0 - 1.0;
	float macro = 1.0 + macro_value_amount * (mz * 2.0 - 1.0) + clump_value_amount * clump_v * smoothstep(0.2, 0.8, k);
	col *= macro;
	// T-626.2: valor propio de cada hebra (solo hacia la punta, la raíz es sombra).
	float sv = hash12(id + 97.0) * 2.0 - 1.0;
	v_strand_v = sv;
	col *= 1.0 + strand_value_variation * sv * smoothstep(0.3, 0.9, k);
	// Oclusión por capa; con fur_darkness la raíz se cierra más (las shells no tienen autosombra: Kloetzli/Olano).
	ALBEDO = col * mix(mix(0.45, 0.18, fur_darkness), 1.0, k * k);
	// T-079s (T-081): piso de valor en la mitad exterior de la hebra (conserva el tinte del color).
	float alb_l = max(dot(ALBEDO, vec3(0.2126, 0.7152, 0.0722)), 1e-4);
	float floor_w = smoothstep(0.35, 0.85, k);
	ALBEDO *= mix(1.0, max(alb_l, albedo_floor * (1.0 - 0.6 * fur_darkness)) / alb_l, floor_w);
	// T-626.2: pelaje mucho más oscuro (el foco lo lee por el brillo de fibra, no por el albedo).
	ALBEDO *= 1.0 - 0.7 * fur_darkness;
	float rough_off = rough_variation * ((mz - 0.5) * 1.2 + clump_v * 0.4);
	float skin_w = 0.0;
	NORMAL_MAP = vec3(0.5, 0.5, 1.0);
	NORMAL_MAP_DEPTH = 0.0;
	if (use_skin_maps && t <= 0.0) {
		// Capa 0: piel desnuda donde el groom es ralo; bajo el pelo denso, raíz teñida por la piel.
		skin_w = use_baked_maps ? 1.0 - smoothstep(skin_bare_density * 0.5, skin_bare_density, dens_s.r) : 0.0;
		vec3 under = mix(ALBEDO, ALBEDO * skin_c / max(dot(skin_c, vec3(0.333)), 0.02) * 0.5 + skin_c * 0.5, skin_under_fur);
		ALBEDO = mix(under, skin_c, skin_w);
		NORMAL_MAP = texture(skin_normal, UV).rgb;
		NORMAL_MAP_DEPTH = skin_normal_depth;
		AO = skin_orm_s.r;
		AO_LIGHT_AFFECT = 0.0;
	}
	if (use_baked_maps && baked_debug > 0) {
		// Depuración del horneado: sin oclusión ni polvo, para comparar con tento_sheet.png.
		ALBEDO = baked_debug == 1 ? vec3(v_flow * 0.5 + 0.5, 0.0)
			: baked_debug == 2 ? vec3(dens_s.r, dens_s.g, 0.0)
			: vec3(flow_s.a, flow_s.b, 0.0);
	}
	ROUGHNESS = clamp(mix(mix(0.85, 0.6, k), 0.95, dust) + rough_off, 0.3, 1.0);
	if (skin_w > 0.0) {
		ROUGHNESS = mix(ROUGHNESS, skin_orm_s.g, skin_w);
	}
	SPECULAR = 0.35;
	ALPHA = cover;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	v_k = k;
	// Banda del contraluz T1: Fresnel ancho (umbral angular) recortado a ≤ rim_band_px píxeles desde la
	// silueta. fwidth(ndv) = cuánto cambia N·V por píxel, así que (ndv − borde) / fwidth ≈ píxeles a la silueta.
	float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float px_per_ndv = 1.0 / max(fwidth(ndv), 1e-5);
	float band_px = rim_band_px * VIEWPORT_SIZE.y / 1080.0;
	float px_from_edge = max(ndv - rim_band_edge_ndv, 0.0) * px_per_ndv;
	float fres = 1.0 - smoothstep(rim_band_width * 0.5, rim_band_width, ndv);
	float px_lim = 1.0 - smoothstep(band_px * 0.5, band_px, px_from_edge);
	v_rim_band = fres * px_lim;
	// T-083a: rebote de sala. Solo con los trucos de Tento encendidos (rim_light_dir distinto de 0): en el fogonazo, el
	// corte a negro y fuera de Tento se apaga solo (L-085). Va por las puntas (k): la raíz conserva su oclusión.
	float on = length(v_rim_dir) > 0.0 ? 1.0 : 0.0;
	float up = dot(NORMAL, v_up_view);
	float hemi = mix(bounce_from_below, 1.0, smoothstep(-0.6, 0.7, up));
	float velvet = pow(1.0 - ndv, bounce_edge_power);
	float shape = mix(1.0, velvet, bounce_edge_bias);
	EMISSION = ALBEDO * bounce_color * bounce_energy * hemi * shape * mix(0.4, 1.0, smoothstep(0.1, 0.7, k)) * on;
}

// light() propio (T-037.22): reproduce lo que hacían diffuse_lambert_wrap + schlick_ggx + RIM + BACKLIGHT
// para todas las luces, y añade la banda ancha SOLO en la pasada de T1 (direccional alineada con
// rim_light_dir). Así la banda no aparece con L1, L2 ni ninguna otra luz, y no toca nada fuera de Tento
// (T1 ya va solo en la capa 4).
void light() {
	float ndl_raw = dot(NORMAL, LIGHT);
	float ndl = clamp(ndl_raw, 0.0, 1.0);
	float ndv = clamp(dot(NORMAL, VIEW), 1e-4, 1.0);
	float r = ROUGHNESS;
	// Lambert con envoltura que conserva energía (la misma de Godot).
	float op = 1.0 + r;
	float wrap_nl = max(0.0, (ndl_raw + r) / (op * op)) / PI;
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * wrap_nl;
	// Translucidez: lo que no recibe luz directa deja pasar un poco por las puntas.
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * max(vec3(1.0 / PI) - vec3(wrap_nl), vec3(0.0)) * backlight_color * v_k;
	// Sheen de terciopelo (equivalente a RIM = sheen·k, RIM_TINT = 0,5).
	float rim_pow = pow(max(1e-4, 1.0 - ndv), max(0.0, (1.0 - r) * 16.0));
	// T-079s (T-081): con luces con posición (bombilla, foco) el sheen solo nace del lado de la fuente.
	float sheen_k = sheen;
	if (!LIGHT_IS_DIRECTIONAL) {
		sheen_k *= key_sheen_boost * smoothstep(key_sheen_side.x, key_sheen_side.y, ndl_raw);
	}
	DIFFUSE_LIGHT += rim_pow * sheen_k * v_k * mix(vec3(1.0), ALBEDO, 0.5) * LIGHT_COLOR * ATTENUATION;
	// GGX + Schlick (dieléctrico).
	vec3 h = normalize(VIEW + LIGHT);
	float ndh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float ldh = clamp(dot(LIGHT, h), 0.0, 1.0);
	float a = r * r;
	float a2 = a * a;
	float dd = ndh * ndh * (a2 - 1.0) + 1.0;
	float D = a2 / (PI * dd * dd);
	float gv = ndl * sqrt(ndv * ndv * (1.0 - a2) + a2);
	float gl = ndv * sqrt(ndl * ndl * (1.0 - a2) + a2);
	float G = 0.5 / max(gv + gl, 1e-5);
	float f0 = 0.16 * fur_specular * fur_specular;
	float F = f0 + (1.0 - f0) * pow(1.0 - ldh, 5.0);
	SPECULAR_LIGHT += ndl * D * G * F * LIGHT_COLOR * ATTENUATION * SPECULAR_AMOUNT;
	// T-626.2: brillo rasante de fibra (Kajiya-Kay, dos lóbulos de Scheuermann) solo con luces con posición (el foco).
	// sin(T,H) es máximo cuando la luz pasa rasante a la hebra: el foco cenital dibuja las puntas del lomo y los
	// hombros y deja el resto en negro. Solo en la mitad exterior de la hebra (v_k²) y del lado de la fuente.
	if (!LIGHT_IS_DIRECTIONAL && graze_strength > 0.0) {
		float side_g = smoothstep(-0.25, 0.35, ndl_raw);
		vec3 t1 = normalize(v_hair_dir + NORMAL * graze_shift.x);
		vec3 t2 = normalize(v_hair_dir + NORMAL * graze_shift.y);
		float th1 = dot(t1, h);
		float th2 = dot(t2, h);
		float s1 = pow(max(1.0 - th1 * th1, 0.0), graze_exponent * 0.5);
		float s2 = pow(max(1.0 - th2 * th2, 0.0), graze_exponent * 0.125);
		// Cada hebra brilla distinto (fibras con distinta orientación/grasa): rompe el fieltro en hebras.
		// Brillo disperso: pocas hebras brillan mucho (se lee la fibra, no una lámina satinada).
		float g01 = 0.5 + 0.5 * v_strand_v;
		float glint = 0.15 + 1.85 * g01 * g01 * g01;
		vec3 lobe = graze_tint * s1 + ALBEDO / max(dot(ALBEDO, vec3(0.333)), 0.01) * 0.5 * s2 * graze_secondary;
		SPECULAR_LIGHT += lobe * glint * graze_strength * side_g * v_k * v_k * LIGHT_COLOR * ATTENUATION / PI;
	}
	// Banda ancha de T1: solo su pasada y solo del lado que mira a su fuente (N·L > 0).
	if (LIGHT_IS_DIRECTIONAL && dot(LIGHT, v_rim_dir) > 0.999) {
		float side = smoothstep(0.0, rim_side_softness, ndl_raw);
		SPECULAR_LIGHT += LIGHT_COLOR / PI * ATTENUATION * v_rim_band * side * rim_band_strength * mix(0.5, 1.0, v_k);
		// T-079g: el mismo contraluz baña las puntas del lomo y los hombros que miran a L4 (no solo la silueta).
		// Va en las puntas (v_k²): así el ámbar dibuja las hebras y los mechones, no una mancha lisa.
		float dorsal = smoothstep(rim_dorsal_range.x, rim_dorsal_range.y, dot(NORMAL, v_up_view));
		float wrap = smoothstep(-0.15, 0.55, ndl_raw);
		DIFFUSE_LIGHT += LIGHT_COLOR / PI * ATTENUATION * dorsal * wrap * rim_dorsal_strength * v_k * v_k;
	}
}
