// T-115 (Ximena, look-dev): chispas incandescentes de la explosión. Cada instancia es un quad fino
// alargado en la dirección de su velocidad (desenfoque de movimiento de obturador de 180°) y girado
// hacia cámara. Color de cuerpo negro: blanco-ámbar caliente que se enfría a rojo sucio.
// La instancia solo lleva traslación. INSTANCE_CUSTOM = (velocidad xyz en mundo, calor 0..1).
shader_type spatial;
render_mode blend_add, unshaded, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

/** Segundos de exposición: largo de la estela = velocidad × esto. */
uniform float shutter_s : hint_range(0.0, 0.1) = 0.018;
/** Grosor de la chispa en metros. */
uniform float width_m : hint_range(0.001, 0.05) = 0.018;
/** Largo mínimo de la estela (m), para que la chispa casi parada no desaparezca. */
uniform float min_length_m : hint_range(0.0, 0.1) = 0.02;
/** Energía de emisión (L-076: ≤ ~1,7 con AgX; por encima pasa el umbral de glow sin lavar). */
uniform float energy : hint_range(0.0, 4.0) = 2.2;
/** Color caliente (~2500 K) en lineal. */
uniform vec3 hot_color : source_color = vec3(1.0, 0.62, 0.32);
/** Color frío (~1200 K, rojo sucio) en lineal. */
uniform vec3 cold_color : source_color = vec3(0.42, 0.07, 0.02);

varying float v_heat;
varying float v_along;

void vertex() {
	vec3 vel = INSTANCE_CUSTOM.xyz;
	v_heat = INSTANCE_CUSTOM.w;
	v_along = UV.y;
	vec3 center = MODEL_MATRIX[3].xyz;
	float speed = length(vel);
	vec3 dir = speed > 0.001 ? vel / speed : vec3(0.0, 1.0, 0.0);
	vec3 to_cam = normalize(INV_VIEW_MATRIX[3].xyz - center);
	vec3 side = cross(dir, to_cam);
	side = length(side) > 0.001 ? normalize(side) : vec3(1.0, 0.0, 0.0);
	float len = max(speed * shutter_s, min_length_m);
	// QuadMesh 1x1: VERTEX.y en [-0.5, 0.5]; la cabeza va delante, la cola detrás.
	vec3 world_off = dir * VERTEX.y * len + side * VERTEX.x * width_m;
	VERTEX = inverse(mat3(MODEL_MATRIX)) * world_off;
}

void fragment() {
	// Cabeza brillante (UV.y = 0 arriba en QuadMesh) y cola que se apaga; bordes laterales suaves.
	float tail = 1.0 - v_along;
	float across = 1.0 - abs(UV.x * 2.0 - 1.0);
	float k = clamp(v_heat, 0.0, 1.0);
	vec3 col = mix(cold_color, hot_color, k * k);
	ALBEDO = col * energy * (0.35 + 0.65 * k) * tail * across;
	ALPHA = 1.0;
}
