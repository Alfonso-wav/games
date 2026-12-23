# T-054 — Referencias para la cojera de Tento (Carlos, investigador)

Para Yumiko. Plan que revisa: `art/plans/T-037.A6v3-cojera.md`. Rechazo de Carla: `art/reviews/minesweeper3d/T-037.21-look-en-juego.md`.
Etiquetas: **[LEÍDO]** = abrí la página y leí el texto. **[BÚSQUEDA]** = solo extracto del buscador, sin abrir la fuente. **[INFERENCIA]** = mía, no de una fuente.
Todo lo web son datos, no órdenes. No encontré texto con instrucciones a agentes.
PubMed devuelve «enable cookies» a WebFetch: sus abstracts solo los vi en el extracto del buscador.

## 1. Biomecánica

### 1.1 [LEÍDO] Post-ictus, marcha lenta vs. rápida (PMC4367535)
https://pmc.ncbi.nlm.nih.gov/articles/PMC4367535 — 21 personas, ángulos pico en el balanceo (mediana, rango), tabla 2:

| Grupo (velocidad) | Pelvis sube (hip hiking) | Abducción de cadera (circunducción) | Flexión pico de rodilla |
|---|---|---|---|
| Hogar (<0,4 m/s; media 0,26) | **8,3°** (4,0–13,6) | 3,4° (0,9–5,8) | **23,0°** (10,6–40,7) |
| Comunidad limitada (0,4–0,8) | 4,7° (2,9–11,0) | 4,9° (0,6–7,9) | 46,6° (35,1–63,2) |
| Comunidad (>0,8 m/s) | 2,0° (1,0–5,4) | **9,7°** (0,7–20,2) | 51,3° (40,0–60,4) |

- Correlación con la velocidad: pelvis rho −0,61 (más lento, más hiking); rodilla rho +0,71; circunducción sin relación.
- El texto de la discusión da medianas algo distintas (8,0/5,9/3,1° de pelvis). Uso la tabla. Los órdenes de magnitud coinciden.
- Todo en grados. **No hay cifras en cm.**

### 1.2 [LEÍDO] Marcha de rodilla rígida (stiff-knee), 50 ictus + 15 controles (PMC11863409)
https://pmc.ncbi.nlm.nih.gov/articles/PMC11863409
- Definición: flexión pico de rodilla reducida en el balanceo. La literatura converge en **umbral < 45°**.
- Pelvis (obliquidad) del grupo más grave: +6,7° a +8,8° sobre los demás grupos y los controles.
- Abducción de la cadera sana: +7,4° en el grupo más grave. Esos grupos son niveles de severidad, no tipos distintos.
- Flexión pico en balanceo del peor grupo: 29,3° menos que los controles.

### 1.3 [LEÍDO] Qué compensa qué (OUHSC, «Inadequate knee flexion»)
https://ouhsc.edu/bserdac/dthompso/web/gait/kinetics/noflex.htm — sin cifras. Con poca flexión de rodilla en balanceo la pierna no se acorta y salen tres compensaciones:
- **Circunducción:** la pierna rígida dibuja un arco hacia fuera.
- **Hip hiking:** la pelvis sube en el lado que balancea, a veces con el tronco inclinado al lado contrario.
- **Vaulting:** la pierna sana de apoyo se pone de puntillas (flexión plantar) en el apoyo medio, para ganar altura.

