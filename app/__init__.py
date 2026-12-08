from flask import Flask

from app.model_loader import load_model

from app.feature_builder import load_feature_data

def create_app():
    app = Flask(__name__)

    app.config['MODEL'] = load_model()
    app.config['FEATURE_DATA'] = load_feature_data()

    from app.routes import main
    app.register_blueprint(main)

    return app