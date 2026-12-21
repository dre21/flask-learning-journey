# routes.py (or add to app.py)
from flask import jsonify, request
from werkzeug.security import generate_password_hash
from app import app#, db
from utils import db
from models import Product, User, Category, Order
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from psycopg2.errors import UniqueViolation
from flask_jwt_extended import create_access_token, jwt_required
from validation import validate_product_data

@app.route('/')
def home():
    return jsonify({"status":"ok"}), 200


# GET all products
@app.route('/products', methods=['GET'])
def get_products():
    # TODO: Query all products, return as JSON list
    products = Product.query.all()
    return jsonify([product.to_dict() for product in products]), 200

# POST — create a product
@app.route('/products', methods=['POST'])
@jwt_required()
def create_product():

    data = request.get_json()

    # TODO 1: Guard — return 400 if body is missing or name/price absent
    if not data:
        return jsonify({"error": "Data is missing"}), 400

    error, code = validate_product_data(data, True)
    if error:
        return jsonify({"status":"error", "message": error}), code
    
    category_id = data.get('category_id')
    if category_id is not None:
        category = Category.query.get(category_id)
        if category is None:
            return jsonify({"status": "error", "message": "Category not found"}), 404

    # TODO 3: Create Product, add to session, commit
    product = Product(
        name=data.get('name'),
        sku=data.get('sku'),
        price=data.get('price'),
        stock=data.get('stock',0),
        category_id=category_id
    )
    try:
        db.session.add(product)
        db.session.commit()
    except IntegrityError as ie:
        db.session.rollback()  
        print(f"error saving product to db\n{ie}")
        # if (ie.orig, UniqueViolation):
        #     return jsonify({"status": "error", "message": "Duplicate entry"}), 500
        # else:    
        return jsonify({"status": "error", "message": "Integrity error"}), 500
    except SQLAlchemyError as se:
        db.session.rollback()
        print(f"error saving product to db\n{se}") 
        return jsonify({"status": "error", "message": "SQLAlchemyError error"}), 500
    except Exception as e:
        db.session.rollback()
        print(f"error saving product to db\n{e}")
        return jsonify({"status": "error", "message": "Error creating product"}), 500


    # TODO 4: Return 201 Created
    # return jsonify(product.to_dict()), 201
    return jsonify({
        "status": "ok",
        "message": "Product created successfully",
        "info": product.to_dict(),
    }), 201

# GET one product by ID
@app.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    # TODO: Fetch product by ID; return 404 if not found
    product = Product.query.get(product_id)
    if product:
        return jsonify(product.to_dict()), 200
    else:
        return jsonify({"error":"product not found"}), 404


# PUT — update a product
@app.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):

    # TODO 1: Fetch product — return 404 if not found
    product = Product.query.get(product_id)
    if product is None:
      return jsonify({"status": "error", "message": f"Product {product_id} not found"}), 404
    old_product_data = product.to_dict()

    # TODO 2: Parse request body — return 400 if None
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"status": "error", "message": "Request body must be JSON"}), 400

    # validate product data
    error, code = validate_product_data(data, False)
    if error:
        return jsonify({"status":"error", "message": error}), code

    # TODO 3: Partial update — only update fields present in the body
    if data.get('name') is not None:
        product.name = data['name']
    if data.get('sku') is not None:
        product.sku = data['sku']
    if data.get('price') is not None:
        product.price = data['price']
    if data.get('stock') is not None:
        product.stock = data['stock']
    
    if data.get('category_id') is not None:
        category_id = data['category_id'] 
        category = Category.query.get(category_id)
        if category is None:
            return jsonify({"status": "error", "message": "Category not found"}), 404
        product.category_id = category_id
    

    # TODO 4: Commit and return updated product with 200
    try:
        db.session.commit()
    except IntegrityError as ie:
        db.session.rollback()  
        print(f"error saving product to db\n{ie}")       
        return jsonify({"status": "error", "message": "Integrity error"}), 500
    except SQLAlchemyError as se:
        db.session.rollback()
        print(f"error saving product to db\n{se}") 
        return jsonify({"status": "error", "message": "SQLAlchemyError error"}), 500
    except Exception as e:
        db.session.rollback()
        print(f"Error updating product: {e}")
        return jsonify({"status": "error", "message": "Error updating product"}), 500

    return jsonify({
        "status": "ok",
        "message": "Product update successfully",
        "info": {
            "Old": old_product_data,
            "New": product.to_dict()
        },
    }), 200


    # # TODO: Fetch product, update fields from data, commit, return updated product
    # product = Product.query.get(product_id)
    # if not product:
    #      return jsonify({"error":"product not found"}), 404         

    # # update fields
    # if 'name' in data:
    #     product.name = data['name']
    # if 'sku' in data:
    #     product.sku = data['sku']
    # if 'price' in data:
    #     product.price = data['price']
    # if 'in_stock' in data:
    #     product.in_stock = data['in_stock']

    # db.session.commit()
    # return jsonify({
    #         "message":"product is updated",
    #         "product": product.to_dict()
    #         }), 200
    

# DELETE — remove a product
@app.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    # TODO: Fetch product, delete from session, commit, return confirmation
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"error":"product not found"}), 404  

    db.session.delete(product)
    db.session.commit()

    return jsonify({
        "message":"product is deleted",
        "product": product.to_dict()
        }), 200




