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
    parser = argparse.ArgumentParser(description="Crea un vector store y sube el corpus RAG.")
    parser.add_argument("--name", default="corpus-rag-estudios-tecnicos")
    parser.add_argument("--state", default="openai_pipeline_state.json")
    parser.add_argument("files", nargs="+", help="Archivos .md/.json/.txt/.pdf/.docx a subir al vector store")
    args = parser.parse_args()

    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    state_path = Path(args.state)
    state = load_state(state_path)

    vector_store = client.vector_stores.create(name=args.name)
    print(f"vector_store_id = {vector_store.id}")

    uploaded = []
    for file_path in args.files:
        path = Path(file_path)
        print(f"Subiendo {path.name}...")
        res = client.vector_stores.files.upload_and_poll(
            vector_store_id=vector_store.id,
            file=open(path, "rb"),
        )
        uploaded.append(
            {
                "local_path": str(path),
                "filename": path.name,
                "vector_store_file_id": getattr(res, "id", None),
                "status": getattr(res, "status", None),
                "file_id": getattr(res, "file_id", None),
            }
        )
        print(f"  status = {getattr(res, 'status', None)}")

    state.setdefault("rag", {})
    state["rag"].update(
        {
            "vector_store_id": vector_store.id,
            "vector_store_name": args.name,
            "files": uploaded,
        }
    )
    save_state(state_path, state)

    print("\n=== RESULTADO ===")
    print(f"vector_store_id = {vector_store.id}")
    for item in uploaded:
        print(f"- {item['filename']}: {item['status']}")
