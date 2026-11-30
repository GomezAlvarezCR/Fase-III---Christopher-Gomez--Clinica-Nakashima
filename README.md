# \# Fase III — Asistente administrativo de Clínica Nakashima

# 

# \## Información del proyecto

# 

# \- Autor: Christopher Raúl Gómez Álvarez

# \- Matrícula: 7183403

# \- Universidad: Tecmilenio

# \- Programa: Maestría en Inteligencia Artificial

# \- Materia: Gestión de Proyectos de Inteligencia Artificial

# \- Entorno: Prototipo académico simulado

# 

# \## 1. Descripción

# 

# El proyecto consiste en un asistente administrativo basado en inteligencia artificial para Clínica Nakashima.

# 

# Su objetivo es facilitar la atención inicial de consultas relacionadas con horarios, ubicaciones, servicios, costos y solicitudes de cita, mediante un modelo de clasificación de intenciones y respuestas previamente definidas.

# 

# La Fase III incorpora prácticas de MLOps y GitOps sobre la infraestructura desarrollada durante la Fase II.

# 

# El sistema no realiza diagnósticos, no prescribe medicamentos y no confirma citas de manera autónoma.

# 

# \## 2. Evolución del proyecto

# 

# \- Fase I: Business case, viabilidad económica y planeación estratégica.

# \- Fase II: Desarrollo del modelo, API REST, interfaz web y contenerización.

# \- Fase III: Automatización, integración continua, versionado, monitoreo, auditoría y recuperación del servicio.

# 

# La documentación original se conserva en README\_FASE\_II.md.

# 

# \## 3. Stack tecnológico

# 

# | Componente | Tecnología |

# |---|---|

# | Lenguaje | Python 3.11 |

# | Machine Learning | Scikit-learn |

# | Procesamiento de texto | TF-IDF |

# | Clasificación | Regresión logística |

# | Backend | FastAPI |

# | Frontend | HTML, CSS y JavaScript |

# | Infraestructura | Docker y Docker Compose |

# | Integración continua | GitHub Actions |

# | Experimentación y versionado | MLflow |

# | Pruebas automatizadas | Pytest |

# | GitOps | Git y PowerShell |

# | Auditoría | JSON y JSONL |

# 

# \## 4. Arquitectura

# 

# Usuario → Interfaz web → FastAPI → Validación de entrada → Reglas de seguridad y modelo de clasificación → Respuesta administrativa o derivación humana.

# 

# La infraestructura complementaria incluye:

# 

# \- GitHub como referencia del estado deseado.

# \- GitHub Actions para validaciones automatizadas.

# \- MLflow para experimentación y registro de modelos.

# \- Docker Compose para despliegue declarativo.

# \- Controlador GitOps para reconciliación.

# \- Monitoreo externo de indicadores operativos.

# 

# \## 5. Pipeline automatizado

# 

# El workflow de GitHub Actions incorpora:

# 

# 1\. Obtención del código fuente.

# 2\. Configuración de Python.

# 3\. Instalación de dependencias.

# 4\. Validación de datos de entrenamiento.

# 5\. Entrenamiento y registro de experimentos.

# 6\. Optimización del modelo.

# 7\. Ejecución de pruebas automatizadas.

# 8\. Conservación de artefactos.

# 9\. Construcción de la imagen Docker.

# 10\. Validación del contenedor.

# 11\. Monitoreo operativo.

# 12\. Validación de indicadores y generación de evidencias.

# 

# \## 6. Resultados de la Fase III

# 

# | Indicador | Resultado documentado |

# |---|---:|

# | Ejecuciones exitosas de CI | 10/10 |

# | Pruebas automatizadas | 20/20 |

# | Registros sintéticos validados | 154 |

# | Categorías | 7 |

# | Registros duplicados | 0 |

# | Configuraciones evaluadas | 6 |

# | Versiones registradas en MLflow | 2 |

# | Eventos GitOps aprobados | 9/9 |

# | Ciclos del controlador periódico | 3/3 |

# | Solicitudes exitosas | 144/144 |

# | Derivaciones clínicas correctas | 72/72 |

# 

# Resultados correspondientes a las pruebas realizadas durante el desarrollo de la Fase III.

# 

# \## 7. Versionado y optimización del modelo

# 

# | Indicador | Baseline | Candidate |

# |---|---:|---:|

# | Accuracy en prueba | 84.62% | 87.18% |

# | F1 macro en prueba | 84.29% | 86.93% |

# | Recall clínico en prueba | 100% | 100% |

# | F1 macro en validación cruzada | 73.82% | 73.87% |

# | Recall clínico en validación cruzada | 71.67% | 71.67% |

# | Parámetro C | 6 | 10 |

# 

# Se decidió conservar el modelo operativo 1.0.0 debido a la reducida diferencia observada durante la validación cruzada y las limitaciones del conjunto de datos.

# 

# El modelo candidato permanece como versión experimental.

# 

# La partición de prueba fue utilizada previamente durante la Fase II, por lo que se requiere una evaluación independiente antes de promover una nueva versión.

# 

# \## 8. Monitoreo operativo

# 

# | Indicador | Tráfico normal | Tráfico alterado |

# |---|---:|---:|

# | Solicitudes | 70 | 74 |

# | Disponibilidad observada | 100% | 100% |

# | Exactitud operativa | 100% | 100% |

