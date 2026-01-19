"""
FastAPI Web Application for Advanced Dialogue State Tracking
Provides RESTful API and web interface for interactive dialogue testing.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import uvicorn
import json
from datetime import datetime
import logging

# Import our modules
from mock_database import MockDatabase
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from dialogue_tracker import AdvancedDialogueStateTracker, IntentType, SlotType

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Advanced Dialogue State Tracking API",
    description="A modern dialogue state tracking system with confidence scoring and multi-turn context",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
db = MockDatabase()
tracker = AdvancedDialogueStateTracker()

# Pydantic models for API
class UserInput(BaseModel):
    text: str = Field(..., description="User input text")
    session_id: Optional[str] = Field(None, description="Session identifier")

class IntentSlotRequest(BaseModel):
    user_input: str = Field(..., description="User input text")
    intent: str = Field(..., description="Detected intent")
    slots: Dict[str, str] = Field(..., description="Extracted slots")

class DialogueStateResponse(BaseModel):
    current_intent: Optional[str]
    slots: Dict[str, Any]
    confidence_score: float
    conversation_history: List[Dict[str, Any]]
    context: Dict[str, Any]
    last_updated: str

class FlightSearchRequest(BaseModel):
    from_location: str
    to_location: str
    departure_date: Optional[str] = None
    class_type: Optional[str] = None

class FlightSearchResponse(BaseModel):
    flights: List[Dict[str, Any]]
    total_count: int
    search_criteria: Dict[str, Any]

# API Routes
@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main web interface."""
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Advanced Dialogue State Tracking</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                overflow: hidden;
            }
            
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }
            
            .header h1 {
                font-size: 2.5rem;
                margin-bottom: 10px;
                font-weight: 300;
            }
            
            .header p {
                font-size: 1.1rem;
                opacity: 0.9;
            }
            
            .main-content {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 30px;
                padding: 30px;
            }
            
            .chat-section {
                background: #f8f9fa;
                border-radius: 15px;
                padding: 25px;
            }
            
            .chat-header {
                display: flex;
                justify-content: between;
                align-items: center;
                margin-bottom: 20px;
            }
            
            .chat-header h2 {
                color: #333;
                font-size: 1.5rem;
            }
            
            .reset-btn {
                background: #dc3545;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 8px;
                cursor: pointer;
                font-size: 0.9rem;
                transition: background 0.3s;
            }
            
            .reset-btn:hover {
                background: #c82333;
            }
            
            .chat-messages {
                height: 400px;
                overflow-y: auto;
                border: 1px solid #e9ecef;
                border-radius: 10px;
                padding: 15px;
                background: white;
                margin-bottom: 20px;
            }
            
            .message {
                margin-bottom: 15px;
                padding: 12px;
                border-radius: 10px;
                max-width: 80%;
            }
            
            .user-message {
                background: #007bff;
                color: white;
                margin-left: auto;
                text-align: right;
            }
            
            .system-message {
                background: #e9ecef;
                color: #333;
            }
            
            .input-section {
                display: flex;
                gap: 10px;
            }
            
            .message-input {
                flex: 1;
                padding: 12px;
                border: 1px solid #ddd;
                border-radius: 8px;
                font-size: 1rem;
                outline: none;
            }
            
            .message-input:focus {
                border-color: #007bff;
                box-shadow: 0 0 0 2px rgba(0,123,255,0.25);
            }
            
            .send-btn {
                background: #28a745;
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: 8px;
                cursor: pointer;
                font-size: 1rem;
                transition: background 0.3s;
            }
            
            .send-btn:hover {
                background: #218838;
            }
            
            .state-section {
                background: #f8f9fa;
                border-radius: 15px;
                padding: 25px;
            }
            
            .state-section h2 {
                color: #333;
                font-size: 1.5rem;
                margin-bottom: 20px;
            }
            
            .state-display {
                background: white;
                border: 1px solid #e9ecef;
                border-radius: 10px;
                padding: 20px;
                margin-bottom: 20px;
            }
            
            .state-item {
                margin-bottom: 15px;
                padding: 10px;
                background: #f8f9fa;
                border-radius: 8px;
            }
            
            .state-item h4 {
                color: #495057;
                margin-bottom: 8px;
                font-size: 1rem;
            }
            
            .slot-item {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 8px 12px;
                background: white;
                border-radius: 6px;
                margin: 5px 0;
                border-left: 4px solid #007bff;
            }
            
            .slot-value {
                font-weight: 500;
                color: #333;
            }
            
            .confidence-badge {
                background: #28a745;
                color: white;
                padding: 2px 8px;
                border-radius: 12px;
                font-size: 0.8rem;
            }
            
            .confidence-low {
                background: #dc3545;
            }
            
            .confidence-medium {
                background: #ffc107;
                color: #333;
            }
            
            .quick-actions {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 10px;
                margin-top: 20px;
            }
            
            .quick-btn {
                background: #6c757d;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 8px;
                cursor: pointer;
                font-size: 0.9rem;
                transition: background 0.3s;
            }
            
            .quick-btn:hover {
                background: #5a6268;
            }
            
            .quick-btn.primary {
                background: #007bff;
            }
            
            .quick-btn.primary:hover {
                background: #0056b3;
            }
            
            @media (max-width: 768px) {
                .main-content {
                    grid-template-columns: 1fr;
                }
                
                .header h1 {
                    font-size: 2rem;
                }
                
                .container {
                    margin: 10px;
                    border-radius: 15px;
                }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 Advanced Dialogue State Tracking</h1>
                <p>Interactive conversation testing with real-time state tracking</p>
            </div>
            
            <div class="main-content">
                <div class="chat-section">
                    <div class="chat-header">
                        <h2>💬 Chat Interface</h2>
                        <button class="reset-btn" onclick="resetConversation()">Reset</button>
                    </div>
                    
                    <div class="chat-messages" id="chatMessages">
                        <div class="message system-message">
                            <strong>System:</strong> Hello! I'm your flight booking assistant. How can I help you today?
                        </div>
                    </div>
                    
                    <div class="input-section">
                        <input type="text" class="message-input" id="messageInput" 
                               placeholder="Type your message here..." 
                               onkeypress="handleKeyPress(event)">
                        <button class="send-btn" onclick="sendMessage()">Send</button>
                    </div>
                    
                    <div class="quick-actions">
                        <button class="quick-btn" onclick="quickMessage('Book a flight from New York to Paris')">
                            Book Flight
                        </button>
                        <button class="quick-btn" onclick="quickMessage('I want to depart tomorrow evening')">
                            Set Time
                        </button>
                        <button class="quick-btn" onclick="quickMessage('Make it business class')">
                            Set Class
                        </button>
                        <button class="quick-btn primary" onclick="quickMessage('Show me available flights')">
                            Show Flights
                        </button>
                    </div>
                </div>
                
                <div class="state-section">
                    <h2>📊 Dialogue State</h2>
                    <div class="state-display" id="stateDisplay">
                        <div class="state-item">
                            <h4>Current Intent</h4>
                            <div id="currentIntent">None</div>
                        </div>
                        
                        <div class="state-item">
                            <h4>Confidence Score</h4>
                            <div id="confidenceScore">0.00</div>
                        </div>
                        
                        <div class="state-item">
                            <h4>Extracted Slots</h4>
                            <div id="slotsDisplay">No slots extracted yet</div>
                        </div>
                        
                        <div class="state-item">
                            <h4>Context Information</h4>
                            <div id="contextDisplay">No context available</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            let sessionId = 'session_' + Date.now();
            
            function handleKeyPress(event) {
                if (event.key === 'Enter') {
                    sendMessage();
                }
            }
            
            function quickMessage(message) {
                document.getElementById('messageInput').value = message;
                sendMessage();
            }
            
            async function sendMessage() {
                const input = document.getElementById('messageInput');
                const message = input.value.trim();
                
                if (!message) return;
                
                // Add user message to chat
                addMessage(message, 'user');
                input.value = '';
                
                try {
                    // Send to API
                    const response = await fetch('/api/process-message', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            text: message,
                            session_id: sessionId
                        })
                    });
                    
                    const data = await response.json();
                    
                    // Add system response
                    addMessage(data.response, 'system');
                    
                    // Update state display
                    updateStateDisplay(data.state);
                    
                } catch (error) {
                    console.error('Error:', error);
                    addMessage('Sorry, there was an error processing your message.', 'system');
                }
            }
            
            function addMessage(text, type) {
                const messagesDiv = document.getElementById('chatMessages');
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${type}-message`;
                
                const prefix = type === 'user' ? 'You' : 'Assistant';
                messageDiv.innerHTML = `<strong>${prefix}:</strong> ${text}`;
                
                messagesDiv.appendChild(messageDiv);
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }
            
            function updateStateDisplay(state) {
                // Update current intent
                document.getElementById('currentIntent').textContent = 
                    state.current_intent || 'None';
                
                // Update confidence score
                const confidence = state.confidence_score || 0;
                document.getElementById('confidenceScore').textContent = 
                    confidence.toFixed(2);
                
                // Update slots
                const slotsDiv = document.getElementById('slotsDisplay');
                if (state.slots && Object.keys(state.slots).length > 0) {
                    slotsDiv.innerHTML = Object.entries(state.slots)
                        .map(([key, slot]) => `
                            <div class="slot-item">
                                <span class="slot-value">${key}: ${slot.value}</span>
                                <span class="confidence-badge ${getConfidenceClass(slot.confidence)}">
                                    ${(slot.confidence * 100).toFixed(0)}%
                                </span>
                            </div>
                        `).join('');
                } else {
                    slotsDiv.textContent = 'No slots extracted yet';
                }
                
                // Update context
                const contextDiv = document.getElementById('contextDisplay');
                if (state.context && Object.keys(state.context).length > 0) {
                    contextDiv.innerHTML = Object.entries(state.context)
                        .map(([key, value]) => `
                            <div><strong>${key}:</strong> ${value}</div>
                        `).join('');
                } else {
                    contextDiv.textContent = 'No context available';
                }
            }
            
            function getConfidenceClass(confidence) {
                if (confidence >= 0.8) return '';
                if (confidence >= 0.5) return 'confidence-medium';
                return 'confidence-low';
            }
            
            function resetConversation() {
                fetch('/api/reset-state', { method: 'POST' })
                    .then(() => {
                        document.getElementById('chatMessages').innerHTML = 
                            '<div class="message system-message"><strong>System:</strong> Hello! I\'m your flight booking assistant. How can I help you today?</div>';
                        updateStateDisplay({});
                        sessionId = 'session_' + Date.now();
                    })
                    .catch(error => console.error('Error resetting:', error));
            }
        </script>
    </body>
    </html>
    """

@app.post("/api/process-message")
async def process_message(request: UserInput):
    """Process user message and update dialogue state."""
    try:
        # Simple intent detection (in a real system, you'd use NLP models)
        intent = detect_intent(request.text)
        slots = extract_slots(request.text, intent)
        
        # Update dialogue state
        state = tracker.update_state(request.text, intent, slots)
        
        # Generate response
        response = generate_response(intent, slots, state)
        
        return {
            "response": response,
            "state": state.to_dict(),
            "intent": intent.value,
            "slots": slots
        }
        
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/reset-state")
async def reset_state():
    """Reset the dialogue state."""
    tracker.reset_state()
    return {"message": "State reset successfully"}

@app.get("/api/state")
async def get_state():
    """Get current dialogue state."""
    return tracker.get_state_dict()

@app.post("/api/search-flights")
async def search_flights(request: FlightSearchRequest):
    """Search for flights based on criteria."""
    try:
        flights = db.search_flights(
            request.from_location,
            request.to_location,
            request.departure_date,
            request.class_type
        )
        
        flights_data = [{
            "flight_id": flight.flight_id,
            "airline": flight.airline,
            "departure_time": flight.departure_time,
            "arrival_time": flight.arrival_time,
            "duration": flight.duration,
            "price": flight.price,
            "class_type": flight.class_type,
            "available_seats": flight.available_seats
        } for flight in flights]
        
        return FlightSearchResponse(
            flights=flights_data,
            total_count=len(flights_data),
            search_criteria={
                "from": request.from_location,
                "to": request.to_location,
                "departure_date": request.departure_date,
                "class_type": request.class_type
            }
        )
        
    except Exception as e:
        logger.error(f"Error searching flights: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sample-dialogues")
async def get_sample_dialogues():
    """Get sample dialogue conversations."""
    return {"dialogues": db.sample_dialogues}

@app.get("/api/ontologies")
async def get_ontologies():
    """Get slot ontologies."""
    return {"ontologies": db.slot_ontologies}

@app.get("/api/airports")
async def get_airports():
    """Get airport information."""
    airports_data = {
        code: {
            "code": airport.code,
            "name": airport.name,
            "city": airport.city,
            "country": airport.country,
            "timezone": airport.timezone
        } for code, airport in db.airports.items()
    }
    return {"airports": airports_data}

# Helper functions
def detect_intent(text: str) -> IntentType:
    """Simple intent detection based on keywords."""
    text_lower = text.lower()
    
    if any(word in text_lower for word in ["book", "reserve", "find flight"]):
        return IntentType.BOOK_FLIGHT
    elif any(word in text_lower for word in ["depart", "leave", "departure"]):
        return IntentType.SET_DEPARTURE_TIME
    elif any(word in text_lower for word in ["arrive", "arrival"]):
        return IntentType.SET_ARRIVAL_TIME
    elif any(word in text_lower for word in ["change", "modify", "update"]):
        return IntentType.CHANGE_BOOKING
    elif any(word in text_lower for word in ["cancel", "delete"]):
        return IntentType.CANCEL_BOOKING
    elif any(word in text_lower for word in ["show", "list", "available", "flights"]):
        return IntentType.GET_FLIGHT_INFO
    elif any(word in text_lower for word in ["hello", "hi", "hey"]):
        return IntentType.GREETING
    elif any(word in text_lower for word in ["bye", "goodbye", "thanks"]):
        return IntentType.GOODBYE
    else:
        return IntentType.UNKNOWN

def extract_slots(text: str, intent: IntentType) -> Dict[str, str]:
    """Simple slot extraction based on patterns."""
    slots = {}
    text_lower = text.lower()
    
    # Location extraction
    for city in db.slot_ontologies["locations"]["cities"]:
        if city.lower() in text_lower:
            if "from" in text_lower and text_lower.index(city.lower()) > text_lower.index("from"):
                slots["from"] = city
            elif "to" in text_lower and text_lower.index(city.lower()) > text_lower.index("to"):
                slots["to"] = city
    
    # Time extraction
    for time_expr in db.slot_ontologies["time_expressions"]["times_of_day"]:
        if time_expr in text_lower:
            if "depart" in text_lower or "leave" in text_lower:
                slots["departure_time"] = time_expr
            elif "arrive" in text_lower:
                slots["arrival_time"] = time_expr
    
    # Class type extraction
    for class_type in db.slot_ontologies["class_types"]:
        if class_type in text_lower:
            slots["class_type"] = class_type
    
    # Passenger count extraction
    import re
    passenger_match = re.search(r'(\d+)\s*(passenger|person|people)', text_lower)
    if passenger_match:
        slots["passenger_count"] = passenger_match.group(1)
    
    return slots

def generate_response(intent: IntentType, slots: Dict[str, str], state) -> str:
    """Generate appropriate response based on intent and state."""
    if intent == IntentType.GREETING:
        return "Hello! I'm your flight booking assistant. How can I help you today?"
    
    elif intent == IntentType.BOOK_FLIGHT:
        if "from" in slots and "to" in slots:
            return f"I'd be happy to help you book a flight from {slots['from']} to {slots['to']}. When would you like to travel?"
        else:
            return "I can help you book a flight. Where would you like to travel from and to?"
    
    elif intent == IntentType.SET_DEPARTURE_TIME:
        return f"Got it! I'll look for flights departing {slots.get('departure_time', 'at your preferred time')}. How many passengers will be traveling?"
    
    elif intent == IntentType.GET_FLIGHT_INFO:
        if "from" in slots and "to" in slots:
            return f"I'll search for flights from {slots['from']} to {slots['to']}. Let me find the best options for you."
        else:
            return "I can help you find flights. What's your travel route?"
    
    elif intent == IntentType.CHANGE_BOOKING:
        return "I can help you modify your booking. What would you like to change?"
    
    elif intent == IntentType.GOODBYE:
        return "Thank you for using our flight booking service! Have a great trip!"
    
    else:
        return "I understand. How else can I help you with your travel plans?"

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
