# Resultados en el ordenador de esta tarea

Se usaron Python 3.12.14, Codex CLI 0.172.0-alpha.2 y Graphify 0.9.130. El SHA-256 de la rueda de Graphify fue `2c591e202f0b90f5f48cd29243ecbd064673795af09d38e911c3747d38b24846`. Los archivos Python de la rueda coincidieron con los de la revisión oficial consultada. El instalador usa 31 paquetes binarios contando Graphify. Se conservaron los archivos de configuración previos.

- Dos procesos nuevos de Codex app-server detectaron las 30 skills con skills/list, sin duplicados ni errores. Dos ejecuciones efímeras de Codex CLI con proveedor simulado en localhost permitieron comparar el texto de entrada y confirmar la incorporación de las instrucciones. No se llamó a un modelo ni se midió su obediencia.
- Dos proyectos sintéticos con una página del mismo nombre conservaron datos y grafos distintos. Una página actualizada reemplazó el hecho anterior y se recuperó desde un clon Git local en otro proceso. Una escritura idéntica se omitió. Se rechazaron una clave ficticia, una ruta de escape y un enlace simbólico.
- Un primer análisis extrajo 40 archivos. Al repetirlo quedaron 40 sin cambios y se conservó la fecha del grafo. Tras una modificación se extrajo 1 y se reutilizaron 39. Una eliminación posterior retiró el símbolo sin volver a extraer los otros 39. Una ejecución tardó respectivamente 0,646 s, 0,467 s, 0,655 s y 0,642 s. El menor trabajo de análisis no garantiza menor tiempo total.
- Se instaló dos veces el ZIP en un HOME temporal con instrucciones previas. Se desactivó y reactivó cada componente, verificando el mismo SHA-256 del AGENTS.md combinado. La desinstalación conservó las reglas ajenas y la página de memoria. Se reactivó la wiki y recuperó el texto.

## Contexto medido

Conteo local con tiktoken 0.14.0 y o200k_base. En el ejemplo sintético de verify.py, los 40 archivos de Python sumaban 5.728 tokens de texto. Para encontrar quién llama a net_price, la salida de rg -n net_price sobre Python ocupó 31 tokens y la de cxgraph callers net_price, 10 con el grafo ya preparado. Son salidas distintas, una búsqueda literal devuelve también la definición. No se contabilizan comandos ni creación del grafo en esos dos valores.

El texto de los mensajes de entrada de una sesión CLI mínima pasó de 4.175 a 5.148 tokens en una comparación con la misma solicitud y hogares de prueba limpios. La diferencia de 973 incluye reglas y descripciones visibles. La primera configuración del kit daba unos 5.319. Se acortaron reglas y se reservó la carga completa de Ponytail para peticiones explícitas. Una búsqueda pequeña por sí sola no compensa ese coste. No se midieron tokens facturados, caché del proveedor, créditos ni cuota. No hay base para afirmar un ahorro neto general.

Las pruebas verifican el ordenador actual, procesos nuevos y un clon local. No se publicó una plantilla, no se probó otro chat Cloud independiente ni se vinculó un repositorio del usuario. La lectura y actualización por parte del agente dependen de que el cliente entregue las instrucciones y de que el agente las siga.

## Verificación con estado de Codex de solo lectura

Desde la raíz del kit instalado, en Linux con Bubblewrap disponible, ejecuta

```sh
estado="${CODEX_HOME:-$HOME/.codex}"
bwrap --bind / / --dev /dev --ro-bind "$estado" "$estado" \
  --ro-bind "$HOME/.cache" "$HOME/.cache" python3 -B . verify
```

En Cloud, la prueba pasó con ambos directorios montados en solo lectura. Cada proceso de `codex app-server` usó un `CODEX_HOME` temporal independiente y conservó `HOME` para descubrir las 30 skills de usuario. El resultado comprueba el descubrimiento de las skills en una CLI limpia. El catálogo del chat y las preferencias guardadas de la cuenta se verifican por separado.