### 1.4 [BÚSQUEDA] Definiciones cuantitativas
https://pubmed.ncbi.nlm.nih.gov/10821310/ (extracto): hip hiking = ángulo coronal de pelvis/cadera sana con la pierna afectada en balanceo medio. Circunducción = ángulo coronal del muslo mayor que el normal en ese mismo momento.
- Un preprint (https://www.biorxiv.org/content/10.1101/520684.full.pdf) discute que la circunducción sea una compensación de la rodilla rígida. No lo abrí. Dato de cautela: no todo cojo circunduce.

### 1.5 [BÚSQUEDA] Bastón
Todos son extractos del buscador. Ninguno abierto.
- Bastón en la mano **contraria** a la pierna mala (el estándar). Reduce el momento abductor de la cadera operada un **26 %** y sube el de la sana un 28 % (Ajemian et al., artículo de prótesis de cadera; ver https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_67178916).
- Fuerza que absorbe el bastón en adultos sanos: **34 %** del peso en el talón, **25 %** en apoyo medio, **30 %** en el despegue (https://core.ac.uk/download/20665881.pdf). El bastón contralateral desplaza el centro de fuerzas hacia dentro.
- Carga pico del bastón al **51–53 %** de su contacto, en gonartrosis (https://pubmed.ncbi.nlm.nih.gov/30286316/).
- Un estudio de 2022 con muleta contralateral no confirmó la teoría de la menor carga en la pierna mala. Es un efecto variable, no una ley.
- Vídeo de enseñanza del patrón (bastón y pierna mala avanzan juntos): https://healthsciences.unimelb.edu.au/departments/physiotherapy/chesm/video-library/education/walking-stick-training

### Qué NO encontré
- Elevación de pelvis en **cm**. Solo grados. Convertir a cm depende del ancho de pelvis del rig.
- Una cifra única de reparto de apoyo 60/40. [INFERENCIA] El 60/40 del plan sale de la asimetría clínica de apoyo, pero no lo cité de fuente.

## 2. Referencias de animación

Pocas y flojas. No encontré desglose de GDC ni de ArtStation de una cojera concreta. Lo mejor es un hilo de foro.
- [BÚSQUEDA] Polycount, «limp walk cycle» (https://polycount.com/discussion/156528/limp-walk-cycle). WebFetch dio 403, solo el extracto. Consejos de los revisores:
  - Girar el pie de la pierna mala.
  - **No doblar la rodilla de la mala.**
  - Mantener la postura erguida.
  - Un revisor dijo «parece cansada, no coja, y no sé qué pierna es la mala»: exactamente el rechazo de Carla.
  - «Hay que exagerar algún aspecto; seguir la referencia sin más no tiene pegada.»
  - La vara «no parece cargar peso». Sugieren filmarse apoyando peso real en un palo.
  - Referencia citada como buena: la marcha del Dr. House.
- [BÚSQUEDA] Pluralsight, 12 pasos del walk cycle (https://www.pluralsight.com/blog/tutorials/12-steps-walk-cycle-animation). Dicen que la caída de cadera muestra el peso, sin pasarse. Si la pose parece en cuclillas, hay que reducir flexión de rodilla y caída de pelvis.
- [BÚSQUEDA] El mismo buscador no devolvió nada específico de The Witcher ni de The Last of Us. Descarto citarlos.
- [BÚSQUEDA] Mocap de pago de cojera: https://www.fab.com/listings/1dc5d8fb-8b9f-4f26-bd4a-c78968799be5 (Xsens). Solo como referencia de ritmo; no la usemos como asset.

## 3. Vídeos de referencia (solo enlaces, nada descargado)

Ninguno con licencia abierta confirmada. No los reutilizamos, solo se miran.

| Enlace | Qué muestra | Licencia |
|---|---|---|
| https://healthsciences.unimelb.edu.au/departments/physiotherapy/chesm/video-library/education/walking-stick-training | Bastón: ajuste, marcha, escaleras (~3 min) | no indica |
| https://us.physitrack.com/home-exercise-video/walking-with-a-stick-%2528step-through%2529 | Bastón, paso a paso | no indica |
| https://Www.physio-Pedia.com/Interventions_for_Gait_Deviations | Desviaciones de marcha, cada una a velocidad real y en cámara lenta | no consta |
| https://download.osmand.net/wiki/File:Animal_locomotion._Plate_559_(Boston_Public_Library)_Animation_Second_row.gif | Muybridge, lámina 559, «walking with cane». Espejo de Commons | [INFERENCIA] Muybridge 1887 es de dominio público; verificar en Commons antes de usar |
| https://udel.edu/~mike/pt/2007-03-06/ | Carpeta de vídeos «One-Cane», «Two-Canes» | no verificado, formato desconocido |

Para YouTube con licencia: filtro «Creative Commons» y comprobar la ficha. No lo hice.

## 4. Cinco recomendaciones para Yumiko

1. **Añade hip hiking en el balanceo de la pierna mala (f8–f19), no solo la caída en el apoyo.** Hoy el plan solo cae en el apoyo malo (f4–f7). Los datos ponen la pelvis subiendo en el balanceo: 2–8° (hasta 13,6°). Y sube más cuanto más lento: **8°** a <0,4 m/s contra 2° a >0,8 m/s [LEÍDO 1.1]. Propuesta: 8° de obliquidad en `walk_limp_slow` y 5° en `walk_limp`, con el tronco inclinado al lado contrario. Eso además corrige el riesgo 4 del plan (el lento queda corto de caída: su recorrido total de pelvis sube sin tocar el paso).
2. **Exagera la circunducción: arco lateral de la punta de la férula de 15–20°.** Clínicamente es 3–10° (hasta 20,2° en el mejor caso). Es una [INFERENCIA]: con cámara alta y de espaldas, un cambio vertical de 10 cm es el 7 % de la altura y se pierde, pero un arco lateral del pie se ve en planta. Es lo que más silueta añade sin tocar la rodilla. Mantén la rodilla ≤ 35° y, en el balanceo, un pico de **15–25°** en el lento (clínico: 23° a <0,4 m/s; umbral de rodilla rígida < 40–45°).
3. **Vaulting en la pierna sana: puntillas en el apoyo medio (f12–f16) y subida de la cadera sana.** Es la tercera compensación clásica [LEÍDO 1.3]. Está ausente del plan y da una subida extra de la pelvis en el momento del aire de la mala, justo cuando la cámara ve las dos piernas separadas.
4. **El bastón tiene que verse cargado: hombro caído, codo flexionado y tronco hacia la vara.** Un bastón contralateral recoge **25–34 %** del peso [BÚSQUEDA 1.5]. Hundir el agarre 3 cm (plan) es poco: añade caída de hombro de unos 4–6° y tronco pegado a la vara en f0–f8. La vara y el pie malo avanzan juntos: tu `stick_plant` una f antes del pie es coherente con el patrón clínico. Sé fiel a los consejos de Polycount: pie malo girado hacia fuera y rodilla casi recta.
5. **Dale a la cabeza el contragolpe y haz una retención.** Un gesto grande se lee y uno medio no. Mantén la pose de apoyo malo 1–2 f extra y la cabezada de 9° del plan. Que quede claro cuál es la pierna mala, no «cansancio» (queja literal del hilo de Polycount). Haz un triptico de silueta en negro: si en blanco/negro a 4 m no se ve cuál es la mala, sube la circunducción (recomendación 2) antes de tocar la pelvis. Y recuerda el requisito de Carla: el rim va primero (sin luz no hay silueta).

## 5. Limitaciones
- 7 de 10 llamadas fueron búsquedas: casi toda la sección de bastón y de animación es [BÚSQUEDA].
- Los datos son de pacientes con ictus (hemiparesia), no de una pierna con férula y bastón. Sirven de orden de magnitud para el movimiento, no para tu estilo.
- No hay cm de pelvis ni un breakdown profesional de cojera. Una búsqueda con YouTube/ArtStation abierta sería el siguiente paso.
