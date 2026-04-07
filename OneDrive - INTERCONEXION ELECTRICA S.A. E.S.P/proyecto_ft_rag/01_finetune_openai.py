import argparse
import json
import os
import time
from pathlib import Path

from openai import OpenAI


def load_state(state_path: Path) -> dict:
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {}


def save_state(state_path: Path, state: dict) -> None:
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sube datasets JSONL y crea un fine-tuning job en OpenAI.")
    parser.add_argument("--training", required=True, help="Ruta al training.jsonl")
    parser.add_argument("--validation", required=False, help="Ruta al validation/verification.jsonl")
    parser.add_argument("--model", default="gpt-4.1-mini-2025-04-14", help="Modelo base para fine-tuning")
    parser.add_argument("--suffix", default=None, help="Sufijo opcional del modelo fine-tuned")
    parser.add_argument("--n-epochs", type=int, default=None, help="Número de épocas opcional")
    parser.add_argument("--poll-seconds", type=int, default=20)
    parser.add_argument("--state", default="openai_pipeline_state.json")
    args = parser.parse_args()

    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    state_path = Path(args.state)
    state = load_state(state_path)

    print("Subiendo training file...")
    training_file = client.files.create(
        file=open(args.training, "rb"),
        purpose="fine-tune",
    )
    print(f"training_file_id = {training_file.id}")

    validation_file_id = None
    if args.validation:
        print("Subiendo validation file...")
        validation_file = client.files.create(
            file=open(args.validation, "rb"),
            purpose="fine-tune",
        )
        validation_file_id = validation_file.id
        print(f"validation_file_id = {validation_file_id}")

    payload = {
        "model": args.model,
        "training_file": training_file.id,
        "method": {"type": "supervised"},
    }

    if validation_file_id:
        payload["validation_file"] = validation_file_id
    if args.suffix:
        payload["suffix"] = args.suffix
    if args.n_epochs is not None:
        payload["method"] = {
            "type": "supervised",
            "supervised": {
                "hyperparameters": {
                    "n_epochs": args.n_epochs,
                }
            },
        }

    print("Creando job de fine-tuning...")
    job = client.fine_tuning.jobs.create(**payload)
    print(f"fine_tuning_job_id = {job.id}")

    state.setdefault("fine_tuning", {})
    state["fine_tuning"].update(
        {
            "base_model": args.model,
            "training_file_id": training_file.id,
            "validation_file_id": validation_file_id,
            "job_id": job.id,
            "status": job.status,
        }
    )
    save_state(state_path, state)

    print("Monitoreando job...")
    final_job = job
    while True:
        final_job = client.fine_tuning.jobs.retrieve(job.id)
        print(f"status = {final_job.status}")
        if final_job.status in {"succeeded", "failed", "cancelled"}:
            break
        time.sleep(args.poll_seconds)

    state["fine_tuning"].update(
        {
            "status": final_job.status,
            "fine_tuned_model": getattr(final_job, "fine_tuned_model", None),
            "trained_tokens": getattr(final_job, "trained_tokens", None),
        }
    )
    save_state(state_path, state)

    print("\n=== RESULTADO ===")
    print(f"job_id            : {final_job.id}")
    print(f"status            : {final_job.status}")
    print(f"fine_tuned_model  : {getattr(final_job, 'fine_tuned_model', None)}")
    print(f"trained_tokens    : {getattr(final_job, 'trained_tokens', None)}")
