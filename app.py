from flask import Flask
# from flask_sqlalchemy import SQLAlchemy
# from sqlalchemy import text
from datetime import timedelta
from flask_migrate import Migrate
# from flask_jwt_extended import JWTManager
from utils import db
from models import Product, User, Category, Order
from routes import bp

from dotenv import load_dotenv
import os



def create_app(test_config=None):

    load_dotenv()

    app = Flask(__name__)

    # TODO 1: Set SQLALCHEMY_DATABASE_URI to connect to your local PostgreSQL 'store_db'
    # Format: postgresql://username:password@host/database_name
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ['DATABASE_URL']

    # TODO 2: Set SQLALCHEMY_TRACK_MODIFICATIONS to False
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    app.config['SECRET_KEY'] = os.environ['SECRET_KEY']

    #app.config['DEBUG'] = os.getenv('DEBUG', 'False') == 'True' 

    if test_config:
        app.config.update(test_config)

    # TODO 3: Initialize SQLAlchemy with the app
    db.init_app(app)
    Migrate(app, db)

    app.register_blueprint(bp)

    return app


app = create_app()
