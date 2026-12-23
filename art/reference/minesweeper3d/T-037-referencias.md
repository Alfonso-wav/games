# T-037 — Referencias de la guía v2.0 «DarkYneo» (director de arte, Carla Banks)

Inspiración, nunca copia. Ningún asset reproduce personajes, escenarios, nombres ni encuadres de
estas obras. Se toman técnicas y sensaciones.

| # | Referencia | Enlace | Qué tomamos | Cómo encaja |
|---|---|---|---|---|
| 1 | Entrevista de Unreal a Tarsier sobre *Little Nightmares II* (luz y oscuridad, influencias de cine de terror antiguo y *Akira*) | https://www.unrealengine.com/developer-interviews/how-little-nightmares-ii-plumbs-the-depths-of-adolescent-angst | La luz como mecánica emocional: islas de luz cálida en un frío casi negro, el miedo en lo que casi no se ve | Parte A §A2: «pocas fuentes motivadas, negro de verdad entre ellas» |
| 2 | Tarsier en el blog de PlayStation sobre cómo nació *Little Nightmares* | https://blog.playstation.com/archive/2017/04/28/how-deliciously-dark-ps4-adventure-little-nightmares-took-shape | Personaje pequeño en un espacio enorme y cerrado; escala de casa de muñecas siniestra | Parte B §B1: la sala es gigante respecto a Tento (techo a 7 m para un personaje de 1,40 m) |
| 3 | SUPERJUMP, entrevista con Dave Mervik (diseño de personajes de *Little Nightmares*) | https://superjumpmagazine.com/creating-little-nightmares | Proporciones raras y movimiento extraño que dan inquietud | Parte B §B3: cabeza-hocico grande, cuerpo encorvado y cojera que se repite |
| 4 | Ficha del topo europeo (pelo sin dirección, palas giradas hacia fuera, ojos ocultos en el pelo, hocico rosado y carnoso) | https://www.wildlifeonline.me.uk/animals/species/european-mole · https://en.wikipedia.org/wiki/European_mole | Anatomía real: pelo de terciopelo vertical que no tiene «peinado», palas rotadas de forma permanente, 5 garras, ojos diminutos que casi desaparecen | Parte B §B3: el pelo se groomea casi vertical (no peinado hacia atrás) y los ojos pasan a ser cuentas negras húmedas |
| 5 | SO FLUFFY / Squiggles Fur (addons de pelo por capas para Godot 4) | https://godotassetlibrary.com/asset/q1No2E/so-fluffy-fur-rendering-system · https://awesome.ecosyste.ms/projects/github.com%2Fqueenofsquiggles%2Fsquiggles-fur | Técnica: pelo por capas (shells) con cascada de `next_pass` y desplazamiento en el vertex shader. Aviso: cada capa vuelve a dibujar todos los triángulos, así que la malla de pelo debe ser ligera | Parte A §A6 y Parte B §B3.4: proxy de pelo de ≤ 8.000 triángulos × 16–24 capas. La lookdev-artist decide si parte de un addon (con licencia MIT documentada) o escribe el suyo |
| 6 | Fur/Grass with Shell Texturing (godotshaders) | https://godotshaders.com/shader/fur-grass-with-shell-texturing/ | El defecto típico: las capas se ven de canto en la silueta | Regla: tarjetas de pelo de guarda en la silueta para romper el escalonado |
| 7 | Documentación de Godot 4.8: niebla volumétrica y FogVolume | https://docs.godotengine.org/en/4.8/tutorials/3d/volumetric_fog.html | Solo Forward+. Cada luz tiene `volumetric_fog_energy`. La reproyección temporal deja estelas si las luces se mueven deprisa | Parte A §A2.4: la bombilla oscila despacio. Las luces que parpadean llevan `volumetric_fog_energy` bajo o 0 |
| 8 | Massive Attack, portadas y visuales de *Mezzanine* (gusto personal: estética de insecto metálico, negro con luz dura) | https://en.wikipedia.org/wiki/Mezzanine_(album) | Negro denso con un solo brillo metálico muy definido; textura de grano | Grano de película y un único brillo especular fuerte por plano (Parte A §A2.5) |
| 9 | Grafiti y plantillas de Bristol (gusto personal: plantilla en spray sobre pared húmeda) | https://en.wikipedia.org/wiki/Stencil_graffiti | Marcas de plantilla, goteos y capas de pintura sobre ladrillo | Decals de la sala: números de inventario en plantilla, flechas de cuadrilla y goteos. Texto siempre inventado |

## Qué no tomamos
- Ningún personaje con impermeable, ninguna silueta de los enemigos de *Little Nightmares* ni su
  paleta amarilla de protagonista.
- Ninguna marca, logo ni texto real en los neones y en las pantallas. Todo el texto es inventado.
