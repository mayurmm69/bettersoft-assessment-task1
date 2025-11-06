from flask import Flask
from .extensions import db, ma
from .routes.comments import comments_bp
from .routes.tasks import tasks_bp

def create_app(testing: bool=False):
    app = Flask(__name__)
    if testing:
        app.config.update(
            SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
            TESTING=True,
        )
    else:
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JSON_SORT_KEYS"] = False

    db.init_app(app)
    ma.init_app(app)

    with app.app_context():
        from .models import Task, Comment
        db.create_all()

    app.register_blueprint(comments_bp, url_prefix="/api")
    app.register_blueprint(tasks_bp, url_prefix="/api")

    return app

# For `flask --app app run`
def __call__(environ, start_response):
    app = create_app()
    return app.wsgi_app(environ, start_response)
