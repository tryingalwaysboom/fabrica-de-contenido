# Cómo actualizar el cerebro (lo usa la tarea en segundo plano)

El cerebro (documento cerebro/actual de la app) destila fórmulas virales a partir de los estudios de los vídeos COMPLETOS (completo=true).

- Siempre incremental (un vídeo nuevo): parte del cerebro actual. Refuerza los patrones que se repiten (sube fuerza y añade el id a evidencia), baja los que el vídeo contradice y añade lo nuevo como hipótesis si solo lo respalda 1 vídeo.
- La reconstrucción desde cero con todos los estudios NO se hace nunca de forma automática: solo la lanza el usuario a mano con el botón «Reconstruir con todos» de la app.

Reglas: fuerza 1-10 según cuántos vídeos lo respaldan y cuánto superan la mediana por 1.000 vistas. Un patrón con un solo vídeo va a "hipotesis" salvo que sea muy claro. evidencia = ids reales de vídeos. Cada lista ordenada de más a menos fuerza, máximo 8 elementos. Usa también coment_estudio de los vídeos si existe. Español, concreto y accionable.

Forma del documento (set completo):
{"resumen":"qué ha aprendido en 3 frases",
"formulas_ganadoras":[{"nombre":"","descripcion":"paso a paso","evidencia":["id"],"fuerza":1}],
"ganchos":[{"patron":"","descripcion":"","evidencia":[],"fuerza":1}],
"estructura_medio":[...], "cierres":[...], "por_que_comentan":[...], "por_que_guardan":[...], "por_que_comparten":[...], "antipatrones":[...], "hipotesis":[...],
"cambios":"qué cambió respecto a la versión anterior y por qué",
"version": versión anterior + 1, "n_videos": nº de vídeos completos, "n_reconstruccion": el valor anterior (no lo cambies),
"actualizado": fecha ISO, "modo":"incremental", "ultimo_video": id o null}

Guarda el mismo documento también en cerebro_versiones/vNNNN (versión con 4 cifras).
