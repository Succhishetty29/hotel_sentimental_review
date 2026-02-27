import jwt
import datetime
from flask import jsonify, request, current_app
from models import db, User # Import db and User model

def register_user():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')

    if not username or not password or not email:
        return jsonify({'message': 'Missing username, email, or password'}), 400

    # Check if user already exists
    user = User.query.filter_by(email=email).first()
    if user:
        return jsonify({'message': 'User already exists'}), 409

    # Create new user
    new_user = User(username=username, email=email)
    new_user.set_password(password) # Hash password using the User model method
    
    db.session.add(new_user)
    db.session.commit()

    return jsonify({'message': 'User registered successfully'}), 201

def login_user():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'message': 'Missing email or password'}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password): # Check password using the User model method
        return jsonify({'message': 'Invalid credentials'}), 401

    token = jwt.encode({
        'user_id': user.id, # Use user.id from SQLAlchemy object
        'role': user.role,   # Use user.role from SQLAlchemy object
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, current_app.config['JWT_SECRET_KEY'], algorithm="HS256") # Get SECRET_KEY from config

    return jsonify({'token': token, 'role': user.role})
