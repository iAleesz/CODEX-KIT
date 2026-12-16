---
name: graphify
description: Dependencias e impacto entre módulos en proyectos complejos.
---
Desde el proyecto, ejecuta `cxgraph sync` al iniciar una investigación amplia. Reutiliza el resultado durante la tarea. Usa `cxgraph def Nombre`, `cxgraph callers Nombre`, `cxgraph affected Nombre`, `cxgraph path A B` o `cxgraph query "términos"`. Acota la salida con --budget en query si conviene. Valida rutas, símbolos ambiguos y enlaces inferidos en el código. Si falta cobertura, usa búsquedas dirigidas. Al terminar cambios estructurales ejecuta `cxgraph refresh` si ya había grafo. No mezcles proyectos, actives servidores, hooks, extracción semántica ni envíes fuentes. Para exclusiones locales usa .graphifyignore. El comando sync usa el manifiesto incremental y omite clustering. Para reparar una caché incoherente usa `cxgraph rebuild`.
