
# Registro de experimentos con MLflow - Fase III

import json
import hashlib
import subprocess
import sys
from pathlib import Path

import joblib
import mlflow

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "model" / "intent_model.joblib"
METRICS = ROOT / "model" / "metricas_evaluacion.json"
DATASET = ROOT / "training" / "data.json"

# Base de datos local para el seguimiento
db_path = (ROOT / "mlflow.db").as_posix()
mlflow.set_tracking_uri(f"sqlite:///{db_path}")
mlflow.set_experiment("Clinica-Nakashima-Fase-III")


def main():

    # Identificar la version del codigo
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        text=True
    ).strip()

    cambios = subprocess.check_output(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        text=True
    ).strip()

    # Identificar la version de los datos
    data_hash = hashlib.sha256(
        DATASET.read_bytes()
    ).hexdigest()

    # Ejecutar el entrenamiento original
    subprocess.run(
        [sys.executable, str(ROOT / "training" / "train.py")],
        cwd=ROOT,
        check=True
    )

    # Recuperar las metricas generadas
    metricas = json.loads(
        METRICS.read_text(encoding="utf-8")
    )

    artefacto = joblib.load(MODEL)
    pipeline = artefacto["pipeline"]

    with mlflow.start_run(run_name="Modelo-base-v1") as run:

        # Parametros del modelo
        mlflow.log_params({
            "algoritmo": metricas["algoritmo"],
            "random_state": metricas["random_state"],
            "ejemplos_totales": metricas["ejemplos_totales"],
            "ejemplos_entrenamiento":
                metricas["ejemplos_entrenamiento"],
            "ejemplos_prueba":
                metricas["ejemplos_prueba"],
            "C": pipeline.named_steps["clf"].C,
            "ngram_range":
                str(pipeline.named_steps["tfidf"].ngram_range)
        })

        # Metricas de evaluacion
        mlflow.log_metrics({
            "accuracy": metricas["accuracy"],
            "f1_macro": metricas["f1_macro"],
            "baseline_accuracy":
                metricas["baseline_mayoria_accuracy"],
            "baseline_f1_macro":
                metricas["baseline_mayoria_f1_macro"]
        })

        # Metricas de seguridad y desempeño
        reporte = metricas["reporte_por_clase"]

        mlflow.log_metric(
            "recall_clinico",
            reporte["consulta_clinica"]["recall"]
        )

        # Trazabilidad del experimento
        mlflow.set_tags({
            "proyecto": "Clinica Nakashima",
            "fase": "III",
            "version_modelo": "1.0.0",
            "git_commit": commit,
            "git_dirty": str(bool(cambios)),
            "dataset_sha256": data_hash,
            "tipo_datos": "sinteticos",
            "entorno": "experimental"
        })

        # Guardar archivos del experimento
        mlflow.log_artifact(str(MODEL))
        mlflow.log_artifact(str(METRICS))
        mlflow.log_artifact(str(DATASET))

        print("\nRegistro MLflow completado.")
        print("Run ID:", run.info.run_id)
        print("Accuracy:", metricas["accuracy"])
        print("F1 macro:", metricas["f1_macro"])
        print("Dataset SHA256:", data_hash)
        print("Git commit:", commit)


if __name__ == "__main__":
    main()
