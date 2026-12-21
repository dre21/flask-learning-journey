# models.py
from datetime import datetime
#from app import db  # import the db instance from app.py
from utils import db
from werkzeug.security import generate_password_hash, check_password_hash

# TODO 1: Define the Category model ABOVE the Product class
# It needs: id (PK), name (String 100, not null), and db.relationship to Product
class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
 
    products = db.relationship('Product', backref='category', lazy=True, passive_deletes='all')


class Product(db.Model):
    __tablename__ = 'products'

    # TODO: Add id column — Integer, primary key
    id = db.Column(db.Integer, primary_key=True)

    # TODO: Add name column — String(100), not nullable
    name = db.Column(db.String(100), nullable=False)

    # TODO: Add sku column  — String(50), not nullable, unique
    sku = db.Column(db.String(50), nullable=False, unique=True)

    # TODO: Add price column — Float, not nullable
    price = db.Column(db.Float, nullable=False)

    # TODO: Add in_stock column — Boolean, default True
    in_stock = db.Column(db.Boolean, default=True)

    # New stock column as in LH week 7
    stock = db.Column(db.Integer, nullable=False, server_default="0")

    # TODO: Add created_at column — DateTime, default datetime.utcnow
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # TODO 2: Add category_id ForeignKey column here
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)

    def to_dict(self):
        # TODO: Return a dict with all column values
        return {
                    "id": self.id,
                    "name": self.name,
                    "sku": self.sku,
                    "price": self.price,
                    "in_stock": self.in_stock,
                    "stock": self.stock,
                    "category": self.category.name if self.category else None,
                    "created_at": self.created_at
                }

order_products = db.Table(
    'order_products',        # table name in the database
    db.Column('order_id', db.Integer, db.ForeignKey('orders.id'), primary_key=True),
    db.Column('product_id', db.Integer, db.ForeignKey('products.id'), primary_key=True)
)

class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    total = db.Column(db.Float, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    user = db.relationship('User', back_populates='orders')
 
    products = db.relationship('Product', secondary=order_products, backref='orders')


    def to_dict(self):
        # TODO: return a dict with id, customer_name, total, status
        return {
            "id" : self.id,
            "user_name": self.user.username,
            "total": self.total
        }

class User(db.Model):
    __tablename__ = 'users'

    # TODO: Define all 5 columns (id, username, email, password_hash, created_at)
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(150), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    orders = db.relationship('Order', back_populates='user')

    # TODO: Add role column here
    # - Type: String(50)
    # - Required: nullable=False
    # - Default for existing rows: server_default='user'
    role = db.Column(db.String(50), nullable=False, server_default="user")

    def to_dict(self):
        # TODO: Return dict WITHOUT password_hash
        return {
            "id":self.id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at
        }

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)