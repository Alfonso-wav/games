shader_type canvas_item;
// Vigneta de pantalla (T-027 v4). Oscurece hacia las esquinas con una capa negra neutra de alfa suave.
// Va en un CanvasLayer por debajo del HUD, asi que no toca los numeros ni el marco (que son 3D / HUD).
uniform float strength : hint_range(0.0, 0.5) = 0.11;   // alfa en la esquina
uniform float inner : hint_range(0.0, 1.0) = 0.45;      // radio (0 centro, 1 esquina) donde empieza
uniform vec3 tint : source_color = vec3(0.04, 0.03, 0.05);

void fragment() {
	vec2 p = (UV - vec2(0.5)) * 2.0;
	float d = clamp(length(p) / 1.41421356, 0.0, 1.0);
	float v = smoothstep(inner, 1.0, d);
	COLOR = vec4(tint, strength * v * v);
}
