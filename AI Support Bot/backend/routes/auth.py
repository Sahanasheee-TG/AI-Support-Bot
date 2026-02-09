from flask import Blueprint, request, jsonify
import json
import os
import sys
sys.path.append('..')
from models.user import User
import config

auth_bp = Blueprint('auth', __name__)

def load_users():
    if os.path.exists(config.USERS_DB):
        with open(config.USERS_DB, 'r') as f:
            return json.load(f)
    return []

def save_users(users):
    os.makedirs(os.path.dirname(config.USERS_DB), exist_ok=True)
    with open(config.USERS_DB, 'w') as f:
        json.dump(users, f, indent=2)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    username = email.split('@')[0]  # Use email prefix as username
    
    if not all([email, password]):
        return jsonify({'error': 'Email and password are required'}), 400
    
    users = load_users()
    
    if any(u['email'] == email for u in users):
        return jsonify({'error': 'Email already exists'}), 400
    
    new_user = User(username, email, password).to_dict()
    users.append(new_user)
    save_users(users)
    
    return jsonify({'success': True, 'message': 'Registration successful', 'user': new_user})

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    if not all([email, password]):
        return jsonify({'error': 'Email and password are required'}), 400
    
    users = load_users()
    user = next((u for u in users if u['email'] == email and u['password'] == password), None)
    
    if user:
        return jsonify({'success': True, 'message': 'Login successful', 'user': user})
    
    return jsonify({'error': 'Invalid credentials'}), 401
