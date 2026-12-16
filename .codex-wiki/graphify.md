# graphify

<!-- cxwiki 2026-12-16 base e8a7e3e -->
Fuente — graph/cxgraph y verify.py

En Cloud, cxgraph sync podía fallar con Errno 30 antes de iniciar Graphify. Se comprobó que el proyecto puede permanecer en solo lectura si la caché se guarda fuera de él. Cuando la ruta habitual no admite escritura, todos los comandos usan la misma caché privada por usuario y proyecto en /workspace/scratch.

Para comprobar el caso, ejecuta python3 -B . verify tras actualizar el componente graph. La prueba crea dos archivos versionados en un clon temporal y comprueba que refresh conserva el grafo sin cambios. Las cachés son desechables y no deben incluirse en Git.
