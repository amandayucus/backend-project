from taskmanager import create_app
from taskmanager.extensions import db

app = create_app()

with app.app_context():
    print(db.engine.url)