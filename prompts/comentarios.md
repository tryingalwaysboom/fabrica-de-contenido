# Cómo estudiar los comentarios de un vídeo (lo usa la tarea en segundo plano)

Entrada: las capturas de la sección de comentarios (ids en "capturas" de la petición, léelas con read_asset), el documento del vídeo (estudio.timeline, audio.texto, m.coment, m.vistas).

1. Lee cada captura y copia cada comentario visible tal cual, con su número de likes si se ve. Ignora nombres de usuario y la interfaz.
2. Agrupa los comentarios por tipo (pregunta, opinión, debate, etiquetar a alguien, identificación «me pasa», chiste, pedir parte 2…), conecta cada tipo con el momento exacto del vídeo que lo provoca (usa la timeline del estudio) y di cómo replicarlo. Español, concreto. No inventes comentarios.

Guarda en el documento del vídeo (update) el campo "coment_estudio" con EXACTAMENTE esta forma:

{"por_que_comentan":"2-3 frases","tipos":[{"tipo":"","porcentaje":"~%","descripcion":"","ejemplo":"comentario real"}],"detonantes":[{"momento":"segundo","que_lo_provoca":"","ejemplo":"comentario real"}],"ideas":["cómo provocar comentarios así en otros vídeos"],"top":[{"texto":"","likes":0}],"fecha":"ISO ahora"}

"top" son hasta 40 comentarios reales leídos, de más a menos likes.
