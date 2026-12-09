"""Obtención, normalización y caché del indicador del Banco Mundial."""

from threading import Lock
from time import monotonic

import requests

API_URL = "https://api.worldbank.org/v2/country/PAN/indicator/SH.IMM.MEAS"
CACHE_SECONDS = 3600
_TIMEOUT_SECONDS = 10
_cache = {"expires_at": 0.0, "records": None}
_cache_lock = Lock()


class DataSourceError(Exception):
    """Error al consultar o interpretar la fuente oficial."""


def fetch_world_bank():
    """Consulta todos los registros disponibles del indicador para Panamá."""
    try:
        response = requests.get(
            API_URL,
            params={"format": "json", "per_page": 1000},
            timeout=_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise DataSourceError("No fue posible consultar los datos del Banco Mundial") from exc

    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise DataSourceError("La respuesta del Banco Mundial tiene un formato inesperado")

    records = []
    for item in payload[1]:
        try:
            year = int(item["date"])
            value = item.get("value")
        except (KeyError, TypeError, ValueError):
            continue
        records.append({
            "año": year,
            "pais": "Panamá",
            "indicador": "SH.IMM.MEAS",
            "descripcion": "Cobertura de vacunación contra el sarampión (% de niños de 12 a 23 meses)",
            "valor": value,
            "unidad": "%",
        })
    return sorted(records, key=lambda record: record["año"])


def get_vaccine_records():
    """Devuelve datos con caché en memoria de una hora para reducir llamadas externas."""
    now = monotonic()
    with _cache_lock:
        if _cache["records"] is not None and now < _cache["expires_at"]:
            return _cache["records"]
        records = fetch_world_bank()
        _cache["records"] = records
        _cache["expires_at"] = now + CACHE_SECONDS
        return records


def clear_cache():
    """Vacía la caché; útil para pruebas y mantenimiento."""
    with _cache_lock:
        _cache.update(expires_at=0.0, records=None)
