# Cómo actualizar el cerebro (lo usa la tarea en segundo plano)

El cerebro (documento cerebro/actual de la app) destila fórmulas virales a partir de los estudios de los vídeos COMPLETOS (completo=true).

- El cerebro GENERAL no se toca nunca de forma automática: solo se reconstruye cuando el usuario lo pide con el botón «Reconstruir con todos» de la app (petición "reconstruir" con categoria null).

Objetivo: encontrar lo que TIENEN EN COMÚN los vídeos virales. Cada patrón dice en cuántos vídeos aparece ("en X de N") y se ordena por ese número: lo que comparten 7 de cada 10 o más va arriba como regla; lo que es de un solo vídeo es una hipótesis. Usa los números de "medidas" de los vídeos (cortes, primer texto, palabras del gancho, ritmo de habla…) para escribir reglas con cifras exactas, por ejemplo "primer texto antes de 0,5 s (en 41 de 52)". Nunca des un porcentaje o cifra que no salga de contar los vídeos.

Reglas: fuerza 1-10 según cuántos vídeos lo respaldan y cuánto superan la mediana por 1.000 vistas. Un patrón con un solo vídeo va a "hipotesis" salvo que sea muy claro. evidencia = ids reales de vídeos. Cada lista ordenada de más a menos fuerza, máximo 8 elementos. Usa también coment_estudio de los vídeos si existe. Español, concreto y accionable.

Forma del documento (set completo):
{"resumen":"qué ha aprendido en 3 frases",
"formulas_ganadoras":[{"nombre":"","descripcion":"paso a paso, con cifras medidas","en_comun":"X de N","evidencia":["id"],"fuerza":1}],
"ganchos":[{"patron":"","descripcion":"","en_comun":"X de N","evidencia":[],"fuerza":1}],
"estructura_medio":[...], "cierres":[...], "por_que_comentan":[...], "por_que_guardan":[...], "por_que_comparten":[...], "antipatrones":[...], "hipotesis":[...],
"cambios":"qué cambió respecto a la versión anterior y por qué",
"version": versión anterior + 1, "n_videos": nº de vídeos completos, "n_reconstruccion": el valor anterior (no lo cambies),
"actualizado": fecha ISO, "modo":"incremental", "ultimo_video": id o null}

Guarda el mismo documento también en cerebro_versiones/vNNNN (versión con 4 cifras).


## Cerebros por categoría (colección cerebros_cat)

Además del general, cada categoría con 8 o más vídeos completos tiene su propio cerebro en cerebros_cat/<clave>, donde la clave es el nombre de la categoría en minúsculas, sin tildes y con guiones (ej. "Salud, cuerpo y belleza" → "salud-cuerpo-y-belleza"). Con menos de 8 vídeos no se crea: sacaría conclusiones por casualidad.

- Recoge SOLO lo propio de esa categoría: lo que la diferencia del cerebro general o lo que en ella funciona distinto. No copies las reglas generales.
- Misma forma que el general (sin n_reconstruccion de otro), y además: "categoria": nombre exacto, "vs_general": "en qué se diferencia de las reglas generales", "n_videos": completos de la categoría.
- "en X de N": N son los vídeos completos de esa categoría.
- Si la categoría llega a 8 y aún no tiene cerebro, créalo con todos sus estudios (modo "creacion").
- Después se actualiza sola CADA 10 VÍDEOS: cuando la categoría tiene 10 o más vídeos completos más que el "n_videos" de su cerebro, reconstrúyelo con todos sus estudios (modo "auto10"). No lo actualices vídeo a vídeo.
- El usuario también puede reconstruirlo cuando quiera con el botón de la app (petición "reconstruir" con esa categoria).
- En todos los casos, "n_videos" = completos de la categoría usados y "n_reconstruccion" = n_videos.
