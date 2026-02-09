from flask import Blueprint, request, jsonify
import json
import os
import sys
sys.path.append('..')
from models.order import Order
import config

order_bp = Blueprint('order', __name__)

def load_orders():
    if os.path.exists(config.ORDERS_DB):
        with open(config.ORDERS_DB, 'r') as f:
            return json.load(f)
    return []

def save_orders(orders):
    with open(config.ORDERS_DB, 'w') as f:
        json.dump(orders, f, indent=2)

@order_bp.route('/create', methods=['POST'])
def create_order():
    data = request.json
    user_email = data.get('user_email')
    product_name = data.get('product_name')
    quantity = data.get('quantity', 1)
    
    if not all([user_email, product_name]):
        return jsonify({'error': 'User email and product name are required'}), 400
    
    orders = load_orders()
    new_order = Order(user_email, product_name, quantity).to_dict()
    orders.append(new_order)
    save_orders(orders)
    
    return jsonify({'success': True, 'order': new_order})

@order_bp.route('/track/<order_id>', methods=['GET'])
def track_order(order_id):
    orders = load_orders()
    order = next((o for o in orders if o['order_id'] == order_id), None)
    
    if order:
        return jsonify({'success': True, 'order': order})
    
    return jsonify({'error': 'Order not found'}), 404

@order_bp.route('/list', methods=['GET'])
def list_orders():
    user_email = request.args.get('user_email')
    orders = load_orders()
    
    if user_email:
        orders = [o for o in orders if o['user_email'] == user_email]
    
    return jsonify({'success': True, 'orders': orders})
