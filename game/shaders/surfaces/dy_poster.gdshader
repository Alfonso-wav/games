// dy_poster — carteles de papel pegados a la pared del sótano (T-051c).
// Autora: Ximena Rauch (look-dev). v1, 2026-12-14.
// Papel viejo y húmedo: bordes rotos por alpha scissor (sigue en el pipeline opaco, sin ordenar
// transparencias), pliegue y abombado en el vértice (el papel nunca está plano contra el muro),
// normal y rugosidad de Miri. Si el cartel lleva tubo de neón (poster_neon_ad), la emisión sale de
// su máscara y una franja del tubo falla como un balasto roto: muerto casi siempre, con tirones
// cortos. Sin script: todo con TIME, coste de una textura más.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

// Albedo del cartel con el alfa de las roturas.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// Normal (pliegues en cruz, grosor de la rotura, cinta).
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
// Rugosidad (canal R): húmedo brilla, seco mate.
uniform sampler2D rough_tex : hint_roughness_r, filter_linear_mipmap_anisotropic, repeat_disable;
// Emisión del neón (negro = sin emisión). Opcional.
uniform sampler2D emission_tex : source_color, hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;

// Oscurece el albedo: el papel lleva años de hollín encima (1 = tal cual).
uniform float albedo_mul : hint_range(0.2, 1.0) = 0.72;
// Umbral del alfa de las roturas.
uniform float alpha_cut : hint_range(0.0, 1.0) = 0.5;
// Fuerza del mapa de normales.
uniform float normal_depth : hint_range(0.0, 2.0) = 1.0;
// Rugosidad mínima y máxima a la que se remapea el canal R.
uniform float rough_min : hint_range(0.0, 1.0) = 0.65;
uniform float rough_max : hint_range(0.0, 1.0) = 0.98;
// Abombado del papel hacia fuera, en metros (centro despegado de la pared).
uniform float bulge_m : hint_range(0.0, 0.05) = 0.012;
// Esquina inferior despegada (rizo), en metros. Lado: +1 derecha, -1 izquierda.
uniform float curl_m : hint_range(0.0, 0.08) = 0.025;
uniform float curl_side : hint_range(-1.0, 1.0) = 1.0;

// Energía HDR del neón. 0 = cartel sin neón.
uniform float emission_energy : hint_range(0.0, 8.0) = 0.0;
// Franja del tubo roto en V (0 arriba, 1 abajo): lo que queda dentro falla, el resto aguanta.
uniform vec2 broken_band_v = vec2(0.0, 0.0);
// Fracción del tiempo que la franja rota está encendida (balasto que no arranca: poca).
uniform float broken_duty : hint_range(0.0, 1.0) = 0.25;
// Golpes por segundo del intento de arranque.
uniform float broken_rate : hint_range(0.5, 30.0) = 11.0;
// Temblor de toda la emisión (red sucia), 0–1.
uniform float mains_wobble : hint_range(0.0, 0.3) = 0.06;

float hash11(float p) {
	p = fract(p * 0.1031);
	p *= p + 33.33;
	p *= p + p;
	return fract(p);
}

void vertex() {
	// QuadMesh: UV (0,0) arriba a la izquierda. El papel se separa en el centro y en una esquina baja.
	vec2 c = UV - 0.5;
	float bulge = (1.0 - 4.0 * c.x * c.x) * (1.0 - 4.0 * c.y * c.y);
	float corner_x = curl_side > 0.0 ? UV.x : 1.0 - UV.x;
	float curl = pow(clamp(corner_x, 0.0, 1.0), 6.0) * pow(clamp(UV.y, 0.0, 1.0), 6.0);
	VERTEX.z += bulge * bulge_m + curl * curl_m;
}

void fragment() {
	vec4 a = texture(albedo_tex, UV);
	if (a.a < alpha_cut) {
		discard;
	}
	ALBEDO = a.rgb * albedo_mul;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = mix(rough_min, rough_max, texture(rough_tex, UV).r);
	METALLIC = 0.0;

	if (emission_energy > 0.0) {
		vec3 e = texture(emission_tex, UV).rgb;
		// Arranque fallido: ventanas de 1/rate s, encendidas con probabilidad broken_duty, que se
		// agrupan en ráfagas (una ráfaga cada ~3 s) como un cebador que lo vuelve a intentar.
		float slot = floor(TIME * broken_rate);
		float burst = step(0.55, hash11(floor(TIME / 3.1) + 7.0));
		float on = step(1.0 - broken_duty, hash11(slot)) * burst;
		float in_band = step(broken_band_v.x, UV.y) * step(UV.y, broken_band_v.y);
		// Fuera de la franja, el tubo vive pero tiembla un poco con la red.
		float wobble = 1.0 - mains_wobble * (0.5 + 0.5 * sin(TIME * 100.0 * 3.14159)) * hash11(slot + 3.0);
		float k = mix(wobble, on * 0.85, in_band);
		EMISSION = e * emission_energy * k;
	}
}
