# API de vacunación contra el sarampión en Panamá

API REST de solo lectura para consultar el indicador del Banco Mundial **SH.IMM.MEAS**: cobertura de vacunación contra el sarampión en niños de 12 a 23 meses en Panamá. Los datos se obtienen de la API oficial del Banco Mundial; no se almacenan ni se alteran localmente.

## Requisitos y ejecución

Se requiere Python 3.9 o posterior.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```

La aplicación queda disponible en `http://localhost:5000`.

## Endpoints

| Método | Ruta | Respuesta |
|---|---|---|
| GET | `/` | Información básica de la API |
| GET | `/vacunas` | Todos los registros disponibles, ordenados por año |
| GET | `/vacunas/<año>` | Registro del año indicado; 404 si no existe |

Por ejemplo: `GET /vacunas/2001`. Los valores de porcentaje pueden ser `null` si así aparecen en la fuente. Las respuestas de datos incluyen año, país, código y descripción del indicador, valor y unidad.

No se ofrece endpoint provincial: el indicador consultado solo publica datos nacionales para Panamá y no se generan desgloses regionales ficticios.

La aplicación almacena los resultados en caché durante una hora para reducir solicitudes a la fuente. Si el Banco Mundial no está disponible, los endpoints de datos responden con HTTP 502 y un mensaje JSON. Los métodos que modifican datos no están implementados y responden HTTP 405.

## Fuente

Banco Mundial, [SH.IMM.MEAS – Panamá](https://api.worldbank.org/v2/country/PAN/indicator/SH.IMM.MEAS?format=json).

## Pruebas

```bash
pytest
```
