const API_BASE = 'http://localhost:5000/api';
let isLoggedIn = false;
let currentUser = null;

// Navigation
function switchSection(sectionName) {
    document.querySelectorAll('.nav-item').forEach(b => b.classList.remove('active'));
    const targetBtns = document.querySelectorAll(`[data-section="${sectionName}"]`);
    targetBtns.forEach(btn => btn.classList.add('active'));
    
    document.querySelectorAll('section').forEach(s => s.classList.remove('active'));
    document.getElementById(sectionName).classList.add('active');
    
    if (sectionName === 'tickets') {
        loadTickets();
        document.getElementById('user-info-tickets').textContent = document.getElementById('user-info').textContent;
    }
}

document.addEventListener('click', (e) => {
    if (e.target.classList.contains('nav-item')) {
        const section = e.target.dataset.section;
        switchSection(section);
    }
});

// Chat functionality
const chatMessages = document.getElementById('chat-messages');
const messageInput = document.getElementById('message-input');
const sendBtn = document.getElementById('send-btn');
const clearChatBtn = document.getElementById('clear-chat-btn');

function addMessage(message, isUser = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
    
    const time = new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    messageDiv.innerHTML = `
        <div>${message.replace(/\n/g, '<br>')}</div>
        <small class="timestamp">${time}</small>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTyping() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.id = 'typing';
    typingDiv.innerHTML = '<span></span><span></span><span></span>';
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTyping() {
    const typing = document.getElementById('typing');
    if (typing) typing.remove();
}

async function sendMessage() {
    const message = messageInput.value.trim();
    if (!message) return;
    
    addMessage(message, true);
    messageInput.value = '';
    sendBtn.disabled = true;
    
    showTyping();
    
    try {
        const response = await fetch(`${API_BASE}/chat/message`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message })
        });
        
        const data = await response.json();
        hideTyping();
        addMessage(data.response || 'Sorry, I could not process your request.');
    } catch (error) {
        hideTyping();
        addMessage('Error connecting to server.');
    } finally {
        sendBtn.disabled = false;
    }
}

function clearChat() {
    if (confirm('Clear all chat messages?')) {
        chatMessages.innerHTML = '';
        addMessage('Hello! How can I help you today?');
    }
}

sendBtn.addEventListener('click', sendMessage);
messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') sendMessage();
});
clearChatBtn.addEventListener('click', clearChat);

// Voice recognition functionality
const voiceBtn = document.getElementById('voice-btn');
let isRecording = false;
let mediaRecorder;
let audioChunks = [];

function startVoiceRecognition() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        alert('Voice recognition not supported in this browser');
        return;
    }
    
    if (isRecording) {
        stopRecording();
        return;
    }
    
    navigator.mediaDevices.getUserMedia({ audio: true })
        .then(stream => {
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];
            
            mediaRecorder.ondataavailable = event => {
                audioChunks.push(event.data);
            };
            
            mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                await processVoiceInput(audioBlob);
                stream.getTracks().forEach(track => track.stop());
            };
            
            mediaRecorder.start();
            isRecording = true;
            voiceBtn.textContent = '⏹️';
            voiceBtn.title = 'Stop Recording';
        })
        .catch(error => {
            alert('Microphone access denied');
        });
}

function stopRecording() {
    if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
        isRecording = false;
        voiceBtn.textContent = '🎤';
        voiceBtn.title = 'Voice Input';
    }
}

async function processVoiceInput(audioBlob) {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'voice.wav');
    
    try {
        const response = await fetch(`${API_BASE}/voice/speech-to-text`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        if (data.success) {
            messageInput.value = data.text;
            messageInput.focus();
        } else {
            alert('Voice recognition failed: ' + data.error);
        }
    } catch (error) {
        alert('Error processing voice input');
    }
}

voiceBtn.addEventListener('click', startVoiceRecognition);

// Ticket functionality
const ticketEmail = document.getElementById('ticket-email');
const ticketSubject = document.getElementById('ticket-subject');
const ticketDescription = document.getElementById('ticket-description');
const createTicketBtn = document.getElementById('create-ticket-btn');
const aiSuggestBtn = document.getElementById('ai-suggest-btn');
const ticketsDisplay = document.getElementById('tickets-display');

async function aiSuggest() {
    const description = ticketDescription.value.trim();
    
    if (!description) {
        alert('Please enter a description first');
        return;
    }
    
    aiSuggestBtn.disabled = true;
    aiSuggestBtn.textContent = '⏳ Thinking...';
    
    try {
        const response = await fetch(`${API_BASE}/ticket/ai-suggest`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ description })
        });
        
        const data = await response.json();
        if (data.success) {
            ticketSubject.value = data.suggestion.split('\n')[0].replace(/["']/g, '');
        }
    } catch (error) {
        alert('AI suggestion failed');
    } finally {
        aiSuggestBtn.disabled = false;
        aiSuggestBtn.textContent = '✨ AI Suggest Subject';
    }
}

async function createTicket() {
    const email = ticketEmail.value.trim();
    const subject = ticketSubject.value.trim();
    const description = ticketDescription.value.trim();
    
    if (!email || !subject || !description) {
        alert('All fields are required');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/ticket/create`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_email: email,
                subject: subject,
                description: description
            })
        });
        
        const data = await response.json();
        if (data.success) {
            alert('Ticket created successfully!');
            ticketEmail.value = '';
            ticketSubject.value = '';
            ticketDescription.value = '';
            loadTickets();
        } else {
            alert('Error creating ticket: ' + data.error);
        }
    } catch (error) {
        alert('Error connecting to server');
    }
}

