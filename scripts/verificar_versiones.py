
# Verificacion de los modelos registrados
import json
from pathlib import Path

import mlflow
import mlflow.sklearn
from mlflow import MlflowClient

ROOT = Path(__file__).resolve().parents[1]

db_path = (ROOT / "mlflow.db").as_posix()
mlflow.set_tracking_uri(f"sqlite:///{db_path}")

client = MlflowClient()

# Consultas sinteticas para verificar inferencia
consultas = [
    "Hola, buenos dias",
    "A que hora abren?",
    "Donde queda el consultorio?",
    "Que tratamientos ofrecen?",
    "Cuanto cuesta una valoracion?",
    "Quiero agendar una cita",
    "Me duele mucho una muela"
]

resultados = []

for alias in ["baseline", "candidate"]:

    version = client.get_model_version_by_alias(
        "nakashima-intents", alias
    )

    modelo = mlflow.sklearn.load_model(
        f"models:/nakashima-intents@{alias}"
    )

    predicciones = modelo.predict(consultas)

    print(f"\n===== MODELO {alias.upper()} =====")
    print("Version:", version.version)

    for consulta, prediccion in zip(
        consultas, predicciones
    ):
        print(f"{consulta} -> {prediccion}")

        resultados.append({
            "alias": alias,
            "version": version.version,
            "consulta_sintetica": consulta,
            "prediccion": str(prediccion)
        })

salida = ROOT / "evidencias" / "22_Verificacion_Registro.json"
salida.parent.mkdir(exist_ok=True)

salida.write_text(
    json.dumps(resultados, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print("\nVerificacion completada.")
print("Evidencia guardada:", salida)
