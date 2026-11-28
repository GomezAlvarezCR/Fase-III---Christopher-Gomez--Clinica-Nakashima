
# Optimizacion del modelo - Proyecto Fase III
import json
import hashlib
import subprocess
import time
from pathlib import Path

import numpy as np
import mlflow

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_validate
)
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    recall_score,
    make_scorer
)
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "training" / "data.json"
REPORT = ROOT / "model" / "optimizacion.json"

# Utilizar el mismo almacenamiento de MLflow
db_path = (ROOT / "mlflow.db").as_posix()
mlflow.set_tracking_uri(f"sqlite:///{db_path}")
mlflow.set_experiment("Clinica-Nakashima-Fase-III")

# Cargar los datos originales
datos = json.loads(
    DATASET.read_text(encoding="utf-8")
)["ejemplos"]

ejemplos = [
    (texto, categoria)
    for categoria, textos in datos.items()
    for texto in textos
]

x, y = zip(*ejemplos)

# Conservar la particion original
x_train, x_test, y_train, y_test = train_test_split(
    list(x),
    list(y),
    test_size=0.25,
    random_state=42,
    stratify=list(y)
)

configuraciones = [
    ("V1-Baseline-C6", 6.0, (2, 5)),
    ("V2-C1", 1.0, (2, 5)),
    ("V3-C3", 3.0, (2, 5)),
    ("V4-Ngram-2-4", 6.0, (2, 4)),
    ("V5-Ngram-3-6", 6.0, (3, 6)),
    ("V6-C10", 10.0, (2, 5))
]

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

metricas_cv = {
    "accuracy": "accuracy",
    "f1_macro": "f1_macro",
    "recall_clinico": make_scorer(
        recall_score,
        labels=["consulta_clinica"],
        average="macro",
        zero_division=0
    )
}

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

data_hash = hashlib.sha256(
    DATASET.read_bytes()
).hexdigest()

resultados = []


def crear_modelo(c, ngram):
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            strip_accents="unicode",
            lowercase=True,
            analyzer="char_wb",
            ngram_range=ngram,
            sublinear_tf=True
        )),
        ("clf", LogisticRegression(
            max_iter=3000,
            C=c,
            random_state=42
        ))
    ])


# Comparar las configuraciones mediante CV
for nombre, c, ngram in configuraciones:

    modelo = crear_modelo(c, ngram)

    inicio = time.perf_counter()

    scores = cross_validate(
        modelo,
        x_train,
        y_train,
        cv=cv,
        scoring=metricas_cv,
        error_score="raise"
    )

    duracion = time.perf_counter() - inicio

    resultado = {
        "experimento": nombre,
        "C": c,
        "ngram_range": list(ngram),
        "cv_accuracy": float(
            np.mean(scores["test_accuracy"])
        ),
        "cv_f1_macro": float(
            np.mean(scores["test_f1_macro"])
        ),
        "cv_f1_std": float(
            np.std(scores["test_f1_macro"])
        ),
        "cv_recall_clinico": float(
            np.mean(scores["test_recall_clinico"])
        ),
        "tiempo_cv_segundos": duracion
    }

    with mlflow.start_run(run_name=nombre) as run:

        mlflow.log_params({
            "C": c,
            "ngram_range": str(ngram),
            "cv_folds": 5,
            "random_state": 42
        })

        mlflow.log_metrics({
            k: v for k, v in resultado.items()
            if k.startswith("cv_")
            or k == "tiempo_cv_segundos"
        })

        mlflow.set_tags({
            "fase": "III",
            "etapa": "optimizacion",
            "git_commit": commit,
            "git_dirty": str(bool(cambios)),
            "dataset_sha256": data_hash
        })

        resultado["run_id"] = run.info.run_id

    resultados.append(resultado)

    print(
        nombre,
        "| F1 CV:", round(resultado["cv_f1_macro"], 4),
        "| Recall clinico:",
        round(resultado["cv_recall_clinico"], 4)
    )

# Seleccionar primero por recall clinico
# y despues por F1 macro
resultados.sort(
    key=lambda r: (
        r["cv_recall_clinico"],
        r["cv_f1_macro"]
    ),
    reverse=True
)

mejor = resultados[0]

# Evaluar el candidato seleccionado
modelo_final = crear_modelo(
    mejor["C"],
    tuple(mejor["ngram_range"])
)

modelo_final.fit(x_train, y_train)
predicciones = modelo_final.predict(x_test)

evaluacion = {
    "accuracy": float(
        accuracy_score(y_test, predicciones)
    ),
    "f1_macro": float(
        f1_score(y_test, predicciones, average="macro")
    ),
    "recall_clinico": float(
        recall_score(
            y_test,
            predicciones,
            labels=["consulta_clinica"],
            average="macro",
            zero_division=0
        )
    )
}

reporte = {
    "metodo": "Validacion cruzada estratificada",
    "folds": 5,
    "dataset_sha256": data_hash,
    "git_commit": commit,
    "resultados": resultados,
    "mejor_configuracion": mejor,
    "evaluacion_prueba": evaluacion,
    "nota": (
        "Datos sinteticos. La particion de prueba "
        "ya fue utilizada en la Fase II."
    )
}

REPORT.write_text(
    json.dumps(reporte, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

# Registrar la evaluacion del candidato
with mlflow.start_run(
    run_name="Candidato-seleccionado"
):
    mlflow.log_params({
        "configuracion": mejor["experimento"],
        "C": mejor["C"],
        "ngram_range": str(mejor["ngram_range"])
    })

    mlflow.log_metrics(evaluacion)

    mlflow.set_tags({
        "git_commit": commit,
        "git_dirty": str(bool(cambios)),
        "dataset_sha256": data_hash,
        "estado": "candidato_no_desplegado"
    })

    mlflow.log_artifact(str(REPORT))

print("\n===== MEJOR CONFIGURACION =====")
print(json.dumps(mejor, indent=4))

print("\n===== EVALUACION EN PRUEBA =====")
print(json.dumps(evaluacion, indent=4))

print("\nReporte guardado en:", REPORT)
print("El modelo desplegado no fue modificado.")
