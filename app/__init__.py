from flask import Flask
from flask_cors import CORS
from config import Config


def create_app():
    """Factory de la aplicación Flask."""

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static"
    )
    app.config.from_object(Config)

    # ============ CORS ============
    CORS(app)

    # ============ EXTENSIONES (Mongo + PocketBase) ============
    from app.extensions import init_extensions
    init_extensions(app)

    # ============ BLUEPRINTS ============
    from app.etl.routes import etl_bp
    app.register_blueprint(etl_bp)

    from app.auth.routes import auth_bp
    app.register_blueprint(auth_bp)

    from app.viajes.routes import viajes_bp
    app.register_blueprint(viajes_bp)

    from app.pagos.routes import pagos_bp
    app.register_blueprint(pagos_bp)

    from app.reportes.routes import reportes_bp
    app.register_blueprint(reportes_bp)

    from app.analitica.routes import analitica_bp
    app.register_blueprint(analitica_bp)

    from app.admin.routes import admin_bp
    app.register_blueprint(admin_bp)

    # ============ RUTA RAÍZ ============
    @app.route("/")
    def index():
        from flask import render_template
        return render_template("index.html")

    @app.route("/health")
    def health():
        return {"status": "ok", "app": "TaxiFlow"}

    return app
