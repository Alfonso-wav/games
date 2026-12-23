// orox_eye.gdshader — ojo de esfera incrustada del Orox v3 (T-209.2, brief art/briefs/orox/T-209-orox-v3.md).
// La esfera emite por zonas (núcleo, iris, anillo límbico, esclerótica negra). La córnea es una malla aparte
// (StandardMaterial3D orox_cornea_L/R) y aquí solo se simula su refracción: el patrón del iris se lee en un
// plano hundido detrás de la superficie, con refract() a IOR 1,376 (paralaje del iris al girar la cámara).
// Todo en espacio de objeto: la esfera mira a +Z local. Radios en metros, para una esfera de Ø 0,058.
// OroxEyeTic (orox_eye_tic.gd) anima iris_energy y core_energy en una copia local: no renombrarlos.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

// --- Color y energía (lo que anima el tic) ---
/** Color del iris (sRGB). Brief: #1A6EFF, rango #1A60FF–#2A78FF (tono 215–225°). */
uniform vec3 iris_color : source_color = vec3(0.102, 0.431, 1.0);
/** Energía de emisión del iris. Brief 3–4. El tic la baja a ×0,5. */
uniform float iris_energy : hint_range(0.0, 16.0, 0.05) = 3.5;
/** Color del núcleo (sRGB). Brief: #C8E4FF. */
uniform vec3 core_color : source_color = vec3(0.784, 0.894, 1.0);
/** Energía de emisión del núcleo. Brief 6–8. */
uniform float core_energy : hint_range(0.0, 32.0, 0.05) = 7.0;
/** Escala del núcleo (dilatación de pupila al revés). Brief 0,7–1,3. */
uniform float core_scale : hint_range(0.5, 1.5, 0.01) = 1.0;
/** Corrección de tono contra el viraje a violeta del tonemap: suma cian a la emisión del iris (0 = nada). */
uniform float hue_guard : hint_range(0.0, 0.5, 0.01) = 0.0;

// --- Centro de la esfera en el espacio de la malla (T-209.5c) ---
/** Centro de la esfera en coordenadas de malla. En el glb v3 los vértices del ojo vienen en espacio de cabeza,
 *  no centrados: sin esto el shader ve la esfera desplazada y la emisión sale en cero. 0 = esfera centrada. */
uniform vec3 eye_center = vec3(0.0);

// --- Geometría de las zonas (en el plano del iris, metros) ---
/** Radio de la esfera del ojo (Ø 0,058 → 0,029). */
uniform float eye_radius : hint_range(0.01, 0.05, 0.0005) = 0.029;
/** Radio del iris. Brief Ø 0,032–0,036 → 0,016–0,018. */
uniform float iris_radius : hint_range(0.005, 0.03, 0.0005) = 0.017;
/** Radio del núcleo con core_scale = 1. Brief Ø 0,010–0,014 → 0,005–0,007. */
uniform float core_radius : hint_range(0.002, 0.012, 0.0005) = 0.006;
/** Anchura del anillo límbico (fuera del iris). Brief 2–3 mm. */
uniform float limbal_width : hint_range(0.0005, 0.006, 0.0005) = 0.0025;
/** Energía del anillo límbico relativa al iris. Brief ×0,2. */
uniform float limbal_factor : hint_range(0.0, 1.0, 0.01) = 0.2;
/** Suavizado de los bordes entre zonas (metros). */
uniform float zone_soft : hint_range(0.0001, 0.004, 0.0001) = 0.0012;
/** Fibras radiales del iris: cuánto modulan la energía (imperfección, 0 = liso). */
uniform float fiber_amount : hint_range(0.0, 0.5, 0.01) = 0.18;
/** Número de fibras radiales. */
uniform float fiber_count : hint_range(8.0, 120.0, 1.0) = 56.0;

