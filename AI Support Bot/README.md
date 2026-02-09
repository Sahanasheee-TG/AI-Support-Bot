# AI Customer Support Bot

A complete AI-powered customer support system with chat, ticketing, and user management.

## Features

- **AI Chat**: Powered by Google Gemini AI for intelligent responses
- **Ticket System**: Create and track support tickets
- **User Authentication**: Register and login functionality
- **Order Management**: Track orders and status
- **Responsive Design**: Works on desktop and mobile

## Setup Instructions

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure API Key
Edit `backend/config.py` and add your Google Gemini API key:
```python
GEMINI_API_KEY = "your_actual_api_key_here"
```

### 3. Start the Application
**Option A: Use the batch file (Windows)**
```bash
start.bat
```

**Option B: Manual start**
```bash
cd backend
python run.py
```

### 4. Access the Application
Open your browser and go to: `http://localhost:5000`

## Project Structure

```
AIcbp/
├── backend/
│   ├── models/          # Data models
│   ├── routes/          # API endpoints
│   ├── database/        # JSON database files
│   ├── app.py          # Flask application
│   ├── config.py       # Configuration
│   └── ai_chat.py      # AI chatbot logic
├── frontend/
│   ├── css/            # Stylesheets
│   ├── js/             # JavaScript
│   └── index.html      # Main HTML file
└── docs/               # Documentation
```

## API Endpoints

- `POST /api/chat/message` - Send message to AI
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login
- `POST /api/ticket/create` - Create support ticket
- `GET /api/ticket/list` - List tickets
- `POST /api/order/create` - Create order
- `GET /api/order/track/<id>` - Track order

## Getting Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key to `backend/config.py`

## Usage

1. **Chat**: Click on "Chat" tab and start messaging with the AI
2. **Tickets**: Create support tickets and track their status
3. **Login**: Register/login to manage your tickets and orders

## Troubleshooting

- Make sure Python 3.7+ is installed
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that the Gemini API key is correctly configured
- Verify the Flask server is running on port 5000