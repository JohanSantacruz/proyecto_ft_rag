import argparse
import json
import os
from pathlib import Path

from openai import OpenAI


def load_state(state_path: Path) -> dict:
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {}


def save_state(state_path: Path, state: dict) -> None:
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agrega nuevos archivos al vector store RAG existente.")
    parser.add_argument("--vector-store-id", default=None, help="Si no se pasa, se toma del state")
    parser.add_argument("--state", default="openai_pipeline_state.json")
    parser.add_argument("files", nargs="+", help="Nuevos archivos a agregar al RAG")
    args = parser.parse_args()

    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    state_path = Path(args.state)
    state = load_state(state_path)

    vector_store_id = args.vector_store_id or state.get("rag", {}).get("vector_store_id")
    if not vector_store_id:
        raise ValueError("No encontré vector_store_id. Pásalo por --vector-store-id o crea primero el RAG.")

    state.setdefault("rag", {})
    state["rag"].setdefault("files", [])

    for file_path in args.files:
        path = Path(file_path)
        print(f"Subiendo {path.name} a {vector_store_id}...")
        res = client.vector_stores.files.upload_and_poll(
            vector_store_id=vector_store_id,
            file=open(path, "rb"),
        )
        item = {
            "local_path": str(path),
            "filename": path.name,
            "vector_store_file_id": getattr(res, "id", None),
            "status": getattr(res, "status", None),
            "file_id": getattr(res, "file_id", None),
        }
        state["rag"]["files"].append(item)
        print(f"  status = {item['status']}")

    save_state(state_path, state)
    print("Archivos agregados correctamente.")
