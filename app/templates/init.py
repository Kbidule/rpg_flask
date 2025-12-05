from flask import Flask


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'dev-key-123'

    @app.route('/')
    def index():
        return "Hello Flask RPG!"

    return app
