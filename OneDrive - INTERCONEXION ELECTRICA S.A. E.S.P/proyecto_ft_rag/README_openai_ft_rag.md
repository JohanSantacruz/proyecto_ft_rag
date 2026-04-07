# Pipeline FT + RAG en OpenAI

## 1) Fine-tuning

```bash
export OPENAI_API_KEY="tu_api_key"
python 01_finetune_openai.py \
  --training training_finetuning.jsonl \
  --validation validation_finetuning.jsonl \
  --model gpt-4.1-mini-2025-04-14 \
  --suffix comentarios-tecnicos
```

Eso crea el job y deja el `fine_tuned_model` en `openai_pipeline_state.json`.

## 2) Construir RAG

Sube tus `.md`, `.json`, `.txt`, `.pdf`, `.docx`, etc. ya convertidos para RAG.

```bash
python 02_build_rag_vector_store.py \
  subestaciones.md transformadores.md lineas.md cortocircuitos.md proyectos.md restricciones.md
```

## 3) Agregar nuevos archivos al RAG permanente

```bash
python 03_add_files_to_rag.py nueva_normativa.md nueva_plantilla.md
```

## 4) Analizar un estudio nuevo

```bash
python 04_analyze_new_study.py --study estudio_nuevo.pdf
```

Ese script crea un vector store temporal para el estudio y consulta al modelo usando:
- el vector store permanente con normativa/plantillas/restricciones/activos
- el vector store temporal con el estudio puntual

## 5) Dónde va el prompt

Hay dos sitios:
- `instructions`: reglas estables del sistema
- `input`: pedido puntual de cada corrida

Si quieres, puedes reemplazar `DEFAULT_INSTRUCTIONS` por un archivo propio usando:

```bash
python 04_analyze_new_study.py --study estudio_nuevo.pdf --instructions-file prompt_maestro.md
```
