from flask import Flask, jsonify
# from flask_sqlalchemy import SQLAlchemy
# from sqlalchemy import text
from datetime import timedelta
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from utils import db
from models import Product, User, Category, Order



app = Flask(__name__)

# TODO 1: Set SQLALCHEMY_DATABASE_URI to connect to your local PostgreSQL 'store_db'
# Format: postgresql://username:password@host/database_name
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg2://username:password@host:port/db'

# TODO 2: Set SQLALCHEMY_TRACK_MODIFICATIONS to False
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# TODO 3: Initialize SQLAlchemy with the app
# db = SQLAlchemy(app)
db.init_app(app)

# JWT config
app.config['JWT_SECRET_KEY'] = 'dev-only-change-me'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
jwt = JWTManager(app)

# init migrate
migrate = Migrate(app, db)    


import routes

