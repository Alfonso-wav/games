# Prueba minima T-466: lienzo 2048x1024, ruido RGB, desenfoque, PNG. ARGS[0] = salida.
out = ARGS[0]
img = Gimp.Image.new(2048, 1024, Gimp.ImageBaseType.RGB)
lay = Gimp.Layer.new(img, "bg", 2048, 1024, Gimp.ImageType.RGBA_IMAGE, 100, Gimp.LayerMode.NORMAL)
img.insert_layer(lay, None, 0)
lay.fill(Gimp.FillType.WHITE)  # sobre transparente el ruido no se ve
for name, props in (("gegl:noise-rgb", {"independent": False, "correlated": False, "red": 0.3, "linear": False}),
                    ("gegl:gaussian-blur", {"std-dev-x": 2.0, "std-dev-y": 2.0})):
    flt = Gimp.DrawableFilter.new(lay, name, name)
    cfg = flt.get_config()
    for k, v in props.items():
        try: cfg.set_property(k, v)
        except Exception as e: print("prop", k, e)
    flt.update()
    lay.merge_filter(flt)
Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(out), None)
print("OK", out)
