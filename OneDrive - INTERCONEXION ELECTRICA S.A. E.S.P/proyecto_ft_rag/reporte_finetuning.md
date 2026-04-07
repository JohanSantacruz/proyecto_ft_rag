# Reporte de preparación para fine-tuning

Archivo origen: `conceptos.jsonl`

## Criterios aplicados
- Se conservaron únicamente comentarios técnicos de las secciones `1.1` y `1.2`.
- Se excluyeron encabezados/introducciones repetitivas y cierres no sustantivos, por ejemplo:
  - `El estudio entregado por el promotor...`
  - encabezados que terminan en `:`
  - cierres tipo `Finalmente, se informa...`
- La partición se hizo por `sc_id` para evitar fuga de información entre entrenamiento y validación.
- En entrenamiento se limitó a 12 ejemplos por plantilla normalizada para no sobreponderar boilerplate repetido.

## Tamaños
- Registros originales: 27,810
- Registros filtrados: 15,022
- Estudios únicos filtrados: 421
- Ejemplos de entrenamiento: 12,168
- Ejemplos de verificación/validación: 1,464
- Estudios en entrenamiento: 379
- Estudios en verificación/validación: 42

## Formato de salida
Cada línea quedó en formato chat-compatible para SFT de OpenAI:
- `system`: instrucción estable
- `user`: contexto estructurado del comentario
- `assistant`: comentario final objetivo

## Observación importante
Con el archivo disponible, la tarea más defendible para fine-tuning es **redacción/normalización de comentario técnico** a partir de un insumo estructurado.  
Para entrenamiento generativo más fuerte a partir de estudios completos, luego conviene construir ejemplos donde el `user` contenga extractos reales del estudio, tablas, resultados y evidencia normativa, no solo el comentario final.