async function deleteTicket(ticketId) {
    if (!confirm('Are you sure you want to delete this ticket?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/ticket/${ticketId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        if (data.success) {
            alert('Ticket deleted!');
            loadTickets();
        }
    } catch (error) {
        alert('Error deleting ticket');
    }
}

async function loadTickets() {
    const email = ticketEmail.value.trim();
    
    try {
        const url = email ? `${API_BASE}/ticket/list?user_email=${email}` : `${API_BASE}/ticket/list`;
        const response = await fetch(url);
        const data = await response.json();
        
        if (data.success) {
            displayTickets(data.tickets);
        }
    } catch (error) {
        ticketsDisplay.innerHTML = '<p>Error loading tickets</p>';
    }
}

function displayTickets(tickets) {
    if (tickets.length === 0) {
        ticketsDisplay.innerHTML = '<p>No tickets found</p>';
        return;
    }
    
    ticketsDisplay.innerHTML = tickets.map(ticket => `
        <div class="ticket-item">
            <div class="ticket-id">ID: ${ticket.ticket_id}</div>
            <div class="ticket-subject">${ticket.subject}</div>
            <div class="ticket-status">${ticket.status}</div>
            <p><strong>Issue:</strong> ${ticket.description}</p>
            <div class="ai-solution-box" id="solution-${ticket.ticket_id}" style="display: none;">
                <div class="ai-badge">🤖 AI Assistant</div>
                <div class="solution-content"></div>
            </div>
            <div class="ticket-actions">
                <button class="ai-solve-btn" onclick="getAISolution('${ticket.ticket_id}')">✨ Get AI Solution</button>
                <button class="delete-btn" onclick="deleteTicket('${ticket.ticket_id}')">🗑️ Delete</button>
            </div>
            <small>Created: ${new Date(ticket.created_at).toLocaleString()}</small>
        </div>
    `).join('');
}

async function getAISolution(ticketId) {
    const solutionBox = document.getElementById(`solution-${ticketId}`);
    const solutionContent = solutionBox.querySelector('.solution-content');
    
    solutionContent.innerHTML = '<div class="loading">⏳ AI is thinking...</div>';
    solutionBox.style.display = 'block';
    
    try {
        const response = await fetch(`${API_BASE}/ticket/ai-solve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ticket_id: ticketId })
        });
        
        const data = await response.json();
        if (data.success) {
            solutionContent.innerHTML = data.solution.replace(/\n/g, '<br>');
        } else {
            solutionContent.innerHTML = 'Error getting solution';
        }
    } catch (error) {
        solutionContent.innerHTML = 'Error connecting to AI';
    }
}

createTicketBtn.addEventListener('click', createTicket);
aiSuggestBtn.addEventListener('click', aiSuggest);

// Auth functionality
const loginEmail = document.getElementById('login-email');
const loginPassword = document.getElementById('login-password');
const loginBtn = document.getElementById('login-btn');
const registerBtn = document.getElementById('register-btn');

async function login() {
    const email = loginEmail.value.trim();
    const password = loginPassword.value.trim();
    
    if (!email || !password) {
        alert('Email and password are required');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        if (data.success) {
            isLoggedIn = true;
            currentUser = data.user;
            ticketEmail.value = email;
            
            // Show chat interface
            document.getElementById('auth').classList.remove('active');
            document.getElementById('chat').classList.add('active');
            
            // Show user info and logout button
            document.getElementById('user-info').textContent = '👤 ' + email;
            document.querySelectorAll('.logout-btn').forEach(btn => btn.style.display = 'block');
            
            alert('Login successful! Welcome ' + email);
            
            // Switch to Chat and add welcome message
            setTimeout(() => {
                switchSection('chat');
                if (chatMessages.children.length === 0) {
                    addMessage('Hello! How can I help you today?');
                }
            }, 500);
        } else {
            alert('Login failed: ' + data.error);
        }
    } catch (error) {
        alert('Error connecting to server');
    }
}

async function register() {
    const email = loginEmail.value.trim();
    const password = loginPassword.value.trim();
    
    if (!email || !password) {
        alert('Email and password are required');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        if (data.success) {
            alert('Registration successful!');
        } else {
            alert('Registration failed: ' + data.error);
        }
    } catch (error) {
        alert('Error connecting to server');
    }
}

loginBtn.addEventListener('click', login);
registerBtn.addEventListener('click', register);

// Booking functionality
const travelType = document.getElementById('travel-type');
const origin = document.getElementById('origin');
const destination = document.getElementById('destination');
const travelDate = document.getElementById('travel-date');
const searchBtn = document.getElementById('search-btn');
const searchResults = document.getElementById('search-results');
const bookingsDisplay = document.getElementById('bookings-display');

async function searchTravel() {
    const originVal = origin.value.trim();
    const destVal = destination.value.trim();
    const dateVal = travelDate.value;
    const typeVal = travelType.value;
    
    if (!originVal || !destVal || !dateVal) {
        alert('Please fill all fields');
        return;
    }
    
    searchBtn.disabled = true;
    searchBtn.textContent = '⏳ Searching...';
    searchResults.innerHTML = '<div class="loading">Searching for best options...</div>';
    
    try {
        const response = await fetch(`${API_BASE}/booking/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                origin: originVal,
                destination: destVal,
                date: dateVal,
                type: typeVal
            })
        });
        
        const data = await response.json();
        if (data.success) {
            displaySearchResults(data.results);
        }
    } catch (error) {
        searchResults.innerHTML = '<p>Error searching</p>';
    } finally {
        searchBtn.disabled = false;
        searchBtn.textContent = '🔍 Search';
    }
}

