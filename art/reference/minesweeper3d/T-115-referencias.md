# T-115 — Referencias de la explosión de mina (Ximena Rauch, look-dev)

Estilo que manda: `studio/IDENTIDAD.md` (lúgubre, hiperrealista, luz de cine). La explosión anterior
(petardo de feria, T-012) queda descartada por orden del CEO: «sigue siendo infantil».

| Referencia | Qué tomo | Cómo encaja |
|---|---|---|
| [Variety, cómo se rodó el IED de *Warfare* (2025)](https://variety.com/2025/film/news/how-warfare-created-ied-explosion-military-flyover-injuries-real-life-soldiers-1236366483) | La explosión práctica es aire comprimido + polvo + restos, y el golpe de luz lo da un **flash** disparado a la vez que el humo, no una bola de fuego. | Fogonazo OmniLight de 0,15 s que ilumina la sala y el propio humo desde dentro; casi nada de fuego visible. |
| [SideFX, Landmine FX (Houdini MPM)](https://www.sidefx.com/gallery/landmine-fx/) | Una mina levanta **tierra**, no fuego: columna de material oscuro que sube y vuelve a caer por gravedad. | Metralla y terrones oscuros con caída balística y rebote seco que se queda en el suelo. |
| [FootageCrate, Ground Dirty Dust Explosion](https://footagecrate.com/video-effects/FootageCrate-4K_Ground_Dirty_Dust_Explosion_9) | Orden de lectura: estallido de restos hacia arriba, penacho de polvo arenoso, fragmentos que caen y polvo bajo que se arrastra. | Tres tiempos separados: fogonazo (0–0,15 s), restos (0–1,5 s), humo y polvo que se quedan hasta ~3,8 s, como la cola de sala del sonido. |
| [Guía de sprites de efectos (cinevva)](https://app.cinevva.com/guides/sprites/effects) | Flash, fragmentos y humo con tiempos distintos; chispas en aditivo; el humo tiene que **tapar** lo que hay detrás. | Humo en mezcla alfa iluminado por la escena; chispas en aditivo y alargadas por velocidad. |

Paleta (mía, no de las referencias): humo gris-pardo `#857C72`–`#4A453F` (albedo alto: lo oscuro lo pone la sala), polvo terroso `#9A8C7A`,
chispas de cuerpo negro (1800–2500 K) que se enfrían a rojo sucio; fogonazo cálido ~3000 K, sin naranja
de caricatura. Nada se copia: solo la física y el ritmo.
