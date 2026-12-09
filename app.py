"""Flask API de consulta de vacunación contra el sarampión en Panamá."""

from flask import Flask, jsonify

from vacunas_api.data import DataSourceError, get_vaccine_records


def create_app(data_loader=get_vaccine_records):
    """Construye la aplicación. ``data_loader`` se puede sustituir en pruebas."""
    app = Flask(__name__)

    @app.get("/")
    def index():
        return jsonify({
            "api": "Vacunación contra el sarampión en Panamá",
            "indicador": "SH.IMM.MEAS",
            "endpoints": ["/vacunas", "/vacunas/<año>"],
            "fuente": "Banco Mundial",
        })

    @app.get("/vacunas")
    def vacunas():
        try:
            return jsonify(data_loader())
        except DataSourceError as exc:
            return jsonify({"error": str(exc)}), 502

    @app.get("/vacunas/<int:anio>")
    def vacuna_por_anio(anio):
        try:
            records = data_loader()
        except DataSourceError as exc:
            return jsonify({"error": str(exc)}), 502
        record = next((item for item in records if item["año"] == anio), None)
        if record is None:
            return jsonify({"error": "No hay datos disponibles para el año solicitado", "año": anio}), 404
        return jsonify(record)

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"error": "Recurso no encontrado"}), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
