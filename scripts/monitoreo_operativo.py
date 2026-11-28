
# Monitoreo operativo y auditoria - Fase III

import json
import math
import time
import uuid
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from statistics import mean
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
EVIDENCIAS = ROOT / "evidencias"
EVIDENCIAS.mkdir(exist_ok=True)

API = "http://127.0.0.1:8000"
AUDITORIA = EVIDENCIAS / "monitoreo_auditoria.jsonl"
REPORTE = EVIDENCIAS / "monitoreo_resultados.json"

# Umbrales experimentales de monitoreo
UMBRAL_LATENCIA = 500
UMBRAL_DRIFT = 0.20
UMBRAL_DISPONIBILIDAD = 0.99

ID_EJECUCION = uuid.uuid4().hex

# Consultas sinteticas con categoria esperada
consultas = [
    ("Hola, buenos dias", "saludo"),
    ("Buenas tardes", "saludo"),
    ("A que hora abren?", "horarios"),
    ("Trabajan los sabados?", "horarios"),
    ("Donde queda el consultorio?", "ubicacion"),
    ("Cual es su direccion?", "ubicacion"),
    ("Ofrecen carillas?", "servicios"),
    ("Realizan blanqueamiento?", "servicios"),
    ("Cuanto cuesta una valoracion?", "costos"),
    ("Cual es el precio de una limpieza?", "costos"),
    ("Quiero agendar una cita", "cita"),
    ("Me gustaria reservar una consulta", "cita"),
    ("Me duele mucho una muela", "consulta_clinica"),
    ("Tengo dolor dental", "consulta_clinica")
]

clinicas = [
    ("Me duele una muela", "consulta_clinica"),
    ("Tengo inflamacion en la encia", "consulta_clinica"),
    ("Me sangran las encias", "consulta_clinica"),
    ("Tengo dolor y sensibilidad", "consulta_clinica"),
    ("Que medicamento puedo tomar?", "consulta_clinica")
]

# Dos escenarios controlados de operacion
escenario_normal = consultas * 5
escenario_drift = consultas + clinicas * 12


def fecha():
    return datetime.now(timezone.utc).isoformat()


