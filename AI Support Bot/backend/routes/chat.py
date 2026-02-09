from flask import Blueprint, request, jsonify
import sys
sys.path.append('..')
from ai_chat import chatbot

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/message', methods=['POST'])
def send_message():
    data = request.json
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({'error': 'Message is required'}), 400
    
    response = chatbot.get_response(user_message)
    
    return jsonify({
        'success': True,
        'response': response,
        'user_message': user_message
    })

@chat_bp.route('/reset', methods=['POST'])
def reset_chat():
    chatbot.reset_chat()
    return jsonify({'success': True, 'message': 'Chat reset successfully'})