function displaySearchResults(results) {
    if (results.length === 0) {
        searchResults.innerHTML = '<p>No results found</p>';
        return;
    }
    
    searchResults.innerHTML = '<h3>Available Options</h3>' + results.map(result => `
        <div class="result-item">
            <div class="result-header">
                <span class="airline">✈️ ${result.airline}</span>
                <span class="price">₹${result.price}</span>
            </div>
            <div class="result-details">
                <div><strong>${result.origin}</strong> → <strong>${result.destination}</strong></div>
                <div>🕐 ${result.departure} - ${result.arrival} (${result.duration})</div>
                <div>📅 ${result.date}</div>
            </div>
            <button class="book-btn" onclick='bookNow(${JSON.stringify(result)})'>
                ✅ Book Now - ₹${result.price}
            </button>
        </div>
    `).join('');
}

async function bookNow(bookingData) {
    if (!currentUser) {
        alert('Please login first');
        return;
    }
    
    if (!confirm(`Confirm booking for ₹${bookingData.price}?`)) return;
    
    try {
        const response = await fetch(`${API_BASE}/booking/book`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_email: currentUser.email,
                booking: bookingData
            })
        });
        
        const data = await response.json();
        if (data.success) {
            alert(`Booking confirmed! ID: ${data.booking.booking_id}`);
            loadBookings();
            searchResults.innerHTML = '';
        }
    } catch (error) {
        alert('Booking failed');
    }
}

async function loadBookings() {
    if (!currentUser) return;
    
    try {
        const response = await fetch(`${API_BASE}/booking/list?user_email=${currentUser.email}`);
        const data = await response.json();
        
        if (data.success) {
            displayBookings(data.bookings);
        }
    } catch (error) {
        bookingsDisplay.innerHTML = '<p>Error loading bookings</p>';
    }
}

function displayBookings(bookings) {
    if (bookings.length === 0) {
        bookingsDisplay.innerHTML = '<p>No bookings yet</p>';
        return;
    }
    
    bookingsDisplay.innerHTML = bookings.map(booking => `
        <div class="booking-item">
            <div class="booking-id">ID: ${booking.booking_id}</div>
            <div class="booking-status">${booking.status}</div>
            <div><strong>${booking.origin}</strong> → <strong>${booking.destination}</strong></div>
            <div>✈️ ${booking.airline} | 📅 ${booking.date}</div>
            <div>🕐 ${booking.departure} - ${booking.arrival}</div>
            <div class="booking-price">₹${booking.price}</div>
            <button class="cancel-btn" onclick="cancelBooking('${booking.booking_id}')">
                ❌ Cancel Booking
            </button>
        </div>
    `).join('');
}

async function cancelBooking(bookingId) {
    if (!confirm('Cancel this booking?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/booking/${bookingId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        if (data.success) {
            alert('Booking cancelled!');
            loadBookings();
        }
    } catch (error) {
        alert('Error cancelling booking');
    }
}

searchBtn.addEventListener('click', searchTravel);

// Initialize - Don't add welcome message until logged in

// Logout function
function logout() {
    if (!confirm('Are you sure you want to logout?')) return;
    
    isLoggedIn = false;
    currentUser = null;
    loginEmail.value = '';
    loginPassword.value = '';
    ticketEmail.value = '';
    
    // Show auth interface
    document.querySelectorAll('section').forEach(s => s.classList.remove('active'));
    document.getElementById('auth').classList.add('active');
    
    // Hide user info and logout button
    document.getElementById('user-info').textContent = '';
    document.querySelectorAll('.logout-btn').forEach(btn => btn.style.display = 'none');
    
    // Clear chat
    chatMessages.innerHTML = '';
    alert('Logged out successfully!');
}