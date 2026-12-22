# Cómo estudiar un vídeo (lo usa la tarea en segundo plano)

Entrada: las hojas de fotogramas del vídeo (procesados/<id>/hoja-XX.jpg, un fotograma cada 0,3 s, 16 por hoja, con el segundo marcado arriba a la izquierda), su datos.json (métricas, descripción, música, transcripción con tiempos), el documento del vídeo en la app (nicho, coment_estudio si existe) y el cerebro actual (cerebro/actual).

Mira TODAS las hojas, en orden, una por una. No inventes nada que no se vea ni se oiga.

DATOS EXACTOS: el campo "medidas" (en datos.json o en el documento del vídeo) está medido por máquina y manda sobre lo que creas ver: "cortes" son los segundos exactos de cada cambio de plano (en las hojas, los fotogramas con borde y etiqueta ROJOS son el primero tras un corte), "texto_pantalla" es el texto leído por OCR con su segundo y zona (corrige solo errores evidentes de lectura), "habla" da cuándo empieza la voz y su ritmo, y "volumen" el volumen por segundo y los silencios. Usa estos números tal cual en el gancho, la timeline y "cambios_plano"; no los estimes. Las hojas sirven para lo que no se mide: qué se ve, encuadre, expresiones, animaciones y gráficos.

1. Desglose: recorre los fotogramas y anota cada cambio: plano y encuadre, zoom o movimiento, texto en pantalla EXACTO y cómo se anima (palabra a palabra, pop, color resaltado), personajes y expresiones, elementos gráficos (notificaciones, chats, stickers), transiciones, y lo que se dice en ese momento (de la transcripción). Agrupa fotogramas casi iguales seguidos en un solo rango. Cuenta los cortes de plano.
2. Métricas por cada 1.000 vistas (likes, comentarios, compartidos, guardados) y compáralas con la mediana de los demás vídeos completos de la app.
3. Compara con lo que ya sabe el cerebro: qué confirma, contradice o añade.

Escribe en español, concreto, citando segundos y textos exactos. El resultado es un objeto JSON con EXACTAMENTE esta forma (es el campo "estudio" del documento):

{"categoria":"una de: Storytime animado | Serie por partes | Terror y misterio | Tutorial práctico | Salud, cuerpo y belleza | Datos curiosos | Historia y geografía | Relaciones y social | Humor y sketch | Retos y recopilaciones | Recetas y comida | Motivación y reflexión | Tecnología e IA | Otros","resumen":"2 frases de qué es el vídeo","formato":"POV, tutorial, storytime, sketch…","emocion_principal":"",
"gancho":{"segundos":"0-?s","visual":"","texto_pantalla":"texto exacto","tecnica":"nombre corto","por_que_funciona":"","nota":1},
"desarrollo":{"estructura":"","cambios_plano":"nº de cortes y cada cuántos segundos, de medidas","trucos_retencion":[""],"textos_y_animaciones":""},
"cierre":{"tipo":"","loop":"sí/no y cómo","cta":"","por_que":""},
"timeline":[{"t":"0.0-0.9s","pasa":"","texto":"texto exacto en pantalla","plano":"","animacion":"","dice":"","funcion":"gancho/contexto/tension/giro/recompensa/cta"}],
"audio":{"tono_voz":"","frase_gancho":"","guion":"","musica":""},
"engagement":{"por_que_comentan":"","por_que_guardan":"","por_que_comparten":"","por_que_like":"","metrica_destacada":"la métrica más fuerte vs la mediana y su causa"},
"disparadores":["curiosidad, identificación, polémica…"],
"formula":"1-3 frases replicables a otro nicho",
"plantilla":{"gancho":"","desarrollo":"","cierre":""},
"aprendizajes":["regla corta y accionable"],
"vs_cerebro":""}

"gancho.nota" es un número del 1 al 10. "categoria" es exactamente una de la lista (la que mejor describa el tipo de vídeo); copia también ese valor al campo "categoria" del documento del vídeo si está vacío.
