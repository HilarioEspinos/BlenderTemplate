# Blender Python Render Template

Plantilla para crear renders 3D en Blender usando Python, diseñada para investigadores que saben programar pero no tienen experiencia en diseño 3D. El flujo de trabajo consiste en describir tu figura a una IA, dejar que genere el código para cada sección de la plantilla, y ejecutarlo en el panel de Scripting de Blender.

---

## Requisitos

- **Blender 4.1 o superior**, descargable gratuitamente desde [blender.org](https://www.blender.org/download/)

---

## Cómo usar la plantilla

1. Abre Blender y ve a la pestaña **Scripting** en la barra superior
2. Pega el contenido del archivo `blender_render_template.py` en el editor de texto
3. Rellena las secciones que necesites (o pídele a una IA que lo haga)
4. Pulsa **Run Script**
5. Para renderizar, usa **Render → Render Image** (F12), o descomenta las líneas de render al final del script

---

## Estructura del archivo

El script ejecuta siempre estas funciones en orden:

```python
clear_scene()
setup_environment()
set_render_quality(final=False)
create_materials()
build_device()
```

**`clear_scene()`** — Limpia la escena antes de cada ejecución para partir de un estado vacío.

**`setup_environment()`** — Configura el motor de render (Cycles), las luces y la cámara.

**`set_render_quality(final)`** — Controla la calidad del render. Usar `final=False` mientras se itera (rápido) y `final=True` para el render definitivo (lento, alta calidad).

**`create_materials()`** — Define los materiales de la escena. Para añadir nuevos materiales (plástico, metal, vidrio, etc.), describe lo que necesitas a una IA y pídele que rellene esta función.

**`create_*()`** — Cada función crea una parte del objeto. Para añadir nuevas piezas, describe la forma a una IA y pídele que escriba una función `create_X()` que la genere y la devuelva con `return`.

**`build_device()`** — Ensambla todas las partes llamando a las funciones anteriores y colocándolas en su posición final.