// --- Córnea simulada ---
/** Índice de refracción de la córnea (humor acuoso). Brief 1,376. */
uniform float cornea_ior : hint_range(1.0, 1.6, 0.001) = 1.376;
/** Profundidad del plano del iris bajo el polo frontal, en fracción del radio. */
uniform float iris_depth : hint_range(0.0, 0.6, 0.01) = 0.22;

// --- Esclerótica (sin emisión) ---
/** Albedo de la esclerótica: negro brillante (sRGB). */
uniform vec3 sclera_color : source_color = vec3(0.02, 0.022, 0.026);
/** Rugosidad de la esclerótica. */
uniform float sclera_roughness : hint_range(0.0, 1.0, 0.01) = 0.3;

// --- Lectura a distancia (brief E7: a 4,5 m el ojo no pierde el bloom) ---
/** Multiplicador de energía al alejarse: ×1 hasta far_start, ×far_boost en far_end. */
uniform float far_boost : hint_range(1.0, 3.0, 0.05) = 1.6;
/** Distancia (m) donde empieza el refuerzo. Brief 2,4. */
uniform float far_start : hint_range(0.5, 10.0, 0.1) = 2.4;
/** Distancia (m) donde el refuerzo es máximo. Brief 4,5. */
uniform float far_end : hint_range(1.0, 12.0, 0.1) = 4.5;

varying vec3 v_obj;      // posición en espacio de objeto
varying vec3 v_obj_cam;  // cámara en espacio de objeto
varying float v_cam_dist;

void vertex() {
	v_obj = VERTEX - eye_center;
	v_obj_cam = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz - eye_center;
	v_cam_dist = length(CAMERA_POSITION_WORLD - NODE_POSITION_WORLD);
}

void fragment() {
	vec3 n_obj = normalize(v_obj);
	vec3 view_in = normalize(v_obj - v_obj_cam);           // de la cámara al punto
	vec3 ray = refract(view_in, n_obj, 1.0 / cornea_ior);   // rayo dentro de la córnea
	float plane_z = eye_radius * (1.0 - iris_depth);
	// Intersección con el plano z = plane_z (solo si el rayo va hacia dentro).
	float t = (ray.z < -1e-4) ? (plane_z - v_obj.z) / ray.z : 0.0;
	vec2 p = (v_obj + ray * max(t, 0.0)).xy;
	float d = length(p);
	// Fuera del hemisferio frontal no hay iris (evita que la cara trasera lo repita).
	float front = smoothstep(0.0, eye_radius * 0.35, v_obj.z);

	float rc = core_radius * core_scale;
	float core_m = 1.0 - smoothstep(rc - zone_soft, rc + zone_soft, d);
	float iris_m = 1.0 - smoothstep(iris_radius - zone_soft * 0.5, iris_radius + zone_soft * 0.5, d);
	float limb_m = (1.0 - smoothstep(iris_radius + limbal_width - zone_soft, iris_radius + limbal_width + zone_soft, d)) - iris_m;

	float ang = atan(p.y, p.x);
	float fib = 1.0 - fiber_amount * (0.5 + 0.5 * sin(ang * fiber_count + 3.0 * sin(ang * 7.0) + d * 900.0));
	// El iris se oscurece un poco hacia el limbo (cuenco), sin perder el tono.
	float iris_fall = mix(1.0, 0.7, smoothstep(rc, iris_radius, d));

	vec3 iris_rgb = iris_color + vec3(-0.5, 0.5, 0.0) * hue_guard * iris_color.b;
	iris_rgb = max(iris_rgb, vec3(0.0));
	float far_k = mix(1.0, far_boost, smoothstep(far_start, far_end, v_cam_dist));

	vec3 emit = iris_rgb * iris_energy * fib * iris_fall * (iris_m - core_m)
		+ iris_rgb * iris_energy * limbal_factor * max(limb_m, 0.0)
		+ core_color * core_energy * core_m;
	EMISSION = emit * front * far_k;

	ALBEDO = sclera_color;
	ROUGHNESS = sclera_roughness;
	METALLIC = 0.0;
	SPECULAR = 0.5;
}
