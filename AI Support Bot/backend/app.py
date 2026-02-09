from flask import Flask, request, jsonify
from flask_cors import CORS
from routes.chat import chat_bp
from routes.auth import auth_bp
from routes.ticket import ticket_bp
from routes.order import order_bp
from routes.booking import booking_bp
import config
import os

app = Flask(__name__, static_folder='../frontend', static_url_path='')
app.config['SECRET_KEY'] = config.SECRET_KEY
CORS(app)

# Create database directory if not exists
if not os.path.exists(config.DATABASE_PATH):
    os.makedirs(config.DATABASE_PATH, exist_ok=True)

# Register blueprints
app.register_blueprint(chat_bp, url_prefix='/api/chat')
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(ticket_bp, url_prefix='/api/ticket')
app.register_blueprint(order_bp, url_prefix='/api/order')
app.register_blueprint(booking_bp, url_prefix='/api/booking')

@app.route('/')
def home():
    return app.send_static_file('index.html')

@app.route('/api')
def api_info():
    return jsonify({
        'message': 'AI Customer Support Bot API',
        'status': 'running',
        'endpoints': {
            'chat': '/api/chat',
            'auth': '/api/auth',
            'ticket': '/api/ticket',
            'order': '/api/order',
            'booking': '/api/booking'
        }
    })

if __name__ == '__main__':
    app.run(debug=config.DEBUG, host='0.0.0.0', port=5000)
