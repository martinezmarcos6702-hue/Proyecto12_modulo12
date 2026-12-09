import pytest

from app import create_app
from vacunas_api.data import DataSourceError

SAMPLE = [
    {"año": 2001, "pais": "Panamá", "indicador": "SH.IMM.MEAS", "valor": 87.0, "unidad": "%"},
    {"año": 2002, "pais": "Panamá", "indicador": "SH.IMM.MEAS", "valor": 89.0, "unidad": "%"},
]


@pytest.fixture

def client():
    app = create_app(data_loader=lambda: SAMPLE)
    app.config.update(TESTING=True)
    return app.test_client()


def test_get_all_vaccines_returns_json_records(client):
    response = client.get("/vacunas")
    assert response.status_code == 200
    assert response.is_json
    assert response.get_json() == SAMPLE


def test_get_vaccine_by_year(client):
    response = client.get("/vacunas/2001")
    assert response.status_code == 200
    assert response.get_json()["valor"] == 87.0


def test_unknown_year_returns_404(client):
    response = client.get("/vacunas/1900")
    assert response.status_code == 404
    assert response.get_json()["año"] == 1900


def test_write_methods_are_not_allowed(client):
    for method in ("post", "put", "patch", "delete"):
        response = getattr(client, method)("/vacunas")
        assert response.status_code == 405


def test_upstream_error_returns_502():
    app = create_app(data_loader=lambda: (_ for _ in ()).throw(DataSourceError("Fuente no disponible")))
    app.config.update(TESTING=True)
    response = app.test_client().get("/vacunas")
    assert response.status_code == 502
    assert response.get_json() == {"error": "Fuente no disponible"}
