
# Validacion automatizada de datos - Fase III
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "training" / "data.json"
REPORT = ROOT / "model" / "validacion_datos.json"

CATEGORIAS = {
    "saludo", "horarios", "ubicacion",
    "servicios", "costos", "cita",
    "consulta_clinica"
}


def validar_datos():
    errores = []
    registros = []
    conteo = {}

    contenido = DATASET.read_bytes()
    datos = json.loads(contenido.decode("utf-8"))
    ejemplos = datos.get("ejemplos", {})

    # Revisar estructura general
    if not isinstance(ejemplos, dict):
        raise ValueError("Estructura del dataset incorrecta")

    if len(ejemplos) != 7:
        errores.append("Se esperaban 7 categorias")

    # Validar los nombres de las categorias
    if set(ejemplos.keys()) != CATEGORIAS:
        errores.append("Categorias incorrectas o faltantes")

    # Revisar los ejemplos por categoria
    for categoria, textos in ejemplos.items():

        if not isinstance(textos, list):
            errores.append(f"Lista invalida: {categoria}")
            continue

        conteo[categoria] = len(textos)

        if len(textos) < 10:
            errores.append(
                f"Pocos ejemplos en {categoria}"
            )

        for texto in textos:
            if not isinstance(texto, str):
                errores.append("Registro no textual")
                continue

            texto = texto.strip().lower()

            if not texto:
                errores.append("Registro vacio")
                continue

            if len(texto) > 500:
                errores.append("Texto demasiado largo")

            registros.append(texto)

    # Identificar registros duplicados
    duplicados = len(registros) - len(set(registros))

    if duplicados > 0:
        errores.append(
            f"Se encontraron {duplicados} duplicados"
        )

    # Generar evidencia de validacion
    reporte = {
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "archivo": "training/data.json",
        "sha256": hashlib.sha256(contenido).hexdigest(),
        "total_registros": len(registros),
        "total_categorias": len(ejemplos),
        "registros_por_categoria": conteo,
        "duplicados": duplicados,
        "errores": errores,
        "estado": "APROBADO" if not errores else "RECHAZADO"
    }

    REPORT.parent.mkdir(parents=True, exist_ok=True)

    REPORT.write_text(
        json.dumps(reporte, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print(json.dumps(reporte, indent=4, ensure_ascii=False))

    if errores:
        raise SystemExit(1)

    print("\nValidacion de datos completada correctamente.")


if __name__ == "__main__":
    validar_datos()
