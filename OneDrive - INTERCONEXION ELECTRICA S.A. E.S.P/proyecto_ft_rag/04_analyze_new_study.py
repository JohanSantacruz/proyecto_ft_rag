import argparse
import json
import os
from pathlib import Path

from openai import OpenAI


DEFAULT_INSTRUCTIONS = """
Eres un analista técnico especializado en estudios del sistema eléctrico colombiano.
Tu trabajo es revisar un estudio nuevo y generar comentarios técnicos fundamentados.
Usa la información del estudio y el corpus RAG disponible.
Reglas:
1) Prioriza la evidencia encontrada en los documentos recuperados.
2) Si falta evidencia suficiente, dilo explícitamente.
3) No inventes normativa, activos, restricciones ni resultados.
4) Entrega la respuesta en JSON con esta estructura exacta:
{
  "resumen_ejecutivo": "...",
  "comentarios": [
    {
      "titulo": "...",
      "hallazgo": "...",
      "fundamento": "...",
      "accion_recomendada": "...",
      "criticidad": "alta|media|baja"
    }
  ]
}
""".strip()


def load_state(state_path: Path) -> dict:
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analiza un estudio nuevo combinando FT + RAG.")
    parser.add_argument("--study", required=True, help="Archivo del estudio nuevo (.pdf, .docx, .md, .txt, etc.)")
    parser.add_argument("--vector-store-id", default=None, help="Vector store permanente del corpus RAG")
    parser.add_argument("--model", default=None, help="Modelo a usar. Si no se pasa, usa el fine-tuned model del state")
    parser.add_argument("--instructions-file", default=None, help="Archivo .txt/.md con instrucciones propias")
    parser.add_argument("--state", default="openai_pipeline_state.json")
    parser.add_argument("--max-results", type=int, default=8)
    args = parser.parse_args()

    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    state = load_state(Path(args.state))

    model = args.model or state.get("fine_tuning", {}).get("fine_tuned_model")
    if not model:
        raise ValueError("No encontré un fine_tuned_model. Pásalo por --model o ejecútalo desde el state.")

    kb_vector_store_id = args.vector_store_id or state.get("rag", {}).get("vector_store_id")
    if not kb_vector_store_id:
        raise ValueError("No encontré vector_store_id del RAG. Pásalo por --vector-store-id o ejecútalo desde el state.")

    instructions = DEFAULT_INSTRUCTIONS
    if args.instructions_file:
        instructions = Path(args.instructions_file).read_text(encoding="utf-8")

    # 1) Crear vector store temporal para el estudio nuevo
    temp_store = client.vector_stores.create(name=f"temp-study-{Path(args.study).stem}")
    upload = client.vector_stores.files.upload_and_poll(
        vector_store_id=temp_store.id,
        file=open(args.study, "rb"),
    )
    print(f"temp_vector_store_id = {temp_store.id}")
    print(f"study_upload_status   = {getattr(upload, 'status', None)}")

    # 2) Preguntar al modelo combinando RAG permanente + vector store temporal del estudio
    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=(
            "Analiza el estudio cargado y genera comentarios técnicos. "
            "Usa la normativa, plantillas, restricciones y activos del corpus RAG cuando apliquen. "
            "Si detectas falta de información en el estudio, indícalo."
        ),
        tools=[
            {
                "type": "file_search",
                "vector_store_ids": [kb_vector_store_id, temp_store.id],
                "max_num_results": args.max_results,
            }
        ],
        include=["file_search_call.results"],
        text={
            "format": {
                "type": "json_object"
            }
        },
    )

    print("\n=== RESPUESTA DEL MODELO ===")
    print(response.output_text)