# | Latencia promedio | 11.21 ms | 10.51 ms |

# | Latencia P95 | 26.08 ms | 28.55 ms |

# | Derivación humana | 42.86% | 89.19% |

# 

# El mecanismo de detección de cambios en la distribución obtuvo una distancia de variación total de 0.69498, superando el umbral experimental de 0.20.

# 

# Se generó la alerta CAMBIO\_DISTRIBUCION.

# 

# Estos resultados corresponden a escenarios sintéticos controlados y no constituyen una garantía de desempeño en producción.

# 

# \## 9. Implementación de GitOps

# 

# Se implementó un mecanismo de reconciliación que compara el commit deseado del repositorio con el estado del contenedor desplegado.

# 

# Las pruebas realizadas incluyeron:

# 

# \- Reconciliación inicial.

# \- Verificación de idempotencia.

# \- Recuperación de un contenedor detenido.

# \- Ejecución periódica del controlador.

# \- Actualización de la interfaz.

# \- Rollback mediante Git.

# \- Restauración del despliegue.

# 

# La implementación corresponde a un entorno local simulado. El rollback fue iniciado de manera controlada y no mediante una respuesta automática a fallos.

# 

# \## 10. Instalación y ejecución

# 

# Requisitos:

# 

# \- Python 3.11.

# \- Git.

# \- Docker Desktop.

# \- PowerShell para los scripts locales de GitOps.

# 

# Crear entorno virtual:

# 

# ```powershell

# py -3.11 -m venv .venv

# ```

# 

# Instalar dependencias:

# 

# ```powershell

# .\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt -r requirements-dev.txt -r requirements-mlops.txt

# ```

# 

# Iniciar aplicación:

# 

# ```powershell

# docker compose up -d --build --wait

# ```

# 

# Verificar contenedor:

# 

# ```powershell

# docker compose ps

# ```

# 

# Verificar servicio:

# 

# ```powershell

# Invoke-RestMethod http://127.0.0.1:8000/health

# ```

# 

# Acceso a la aplicación:

# 

# http://127.0.0.1:8000

# 

# Documentación interactiva de la API:

# 

# http://127.0.0.1:8000/docs

# 

# \## 11. Pruebas y mantenimiento

# 

# Ejecutar pruebas automatizadas:

# 

# ```powershell

# .\\.venv\\Scripts\\python.exe -m pytest -v

# ```

# 

# Validar datos:

# 

# ```powershell

# .\\.venv\\Scripts\\python.exe scripts\\validar\_datos.py

# ```

# 

# Ejecutar monitoreo:

# 

# ```powershell

# .\\.venv\\Scripts\\python.exe scripts\\monitoreo\_operativo.py

# ```

# 

# Ejecutar reconciliación GitOps:

# 

# ```powershell

# powershell -NoProfile -ExecutionPolicy Bypass -File .\\scripts\\reconciliar\_gitops.ps1

# ```

# 

# Iniciar MLflow:

# 

# ```powershell

# .\\.venv\\Scripts\\python.exe -m mlflow ui --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000

# ```

# 

# Acceso a MLflow:

# 

# http://127.0.0.1:5000

# 

# El historial local de experimentos depende de la base de datos y los artefactos generados en cada entorno.

# 

# \## 12. Estructura del repositorio

# 

# \- app/: API, modelo de inferencia e interfaz.

# \- training/: datos sintéticos y entrenamiento.

# \- model/: artefacto del modelo y métricas.

# \- scripts/: automatización, monitoreo, MLflow y GitOps.

# \- tests/: pruebas automatizadas.

# \- figuras/: diagramas y visualizaciones.

# \- .github/workflows/: pipeline de integración continua.

# \- Dockerfile: configuración de la imagen.

# \- docker-compose.yml: configuración declarativa.

# \- requirements.txt: dependencias de aplicación.

# \- requirements-dev.txt: dependencias de pruebas.

# \- requirements-mlops.txt: dependencias de MLOps.

# 

# \## 13. Seguridad y limitaciones

# 

# \- Uso de datos sintéticos.

# \- Respuestas administrativas previamente definidas.

# \- Reglas independientes de seguridad clínica.

# \- Derivación a personal humano.

# \- Sin diagnóstico ni prescripción.

# \- Sin acceso a expedientes de pacientes.

# \- Sin integración con una agenda real.

# \- Despliegue académico local.

# \- Escalabilidad y desempeño en producción pendientes de validación.

# 

# \## 14. Valor estratégico

# 

# La solución busca reducir potencialmente la carga administrativa asociada con consultas repetitivas, mejorar la disponibilidad de información y facilitar el mantenimiento de la infraestructura tecnológica.

# 

# El impacto económico y comercial deberá validarse mediante una futura implementación empresarial.

# 

# \## 15. Documentación complementaria

# 

# La entrega académica incluye:

# 

# \- Documento explicativo del pipeline automatizado.

# \- Documento técnico de operación.

# \- Portafolio técnico-estratégico.

# \- Evidencias de desarrollo y validación.

# \- Simulación de entrevista y presentación profesional.

# 

# \## Conclusión

# 

# La Fase III permitió integrar prácticas de gestión del ciclo de vida de inteligencia artificial sobre un prototipo funcional, estableciendo una base reproducible para futuras actividades de validación, mantenimiento y evolución.

# 

# Proyecto académico — Universidad Tecmilenio, 2026.

