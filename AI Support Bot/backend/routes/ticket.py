from flask import Blueprint, request, jsonify
import json
import os
import sys
sys.path.append('..')
from models.ticket import Ticket
from ai_chat import chatbot
import config

ticket_bp = Blueprint('ticket', __name__)

def load_tickets():
    if os.path.exists(config.TICKETS_DB):
        with open(config.TICKETS_DB, 'r') as f:
            return json.load(f)
    return []

def save_tickets(tickets):
    os.makedirs(os.path.dirname(config.TICKETS_DB), exist_ok=True)
    with open(config.TICKETS_DB, 'w') as f:
        json.dump(tickets, f, indent=2)

@ticket_bp.route('/create', methods=['POST'])
def create_ticket():
    data = request.json
    user_email = data.get('user_email')
    subject = data.get('subject')
    description = data.get('description')
    
    if not all([user_email, subject, description]):
        return jsonify({'error': 'All fields are required'}), 400
    
    tickets = load_tickets()
    new_ticket = Ticket(user_email, subject, description).to_dict()
    tickets.append(new_ticket)
    save_tickets(tickets)
    
    # Auto-generate AI solution
    prompt = f"Customer Issue: {subject}\nDescription: {description}\n\nProvide a helpful solution:"
    ai_solution = chatbot.get_response(prompt)
    new_ticket['ai_solution'] = ai_solution
    
    return jsonify({'success': True, 'ticket': new_ticket, 'message': 'Ticket created successfully'})

@ticket_bp.route('/list', methods=['GET'])
def list_tickets():
    user_email = request.args.get('user_email')
    tickets = load_tickets()
    
    if user_email:
        tickets = [t for t in tickets if t['user_email'] == user_email]
    
    return jsonify({'success': True, 'tickets': tickets})

@ticket_bp.route('/<ticket_id>', methods=['GET'])
def get_ticket(ticket_id):
    tickets = load_tickets()
    ticket = next((t for t in tickets if t['ticket_id'] == ticket_id), None)
    
    if ticket:
        return jsonify({'success': True, 'ticket': ticket})
    
    return jsonify({'error': 'Ticket not found'}), 404

@ticket_bp.route('/<ticket_id>', methods=['DELETE'])
def delete_ticket(ticket_id):
    tickets = load_tickets()
    ticket = next((t for t in tickets if t['ticket_id'] == ticket_id), None)
    
    if not ticket:
        return jsonify({'error': 'Ticket not found'}), 404
    
    tickets = [t for t in tickets if t['ticket_id'] != ticket_id]
    save_tickets(tickets)
    
    return jsonify({'success': True, 'message': 'Ticket deleted'})

@ticket_bp.route('/ai-suggest', methods=['POST'])
def ai_suggest():
    data = request.json
    description = data.get('description', '')
    
    if not description:
        return jsonify({'error': 'Description required'}), 400
    
    prompt = f"Based on this customer issue, suggest a subject line and category: {description}"
    suggestion = chatbot.get_response(prompt)
    
    return jsonify({'success': True, 'suggestion': suggestion})

@ticket_bp.route('/ai-solve', methods=['POST'])
def ai_solve():
    data = request.json
    ticket_id = data.get('ticket_id')
    
    if not ticket_id:
        return jsonify({'error': 'Ticket ID required'}), 400
    
    tickets = load_tickets()
    ticket = next((t for t in tickets if t['ticket_id'] == ticket_id), None)
    
    if not ticket:
        return jsonify({'error': 'Ticket not found'}), 404
    
    prompt = f"Customer Issue: {ticket['subject']}\nDescription: {ticket['description']}\n\nProvide a helpful solution or response:"
    solution = chatbot.get_response(prompt)
    
    return jsonify({'success': True, 'solution': solution})
