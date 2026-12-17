# verificacion

<!-- cxwiki 2026-12-17 base 9adb028 -->
Fuente — verify.py y PRUEBAS.md

Si el verificador pierde la conexión en initialize al montar ~/.codex en solo lectura, comprueba el inicio de codex app-server. Redirigir solo SQLite resultó insuficiente porque la CLI también abre installation_id para escritura.

Cada proceso de comprobación usa su propio CODEX_HOME temporal y mantiene HOME para descubrir ~/.agents/skills. El rastreo confirmó dos directorios de bases de datos distintos y su eliminación al terminar. La prueba mide el descubrimiento en la CLI aislada. La activación en el chat se comprueba por separado.
