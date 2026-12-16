# Kit de optimización para Codex Cloud

## Usarlo en nuevas tareas desde Android

Esta instalación pertenece al ordenador de la tarea. Reabrir la conversación conserva su estado mientras esté disponible. Cada tarea nueva tiene un espacio independiente. Una plantilla publicada permite reutilizar las herramientas preparadas. Las ediciones posteriores en otras tareas no vuelven a la plantilla.

1. Guarda **codex-kit.zip** desde el chat. Si la app no ofrece descarga, abre esta conversación en el navegador del teléfono con la misma cuenta.
2. La [guía de OpenAI](https://developers.openai.com/codex/environments/cloud-environments/) sitúa la creación en web o escritorio. Desde Android abre [ChatGPT web](https://chatgpt.com/) en el mismo espacio de trabajo. Si falta el editor, prueba la vista de escritorio del navegador. Busca **Settings → Codex Cloud → Environments → Create environment** o **Work in → Cloud → Select environment → Create environment**. Elige los repositorios deseados y **Get started**. La disponibilidad depende de tu cuenta. Si faltan esos controles, no hay una ruta verificada solo con la app para publicar.
3. En el chat de preparación adjunta el ZIP y pega este texto una vez. Si no admite adjuntos, incluye el ZIP en un repositorio privado de configuración seleccionado en el entorno y señala su ruta.

> Conserva mi configuración. Revisa codex-kit.zip y guárdalo en ~/.local/share/codex-kit.zip. Con Python 3.12 ejecuta python3 ~/.local/share/codex-kit.zip y después python3 ~/.local/share/codex-kit.zip verify. Comprueba que ~/.local/bin esté en PATH en tareas nuevas, que Codex lea el AGENTS.md global y que descubra las skills. Conserva el instalador en la imagen preparada y añade el comando de instalación al Install script si el archivo está disponible en su ruta al reconstruir. No lo ejecutes al comenzar cada tarea. No publiques aún.

4. Revisa el resultado y selecciona acceso privado **Only me**, **Save draft** y **Publish** cuando se ofrezcan. Basta acceso a PyPI y sus descargas para instalar dependencias. La verificación usa repositorios sintéticos. No se requieren claves de modelos. Espera **Environment published**. En la app de Android abre **Codex → Cloud** y selecciona el entorno por nombre en las nuevas tareas. La app no garantiza que quede seleccionado por defecto.
5. Para comprobar la restauración, pide en una nueva tarea de ese entorno «Comprueba graphify --version, cxwiki --help, las instrucciones globales y las 30 skills con python3 ~/.local/share/codex-kit.zip verify». Si una interfaz no descubre las instrucciones de usuario, copia los bloques administrados de ~/.codex/AGENTS.md al AGENTS.md raíz del proyecto solo en esa interfaz, evitando duplicarlos. [Instrucciones de Codex](https://developers.openai.com/codex/guides/agents-md/) y [skills](https://developers.openai.com/codex/skills/).

## Qué se instala

- [Ponytail 5.4.0](https://github.com/DietrichGebert/ponytail/tree/c01848810e995f356b91dfcf5d1d24fa8c5dda67). Principios automáticos en AGENTS.md. La skill completa se reserva para `$ponytail` mediante una política local para ahorrar contexto. Sin hooks ni Node.
- [Graphify 0.9.130](https://github.com/Graphify-Labs/graphify/tree/27692ddcecec0e183315329e8f418a7c1ff62244) desde [graphifyy en PyPI](https://pypi.org/project/graphifyy/0.9.130/). Entorno Python aislado con versiones y hashes fijados. La skill local adapta el CLI a código sin API, extracción semántica, MCP ni hooks. `cxgraph sync` usa el manifiesto de extracción, `cxgraph def X`, `cxgraph callers X` y `cxgraph query "términos"` consultan el resultado. `cxgraph refresh` omite proyectos sin grafo. `cxgraph rebuild` fuerza reconstrucción. Usa .graphifyignore para excluir fuentes sensibles. Los grafos locales pueden contener metadatos de código. No los publiques. La caché se separa por ruta e identidad del checkout. Si la ubicación habitual en `~/.cache/codex-kit/graphs` es de solo lectura, el comando usa una carpeta privada por usuario en `/workspace/scratch` cuando está disponible. Comprueba la ruta con `cxgraph status`. Otra tarea puede necesitar reconstruir el grafo.
- [LLM Wiki](https://transformaciondigital.pe/blogstd/post/memoria-persistente-graphify-llm-wiki/) es un patrón. Esta implementación local usa .codex-wiki/tema.md por proyecto. La lista de páginas funciona como índice y Git aporta historial. En proyectos sin Git trabaja desde su carpeta raíz. `cxwiki find términos` devuelve estado y coincidencias. `cxwiki show tema` lee una página y `cxwiki put tema fuente` la actualiza desde la entrada estándar. Verifica, fusiona y revisa las notas antes de incluirlas en el cambio. El filtro de secretos es parcial. No escribas datos privados ni pegues registros. **Entre tareas se recupera únicamente la memoria incluida en la revisión del repositorio que recibe la nueva tarea.** No hay sincronización externa, auto-commit ni push. Las preferencias comunes residen en las instrucciones globales, sin mezclar proyectos.
- [Matt Pocock Skills 1.3.2](https://github.com/mattpocock/skills/tree/0cf239c83ccd814b53e8d526dd7bef0e9a49aca3). Las 27 skills estables del catálogo de ingeniería y productividad con sus políticas originales. Once admiten selección implícita, entre ellas codebase-design, diagnosing-bugs, tdd y code-review. Las otras 16 requieren petición explícita, incluidas to-spec, wayfinder e improve-codebase-architecture. La planificación ordinaria es adaptativa. Las integraciones de incidencias, subagentes y PR dependen de permisos y configuración de cada proyecto.

## Mantenimiento

El ZIP incluye código legible y licencias. Python 3.12 y uv fueron probados en Linux. También se admite venv con pip si hay ruedas compatibles. Se usan ~/.local/share/codex-kit, ~/.agents/skills, ~/.local/bin y $CODEX_HOME/AGENTS.md. Se conservan las secciones ajenas. El instalador rechaza conflictos de enlaces. Guarda personalizaciones fuera de los bloques gestionados.

```sh
python3 codex-kit.zip status
python3 codex-kit.zip verify
python3 codex-kit.zip disable graph
python3 codex-kit.zip enable graph
python3 codex-kit.zip remove graph
python3 codex-kit.zip install matt
```

Sustituye graph por wiki, matt o ponytail según corresponda. Sin nombre se actúa sobre los cuatro. Tras disable o remove se conserva la preferencia hasta enable. La memoria y las cachés quedan fuera del instalador. Para actualizar, revisa la fuente oficial y su versión, sustituye solo la carpeta correspondiente en una copia descomprimida y ejecuta `python3 . install nombre`. Para Graphify actualiza graph/requirements.in y regenera graph/requirements.txt con `uv pip compile --default-index https://pypi.org/simple --only-binary :all: --generate-hashes graph/requirements.in -o graph/requirements.txt`. Revisa los cambios, prueba y vuelve a publicar la plantilla. Usa un chat nuevo para recibir la revisión.