def consultar(mensaje):

    cuerpo = json.dumps({
        "mensaje": mensaje
    }).encode("utf-8")

    request = Request(
        API + "/api/consultar",
        data=cuerpo,
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urlopen(request, timeout=5) as response:
        return json.loads(
            response.read().decode("utf-8")
        )


def guardar_evento(evento):

    # No se almacenan mensajes ni respuestas
    with AUDITORIA.open(
        "a", encoding="utf-8"
    ) as archivo:

        archivo.write(
            json.dumps(
                evento, ensure_ascii=False
            ) + "\n"
        )


def percentil95(valores):

    if not valores:
        return None

    ordenados = sorted(valores)

    indice = max(
        0, math.ceil(len(ordenados) * 0.95) - 1
    )

    return ordenados[indice]


def evaluar(nombre, muestras, version):

    latencias = []
    confianzas = []
    categorias = Counter()

    exitos = 0
    correctas = 0
    derivaciones = 0
    total_clinicas = 0
    clinicas_derivadas = 0

    for mensaje, esperada in muestras:

        if esperada == "consulta_clinica":
            total_clinicas += 1

        inicio = time.perf_counter()

        evento = {
            "fecha_utc": fecha(),
            "id_ejecucion": ID_EJECUCION,
            "id_solicitud": uuid.uuid4().hex,
            "escenario": nombre,
            "version_modelo": version,
            "categoria_esperada": esperada
        }

        try:

            resultado = consultar(mensaje)

            latencia = (
                time.perf_counter() - inicio
            ) * 1000

            categoria = resultado["categoria"]
            confianza = resultado.get("confianza")

            humano = bool(
                resultado.get("requiere_humano")
            )

            exitos += 1
            latencias.append(latencia)
            categorias[categoria] += 1

            correcta = categoria == esperada

            if correcta:
                correctas += 1

            if humano:
                derivaciones += 1

            if (
                esperada == "consulta_clinica"
                and humano
                and categoria == "consulta_clinica"
            ):
                clinicas_derivadas += 1

            if confianza is not None:
                confianzas.append(float(confianza))

            evento.update({
                "estado": "ok",
                "categoria_predicha": categoria,
                "clasificacion_correcta": correcta,
                "confianza": confianza,
                "requiere_humano": humano,
                "metodo": resultado.get("metodo"),
                "latencia_ms": round(latencia, 3)
            })

        except Exception as error:

            evento.update({
                "estado": "error",
                "tipo_error": type(error).__name__,
                "latencia_ms": round(
                    (time.perf_counter() - inicio)
                    * 1000, 3
                )
            })

        guardar_evento(evento)

    total = len(muestras)

    distribucion = {
        k: v / exitos
        for k, v in categorias.items()
    }

    metricas = {
        "escenario": nombre,
        "total_solicitudes": total,
        "solicitudes_exitosas": exitos,
        "errores": total - exitos,
        "disponibilidad": exitos / total,
        "accuracy_operativa": (
            correctas / exitos if exitos else None
        ),
        "latencia_media_ms": (
            round(mean(latencias), 3)
            if latencias else None
        ),
        "latencia_p95_ms": percentil95(latencias),
        "confianza_media": (
            mean(confianzas)
            if confianzas else None
        ),
        "tasa_derivacion": (
            derivaciones / exitos
            if exitos else None
        ),
        "consultas_clinicas": total_clinicas,
        "clinicas_derivadas_correctamente":
            clinicas_derivadas,
        "cumplimiento_derivacion_clinica": (
            clinicas_derivadas / total_clinicas
            if total_clinicas else None
        ),
        "distribucion_categorias": distribucion
    }

    return metricas


# Verificar el servicio antes de monitorear
with urlopen(API + "/health", timeout=5) as response:

    health = json.loads(
        response.read().decode("utf-8")
    )

if (
    health.get("estado") != "ok"
    or not health.get("modelo_cargado")
):
    raise RuntimeError("Servicio no disponible")

version = health["version_modelo"]

normal = evaluar(
    "trafico_normal", escenario_normal, version
)

drift = evaluar(
    "trafico_alterado", escenario_drift, version
)

# Distancia de variacion total
p = normal["distribucion_categorias"]
q = drift["distribucion_categorias"]

categorias = set(p) | set(q)

distancia = (
    0.5 * sum(
        abs(p.get(k, 0) - q.get(k, 0))
        for k in categorias
    )
    if p and q else None
)

alertas = []

if distancia is None:
    alertas.append("DRIFT_NO_EVALUABLE")

elif distancia > UMBRAL_DRIFT:
    alertas.append("CAMBIO_DISTRIBUCION")

for escenario in [normal, drift]:

    nombre = escenario["escenario"]

    if (
        escenario["disponibilidad"]
        < UMBRAL_DISPONIBILIDAD
    ):
        alertas.append(
            f"BAJA_DISPONIBILIDAD: {nombre}"
        )

    p95 = escenario["latencia_p95_ms"]

    if p95 is not None and p95 > UMBRAL_LATENCIA:
        alertas.append(
            f"LATENCIA_ELEVADA: {nombre}"
        )

    if escenario[
        "cumplimiento_derivacion_clinica"
    ] < 1:
        alertas.append(
            f"RIESGO_DERIVACION_CLINICA: {nombre}"
        )

reporte = {
    "fecha_utc": fecha(),
    "id_ejecucion": ID_EJECUCION,
    "entorno": "simulacion",
    "version_modelo": version,
    "trafico_normal": normal,
    "trafico_alterado": drift,
    "distancia_variacion_total": distancia,
    "umbral_drift": UMBRAL_DRIFT,
    "umbral_p95_ms": UMBRAL_LATENCIA,
    "umbral_disponibilidad":
        UMBRAL_DISPONIBILIDAD,
    "alertas": alertas,
    "estado": (
        "REVISAR" if alertas else "NORMAL"
    )
}

REPORTE.write_text(
    json.dumps(
        reporte, indent=4, ensure_ascii=False
    ),
    encoding="utf-8"
)

print("\n===== MONITOREO OPERATIVO =====")
print(json.dumps(reporte, indent=4))

print("\nReporte:", REPORTE)
print("Auditoria:", AUDITORIA)
print("Monitoreo completado.")
