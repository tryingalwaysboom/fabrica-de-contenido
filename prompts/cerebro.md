# Cómo actualizar el cerebro (lo usa la tarea en segundo plano)

El cerebro (documento cerebro/actual de la app) destila fórmulas virales a partir de los estudios de los vídeos COMPLETOS (completo=true).

- Incremental (un vídeo nuevo): parte del cerebro actual. Refuerza los patrones que se repiten (sube fuerza y añade el id a evidencia), baja los que el vídeo contradice y añade lo nuevo como hipótesis si solo lo respalda 1 vídeo.
- Reconstrucción (desde cero con todos los estudios): se hace en lugar de la incremental cuando hay al menos 10 vídeos completos y n_videos − n_reconstruccion del cerebro actual llega a 10 o más.

Reglas: fuerza 1-10 según cuántos vídeos lo respaldan y cuánto superan la mediana por 1.000 vistas. Un patrón con un solo vídeo va a "hipotesis" salvo que sea muy claro. evidencia = ids reales de vídeos. Cada lista ordenada de más a menos fuerza, máximo 8 elementos. Usa también coment_estudio de los vídeos si existe. Español, concreto y accionable.

Forma del documento (set completo):
{"resumen":"qué ha aprendido en 3 frases",
"formulas_ganadoras":[{"nombre":"","descripcion":"paso a paso","evidencia":["id"],"fuerza":1}],
"ganchos":[{"patron":"","descripcion":"","evidencia":[],"fuerza":1}],
"estructura_medio":[...], "cierres":[...], "por_que_comentan":[...], "por_que_guardan":[...], "por_que_comparten":[...], "antipatrones":[...], "hipotesis":[...],
"cambios":"qué cambió respecto a la versión anterior y por qué",
"version": versión anterior + 1, "n_videos": nº de vídeos completos, "n_reconstruccion": n_videos si es reconstrucción, si no el valor anterior,
"actualizado": fecha ISO, "modo":"incremental" o "reconstruccion", "ultimo_video": id o null}

Guarda el mismo documento también en cerebro_versiones/vNNNN (versión con 4 cifras).