# POST /users/register
@app.route('/users/register', methods=['POST'])
def register_user():
    data = request.get_json(silent=True) or {}

    # Validate required fields
    required = ['username', 'email', 'password']
    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({"error": "missing required fields", "fields": missing}), 400

    # client sends the plain password; hash it server-side
    user = User(
        username=data['username'],
        email=data['email'],
        password_hash=generate_password_hash(data['password'])
    )
    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        # username or email already exists (unique constraints)
        db.session.rollback()
        return jsonify({"error": "username or email already exists"}), 409
    except Exception:
        db.session.rollback()
        return jsonify({"error": "could not register user"}), 500

    return jsonify({
        "message": "user is registered",
        "user": user.to_dict()
        }), 201

# GET /users/<id>
@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "user not found"}), 404
    return jsonify(user.to_dict()), 200



# TODO 1: GET /categories/<category_id>
# Expected response:
# { "id": 1, "name": "Electronics", "products": [{"id": 1, "name": "Wireless Mouse", "price": 29.99}, ...] }
@app.route('/categories/<int:category_id>', methods=['GET'])
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if not category:
        return jsonify({"error": "Category not found"}), 404

    return jsonify({
        "id": category.id,
        "name": category.name,
        "products": [
            {
                "id": product.id,
                "name": product.name,
                "price": product.price
            } for product in category.products
        ]
    }), 200


@app.route('/orders', methods=['GET'])
def get_orders():
    # TODO: query all orders and return as JSON array with 200
    orders = Order.query.all()
    return jsonify([o.to_dict() for o in orders]), 200

@app.route('/orders/<int:id>', methods=['GET'])
def get_order(id):
    # TODO: query one order, return 404 if not found, 200 if found
    order = Order.query.get(id)
    if order:
        return jsonify(order.to_dict()), 200
    else:
        return jsonify({"error":"product not found"}), 404




@app.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json()

    # TODO 1: Read email and password — return 400 if either is missing
    email    = data.get('email')    if data else None
    password = data.get('password') if data else None
    if not email or not password:
        return jsonify({'status': 'error', 'message': 'Missing email or password'}), 400

    # TODO 2: Query user by email
    user = User.query.filter_by(email=email).first()

    # TODO 3: Check credentials — same error for missing user AND wrong password
    if user is None or not user.check_password(password):
        return jsonify({'status': 'error', 'message': 'Invalid email or password'}), 401


    # TODO 4: Return user data on success
    access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"user": user.to_dict(), "access_token": access_token}), 200



# TODO: Implement DELETE /users/<id> here
# Requirements:
# - Return 404 if the order does not exist
# - Wrap db.session.delete() and db.session.commit() in try/except
# - Catch IntegrityError → rollback → return 409 with error message
# - Catch SQLAlchemyError → rollback → return 500 with generic message
# - Catch Exception → rollback → return 500 as final safety net
# - On success, return 200 with {"message": "Order <id> deleted successfully"}
@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    # - Return 404 if the user does not exist
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'status': 'error', 'message': 'user not found'}), 404

    # - If count > 0 → return 400 {"error": "Cannot delete — <count> order(s) are still linked to this user."}
    # linked = Order.query.filter_by(product_id=id).count()
    count = Order.query.filter_by(user_id=user_id).count()
    if count > 0:
        return jsonify({"error": f"Cannot delete — {count} order(s) are still linked to this user."}), 400

    try:
        db.session.delete(user)
        db.session.commit()
    # except IntegrityError as ie:
    #     db.session.rollback()
    #     print(ie) 
    #     return jsonify({'status': 'error', 'message': 'user is still referenced, integrity error'}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': 'cannot delete, SQLAlchemyError'}), 500
    except Exception:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': 'cannot delete, Server Error'}), 500

    return jsonify({'status': 'ok', 'message': f'user {user_id} deleted successfully'}), 200


def category_to_dict(category):
    return {"id": category.id, "name": category.name}


# GET /categories
@app.route('/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([category_to_dict(c) for c in categories]), 200


# POST /categories
@app.route('/categories', methods=['POST'])
def create_category():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Data is missing"}), 400

    name = data.get('name')
    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "name is required and cannot be empty"}), 400

    category = Category(name=name.strip())
    try:
        db.session.add(category)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Category name already exists"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Server error"}), 500

    return jsonify(category_to_dict(category)), 201


# PUT /categories/<id>
@app.route('/categories/<int:category_id>', methods=['PUT'])
def update_category(category_id):
    category = db.session.get(Category, category_id)
    if not category:
        return jsonify({"error": "Category not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Data is missing"}), 400

    if 'name' in data:
        name = data['name']
        if not isinstance(name, str) or not name.strip():
            return jsonify({"error": "name cannot be empty"}), 400
        category.name = name.strip()

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Category name already exists"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Server error"}), 500

    return jsonify(category_to_dict(category)), 200


# DELETE /categories/<id>
@app.route('/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if not category:
        return jsonify({"error": "Category not found"}), 404

    try:
        db.session.delete(category)
        db.session.commit()
    except IntegrityError as ie:
        db.session.rollback()
        print(ie)
        return jsonify({"error": "Cannot delete — category is still referenced"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Server error"}), 500

    return jsonify({"message": f"Category {category_id} deleted successfully"}), 200
