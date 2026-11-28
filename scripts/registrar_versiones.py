
# Registro formal de versiones del modelo - Fase III

import numpy as np
from mlflow.models import infer_signature

import json
import hashlib
import subprocess
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn

from mlflow import MlflowClient
from sklearn.base import clone

ROOT = Path(__file__).resolve().parents[1]

DATASET = ROOT / "training" / "data.json"
BASE_MODEL = ROOT / "model" / "intent_model.joblib"
BASE_METRICS = ROOT / "model" / "metricas_evaluacion.json"
OPT_REPORT = ROOT / "model" / "optimizacion.json"

REGISTRY_NAME = "nakashima-intents"

db_path = (ROOT / "mlflow.db").as_posix()

mlflow.set_tracking_uri(f"sqlite:///{db_path}")
mlflow.set_experiment("Clinica-Nakashima-Fase-III")

client = MlflowClient()

# Recuperar el modelo original y sus resultados
artefacto = joblib.load(BASE_MODEL)
modelo_base = artefacto["pipeline"]

metricas_base = json.loads(
    BASE_METRICS.read_text(encoding="utf-8")
)

optimizacion = json.loads(
    OPT_REPORT.read_text(encoding="utf-8")
)

mejor = optimizacion["mejor_configuracion"]

datos = json.loads(
    DATASET.read_text(encoding="utf-8")
)["ejemplos"]

ejemplos = [
    (texto, categoria)
    for categoria, textos in datos.items()
    for texto in textos
]

x, y = zip(*ejemplos)

data_hash = hashlib.sha256(
    DATASET.read_bytes()
).hexdigest()

if optimizacion["dataset_sha256"] != data_hash:
    raise ValueError("El dataset cambio desde la optimizacion")

commit = subprocess.check_output(
    ["git", "rev-parse", "HEAD"],
    cwd=ROOT,
    text=True
).strip()

git_dirty = bool(subprocess.check_output(
    ["git", "status", "--porcelain"],
    cwd=ROOT,
    text=True
).strip())

# Entrenar el candidato con los datos completos
modelo_candidato = clone(modelo_base)

modelo_candidato.set_params(
    clf__C=mejor["C"],
    tfidf__ngram_range=tuple(mejor["ngram_range"])
)

modelo_candidato.fit(list(x), list(y))


def registrar(modelo, alias, metricas):

    with mlflow.start_run(
        run_name=f"Registro-{alias}"
    ) as run:

        mlflow.log_params({
            "C": modelo.named_steps["clf"].C,
            "ngram_range": str(
                modelo.named_steps["tfidf"].ngram_range
            ),
            "ejemplos_modelo_final": len(x)
        })

        mlflow.log_metrics(metricas)

        mlflow.set_tags({
            "git_commit": commit,
            "git_dirty": str(git_dirty),
            "dataset_sha256": data_hash,
            "tipo_datos": "sinteticos",
            "estado": alias,
            "origen_metricas": "Evaluacion previa 75/25"
        })

        # Definir explicitamente la firma del modelo
        ejemplo = np.array([
            "Quiero agendar una cita",
            "Cual es el horario?"
        ])

        firma = infer_signature(
            ejemplo,
            modelo.predict(ejemplo)
        )

        info = mlflow.sklearn.log_model(
            sk_model=modelo,
            name="modelo",
            signature=firma,
            input_example=ejemplo
        )

        version = mlflow.register_model(
            model_uri=info.model_uri,
            name=REGISTRY_NAME
        )

        client.set_registered_model_alias(
            REGISTRY_NAME,
            alias,
            version.version
        )

        client.set_model_version_tag(
            REGISTRY_NAME,
            version.version,
            "estado",
            alias
        )

        print(
            f"Modelo: {REGISTRY_NAME} | "
            f"Version: {version.version} | "
            f"Alias: {alias}"
        )

        return {
            "version": version.version,
            "alias": alias,
            "run_id": run.info.run_id,
            "metricas_evaluacion": metricas
        }


# Registrar el modelo base
base = registrar(
    modelo_base,
    "baseline",
    {
        "accuracy": metricas_base["accuracy"],
        "f1_macro": metricas_base["f1_macro"],
        "recall_clinico": metricas_base[
            "reporte_por_clase"
        ]["consulta_clinica"]["recall"]
    }
)

# Registrar el candidato
candidato = registrar(
    modelo_candidato,
    "candidate",
    optimizacion["evaluacion_prueba"]
)

reporte = {
    "modelo": REGISTRY_NAME,
    "dataset_sha256": data_hash,
    "git_commit": commit,
    "git_dirty": git_dirty,
    "baseline": base,
    "candidato": candidato,
    "modelo_desplegado_modificado": False
}

salida = ROOT / "model" / "registro_versiones.json"

salida.write_text(
    json.dumps(reporte, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print("\nRegistro de versiones completado.")
print("Reporte:", salida)
print("El modelo operativo permanece sin cambios.")
