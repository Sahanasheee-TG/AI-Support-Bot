from flask import Blueprint, request, jsonify
import json
import os
import sys
import uuid
from datetime import datetime
sys.path.append('..')
from ai_chat import chatbot
import config

booking_bp = Blueprint('booking', __name__)

def load_bookings():
    if os.path.exists(config.BOOKINGS_DB):
        with open(config.BOOKINGS_DB, 'r') as f:
            return json.load(f)
    return []

def save_bookings(bookings):
    os.makedirs(os.path.dirname(config.BOOKINGS_DB), exist_ok=True)
    with open(config.BOOKINGS_DB, 'w') as f:
        json.dump(bookings, f, indent=2)

@booking_bp.route('/search', methods=['POST'])
def search_flights():
    data = request.json
    origin = data.get('origin')
    destination = data.get('destination')
    date = data.get('date')
    travel_type = data.get('type', 'flight')
    
    if not all([origin, destination, date]):
        return jsonify({'error': 'Origin, destination and date required'}), 400
    
    # Mock flight data
    mock_results = [
        {
            'id': str(uuid.uuid4())[:8],
            'type': travel_type,
            'origin': origin,
            'destination': destination,
            'date': date,
            'departure': '08:00 AM',
            'arrival': '10:30 AM',
            'duration': '2h 30m',
            'price': 3500,
            'airline': 'IndiGo',
            'available': True
        },
        {
            'id': str(uuid.uuid4())[:8],
            'type': travel_type,
            'origin': origin,
            'destination': destination,
            'date': date,
            'departure': '02:00 PM',
            'arrival': '04:45 PM',
            'duration': '2h 45m',
            'price': 4200,
            'airline': 'Air India',
            'available': True
        },
        {
            'id': str(uuid.uuid4())[:8],
            'type': travel_type,
            'origin': origin,
            'destination': destination,
            'date': date,
            'departure': '06:30 PM',
            'arrival': '09:00 PM',
            'duration': '2h 30m',
            'price': 3800,
            'airline': 'SpiceJet',
            'available': True
        }
    ]
    
    return jsonify({'success': True, 'results': mock_results})

@booking_bp.route('/book', methods=['POST'])
def book_ticket():
    data = request.json
    user_email = data.get('user_email')
    booking_data = data.get('booking')
    
    if not all([user_email, booking_data]):
        return jsonify({'error': 'User email and booking data required'}), 400
    
    bookings = load_bookings()
    
    new_booking = {
        'booking_id': 'BK' + str(uuid.uuid4())[:8].upper(),
        'user_email': user_email,
        'type': booking_data.get('type'),
        'origin': booking_data.get('origin'),
        'destination': booking_data.get('destination'),
        'date': booking_data.get('date'),
        'departure': booking_data.get('departure'),
        'arrival': booking_data.get('arrival'),
        'duration': booking_data.get('duration'),
        'price': booking_data.get('price'),
        'airline': booking_data.get('airline'),
        'status': 'Confirmed',
        'booked_at': datetime.now().isoformat()
    }
    
    bookings.append(new_booking)
    save_bookings(bookings)
    
    return jsonify({'success': True, 'booking': new_booking})

@booking_bp.route('/list', methods=['GET'])
def list_bookings():
    user_email = request.args.get('user_email')
    bookings = load_bookings()
    
    if user_email:
        bookings = [b for b in bookings if b['user_email'] == user_email]
    
    return jsonify({'success': True, 'bookings': bookings})

@booking_bp.route('/<booking_id>', methods=['DELETE'])
def cancel_booking(booking_id):
    bookings = load_bookings()
    booking = next((b for b in bookings if b['booking_id'] == booking_id), None)
    
    if not booking:
        return jsonify({'error': 'Booking not found'}), 404
    
    bookings = [b for b in bookings if b['booking_id'] != booking_id]
    save_bookings(bookings)
    
    return jsonify({'success': True, 'message': 'Booking cancelled'})