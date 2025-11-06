from flask_sqlalchemy import SQLAlchemy
from marshmallow import Schema
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema

db = SQLAlchemy()

class Marshmallow:
    # lightweight stand-in so we can call ma.SQLAlchemyAutoSchema
    SQLAlchemyAutoSchema = SQLAlchemyAutoSchema

ma = Marshmallow()
