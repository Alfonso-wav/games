shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// T-209.5b: cuerpo de Orox v3 (tela, punto, neopreno, goma). Replica el grafo de Blender de T-209.4:
//  - UV1 (TEXCOORD_0) * tile_scale: tesela PBR (albedo, rugosidad, normal) que repite ~20x.
//  - UV2 (TEXCOORD_1, copia del UV1 al exportar) a escala 1: atlas horneado. normal horneada (pliegues),
//    AO (canal R) y variacion de baja frecuencia (canal G) de orox_v3_atlas_aolf.png.
//  - albedo = tile * lowfreq; rugosidad = tile * map_range(lowfreq): la suciedad es mate, lo limpio brilla.
//  - normal = tile + horneada (UDN: suma de xy, z de la horneada).
uniform sampler2D tile_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tile_rough : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tile_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D baked_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D atlas_aolf : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable; // R = AO, G = lowfreq

uniform vec2 tile_scale = vec2(20.19, 20.19);
uniform vec3 albedo_tint : source_color = vec3(0.79);       // sobre el tile (equivale al albedo_color del .tres)
uniform float roughness_scale : hint_range(0.5, 1.2) = 1.0;
uniform float spec : hint_range(0.0, 0.6) = 0.3;            // metallic_specular; techo de tela 0,32 (brief 3.1)
uniform float rim : hint_range(0.0, 0.35) = 0.3;            // techo duro 0,35 (brief, T-353)
uniform float rim_tint : hint_range(0.0, 0.85) = 0.5;
uniform float tile_normal_strength : hint_range(0.0, 2.0) = 1.0;
uniform float baked_normal_strength : hint_range(0.0, 2.0) = 1.0;
uniform float ao_strength : hint_range(0.0, 1.0) = 1.0;     // AO horneada sobre la luz ambiente
uniform float ao_light_affect : hint_range(0.0, 1.0) = 0.35; // cuanto de la luz directa tapa la AO
// Mapa de baja frecuencia (valores 0,5..1): igual que f4 de Blender (LO, RHI, RLO).
uniform float lf_lo = 0.5;
uniform float lf_rough_hi = 1.9;   // rugosidad x1,9 donde el mapa es oscuro (suciedad)
uniform float lf_rough_lo = 0.45;  // rugosidad x0,45 donde es claro (lo limpio brilla)
// Anti-moire: a partir de esta distancia la normal de la tesela se atenua hasta fade_far (m).
uniform float fade_near = 3.0;
uniform float fade_far = 9.0;

void fragment() {
	vec2 tuv = UV * tile_scale;
	vec3 alb = texture(tile_albedo, tuv).rgb;
	float rough = texture(tile_rough, tuv).r;
	vec2 aolf = texture(atlas_aolf, UV2).rg;
	float lf = aolf.g;

	ALBEDO = alb * albedo_tint * lf;
	float rmul = mix(lf_rough_hi, lf_rough_lo, clamp((lf - lf_lo) / (1.0 - lf_lo), 0.0, 1.0));
	ROUGHNESS = clamp(rough * rmul * roughness_scale, 0.0, 1.0);
	METALLIC = 0.0;
	SPECULAR = spec;
	RIM = rim;
	RIM_TINT = rim_tint;

	float fade = 1.0 - smoothstep(fade_near, fade_far, -VERTEX.z);
	vec3 nt = texture(tile_normal, tuv).xyz * 2.0 - 1.0;
	vec3 nb = texture(baked_normal, UV2).xyz * 2.0 - 1.0;
	vec2 xy = nt.xy * tile_normal_strength * fade + nb.xy * baked_normal_strength;
	float bz = sqrt(max(1.0 - dot(nb.xy, nb.xy), 0.04)); // z reconstruida (BC5 solo guarda xy)
	vec3 n = normalize(vec3(xy, bz));
	NORMAL_MAP = n * 0.5 + 0.5;

	AO = mix(1.0, aolf.r, ao_strength);
	AO_LIGHT_AFFECT = ao_light_affect;
}
