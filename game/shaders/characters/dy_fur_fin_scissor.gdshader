// dy_fur_fin_scissor — aletas de silueta del pelo, variante ALPHA SCISSOR (repuesto). Autora: Ximena Rauch, T-064b.
// Recorte binario por umbral (alpha_scissor): sin grano, pero el fundido por silueta se vuelve un corte.
// Úsala si el alpha hash sale opaco o con grano visible en la GPU objetivo.
shader_type spatial;
#define FIN_SCISSOR
#include "res://shaders/characters/dy_fur_fin.gdshaderinc"
