from flask import Flask
from api.routes.trainees import trainees_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.register_blueprint(trainees_bp, url_prefix='/api/v1/trainees')

    @app.get('/api/v1/health')
    def health():
        return {'status': 'ok'}, 200

    return app
