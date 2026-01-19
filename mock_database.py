"""
Mock Database for Dialogue State Tracking
Contains sample dialogue data, slot ontologies, and conversation templates.
"""

import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import random


@dataclass
class FlightOption:
    """Represents a flight option in the mock database."""
    flight_id: str
    airline: str
    departure_time: str
    arrival_time: str
    duration: str
    price: float
    class_type: str
    available_seats: int


@dataclass
class Airport:
    """Represents an airport in the mock database."""
    code: str
    name: str
    city: str
    country: str
    timezone: str


class MockDatabase:
    """Mock database containing sample data for dialogue state tracking."""
    
    def __init__(self):
        self.airports = self._initialize_airports()
        self.flights = self._initialize_flights()
        self.conversation_templates = self._initialize_conversation_templates()
        self.slot_ontologies = self._initialize_slot_ontologies()
        self.sample_dialogues = self._initialize_sample_dialogues()
    
    def _initialize_airports(self) -> Dict[str, Airport]:
        """Initialize airport data."""
        airports_data = {
            "JFK": Airport("JFK", "John F. Kennedy International Airport", "New York", "USA", "EST"),
            "LGA": Airport("LGA", "LaGuardia Airport", "New York", "USA", "EST"),
            "EWR": Airport("EWR", "Newark Liberty International Airport", "Newark", "USA", "EST"),
            "CDG": Airport("CDG", "Charles de Gaulle Airport", "Paris", "France", "CET"),
            "LHR": Airport("LHR", "Heathrow Airport", "London", "UK", "GMT"),
            "NRT": Airport("NRT", "Narita International Airport", "Tokyo", "Japan", "JST"),
            "LAX": Airport("LAX", "Los Angeles International Airport", "Los Angeles", "USA", "PST"),
            "SFO": Airport("SFO", "San Francisco International Airport", "San Francisco", "USA", "PST"),
            "ORD": Airport("ORD", "O'Hare International Airport", "Chicago", "USA", "CST"),
            "BOS": Airport("BOS", "Logan International Airport", "Boston", "USA", "EST"),
            "SEA": Airport("SEA", "Seattle-Tacoma International Airport", "Seattle", "USA", "PST"),
            "MIA": Airport("MIA", "Miami International Airport", "Miami", "USA", "EST"),
            "LAS": Airport("LAS", "McCarran International Airport", "Las Vegas", "USA", "PST"),
            "DEN": Airport("DEN", "Denver International Airport", "Denver", "USA", "MST"),
            "ATL": Airport("ATL", "Hartsfield-Jackson Atlanta International Airport", "Atlanta", "USA", "EST"),
            "DFW": Airport("DFW", "Dallas/Fort Worth International Airport", "Dallas", "USA", "CST"),
            "IAH": Airport("IAH", "George Bush Intercontinental Airport", "Houston", "USA", "CST"),
            "FRA": Airport("FRA", "Frankfurt Airport", "Frankfurt", "Germany", "CET"),
            "FCO": Airport("FCO", "Leonardo da Vinci International Airport", "Rome", "Italy", "CET"),
            "MAD": Airport("MAD", "Adolfo Suárez Madrid-Barajas Airport", "Madrid", "Spain", "CET"),
            "BCN": Airport("BCN", "Barcelona-El Prat Airport", "Barcelona", "Spain", "CET")
        }
        return airports_data
    
    def _initialize_flights(self) -> List[FlightOption]:
        """Initialize sample flight data."""
        flights = []
        
        # New York to Paris flights
        flights.extend([
            FlightOption("AA100", "American Airlines", "08:00", "20:30", "7h 30m", 850.00, "economy", 45),
            FlightOption("AF200", "Air France", "14:30", "05:00+1", "7h 30m", 920.00, "economy", 32),
            FlightOption("DL300", "Delta", "19:45", "10:15+1", "7h 30m", 780.00, "economy", 28),
            FlightOption("AA101", "American Airlines", "10:15", "22:45", "7h 30m", 1200.00, "business", 12),
            FlightOption("AF201", "Air France", "16:00", "06:30+1", "7h 30m", 1350.00, "business", 8),
        ])
        
        # New York to London flights
        flights.extend([
            FlightOption("BA400", "British Airways", "09:30", "21:45", "6h 15m", 750.00, "economy", 38),
            FlightOption("VS500", "Virgin Atlantic", "15:20", "03:35+1", "6h 15m", 820.00, "economy", 25),
            FlightOption("BA401", "British Airways", "11:45", "00:00+1", "6h 15m", 1100.00, "business", 15),
            FlightOption("VS501", "Virgin Atlantic", "18:30", "06:45+1", "6h 15m", 1250.00, "business", 10),
        ])
        
        # Los Angeles to Tokyo flights
        flights.extend([
            FlightOption("JL600", "Japan Airlines", "12:00", "16:30+1", "11h 30m", 1200.00, "economy", 42),
            FlightOption("NH700", "ANA", "14:30", "19:00+1", "11h 30m", 1150.00, "economy", 35),
            FlightOption("JL601", "Japan Airlines", "16:45", "21:15+1", "11h 30m", 1800.00, "business", 18),
            FlightOption("NH701", "ANA", "19:15", "23:45+1", "11h 30m", 1750.00, "business", 12),
        ])
        
        return flights
    
    def _initialize_conversation_templates(self) -> Dict[str, List[str]]:
        """Initialize conversation templates for different intents."""
        return {
            "greeting": [
                "Hello! How can I help you today?",
                "Hi there! What can I do for you?",
                "Good morning! How may I assist you?",
                "Welcome! How can I help you with your travel needs?"
            ],
            "book_flight": [
                "I'd like to book a flight from {from} to {to}.",
                "Can you help me find a flight from {from} to {to}?",
                "I need to book a flight from {from} to {to}.",
                "Looking for flights from {from} to {to}."
            ],
            "set_departure_time": [
                "I want to depart {departure_time}.",
                "Can I leave {departure_time}?",
                "I prefer {departure_time} departure.",
                "Make it {departure_time} please."
            ],
            "change_booking": [
                "Actually, change the {slot} to {value}.",
                "I want to modify the {slot} to {value}.",
                "Can you update the {slot} to {value}?",
                "Please change {slot} to {value}."
            ],
            "get_flight_info": [
                "What flights are available?",
                "Show me the flight options.",
                "What are my flight choices?",
                "Can you tell me about available flights?"
            ],
            "goodbye": [
                "Thank you! Goodbye.",
                "That's all I need. Thanks!",
                "Perfect! Have a great day.",
                "Thanks for your help!"
            ]
        }
    
    def _initialize_slot_ontologies(self) -> Dict[str, Dict[str, Any]]:
        """Initialize slot ontologies with validation rules."""
        return {
            "locations": {
                "cities": [
                    "New York", "NYC", "New York City", "Manhattan", "Brooklyn", "Queens",
                    "Paris", "London", "Tokyo", "Berlin", "Rome", "Madrid", "Barcelona",
                    "Los Angeles", "LA", "San Francisco", "Chicago", "Boston", "Seattle",
                    "Miami", "Las Vegas", "Denver", "Atlanta", "Dallas", "Houston",
                    "Frankfurt", "Amsterdam", "Zurich", "Vienna", "Prague", "Warsaw"
                ],
                "airports": list(self.airports.keys()),
                "countries": ["USA", "France", "UK", "Japan", "Germany", "Italy", "Spain", "Netherlands", "Switzerland", "Austria", "Czech Republic", "Poland"]
            },
            "time_expressions": {
                "times_of_day": ["morning", "afternoon", "evening", "night", "midnight", "noon", "dawn", "dusk"],
                "relative_times": ["now", "today", "tomorrow", "yesterday", "next week", "this weekend"],
                "time_formats": ["am", "pm", ":", "o'clock", "hour", "minute"]
            },
            "class_types": ["economy", "business", "first", "premium economy"],
            "airlines": [
                "American Airlines", "Delta", "United", "Southwest", "JetBlue",
                "Alaska Airlines", "Spirit", "Frontier", "Lufthansa", "Air France",
                "British Airways", "KLM", "Emirates", "Qatar Airways", "Japan Airlines", "ANA"
            ],
            "passenger_counts": list(range(1, 10)),
            "date_formats": ["YYYY-MM-DD", "MM/DD/YYYY", "DD/MM/YYYY", "Month DD, YYYY"]
        }
    
    def _initialize_sample_dialogues(self) -> List[Dict[str, Any]]:
        """Initialize sample dialogue conversations."""
        return [
            {
                "dialogue_id": "sample_001",
                "domain": "flight_booking",
                "turns": [
                    {
                        "turn_id": 1,
                        "user_input": "Hi, I'd like to book a flight from New York to Paris.",
                        "intent": "book_flight",
                        "slots": {"from": "New York", "to": "Paris"},
                        "system_response": "I'd be happy to help you book a flight from New York to Paris. When would you like to travel?"
                    },
                    {
                        "turn_id": 2,
                        "user_input": "I want to depart tomorrow evening.",
                        "intent": "set_departure_time",
                        "slots": {"departure_date": "tomorrow", "departure_time": "evening"},
                        "system_response": "I'll look for evening flights tomorrow. How many passengers will be traveling?"
                    },
                    {
                        "turn_id": 3,
                        "user_input": "Just me, and I prefer business class.",
                        "intent": "book_flight",
                        "slots": {"passenger_count": "1", "class_type": "business"},
                        "system_response": "Perfect! I found several business class options for tomorrow evening. Here are the best options..."
                    }
                ]
            },
            {
                "dialogue_id": "sample_002",
                "domain": "flight_booking",
                "turns": [
                    {
                        "turn_id": 1,
                        "user_input": "I need to change my flight booking.",
                        "intent": "change_booking",
                        "slots": {},
                        "system_response": "I can help you modify your booking. What would you like to change?"
                    },
                    {
                        "turn_id": 2,
                        "user_input": "Change the destination from Paris to London.",
                        "intent": "change_booking",
                        "slots": {"to": "London"},
                        "system_response": "I'll update your destination to London. Let me check the available flights..."
                    },
                    {
                        "turn_id": 3,
                        "user_input": "Actually, make it Tokyo instead.",
                        "intent": "change_booking",
                        "slots": {"to": "Tokyo"},
                        "system_response": "Changing destination to Tokyo. I'll find the best flight options for you."
                    }
                ]
            },
            {
                "dialogue_id": "sample_003",
                "domain": "flight_booking",
                "turns": [
                    {
                        "turn_id": 1,
                        "user_input": "What flights are available from LA to Tokyo?",
                        "intent": "get_flight_info",
                        "slots": {"from": "Los Angeles", "to": "Tokyo"},
                        "system_response": "I'll search for flights from Los Angeles to Tokyo. When would you like to travel?"
                    },
                    {
                        "turn_id": 2,
                        "user_input": "Next week, and I want to arrive in the morning.",
                        "intent": "set_arrival_time",
                        "slots": {"departure_date": "next week", "arrival_time": "morning"},
                        "system_response": "I'll look for flights arriving in the morning next week. Here are the available options..."
                    }
                ]
            }
        ]
    
    def get_airport_by_code(self, code: str) -> Optional[Airport]:
        """Get airport information by airport code."""
        return self.airports.get(code.upper())
    
    def get_airport_by_city(self, city: str) -> Optional[Airport]:
        """Get airport information by city name."""
        city_lower = city.lower()
        for airport in self.airports.values():
            if city_lower in airport.city.lower() or airport.city.lower() in city_lower:
                return airport
        return None
    
    def search_flights(self, from_location: str, to_location: str, 
                      departure_date: Optional[str] = None,
                      class_type: Optional[str] = None) -> List[FlightOption]:
        """Search for flights based on criteria."""
        # This is a simplified search - in a real system, you'd have more sophisticated matching
        matching_flights = []
        
        for flight in self.flights:
            # Simple matching logic - in reality, you'd match against actual routes
            if (from_location.lower() in ["new york", "nyc"] and 
                to_location.lower() in ["paris"] and 
                flight.airline in ["American Airlines", "Air France", "Delta"]):
                matching_flights.append(flight)
            elif (from_location.lower() in ["new york", "nyc"] and 
                  to_location.lower() in ["london"] and 
                  flight.airline in ["British Airways", "Virgin Atlantic"]):
                matching_flights.append(flight)
            elif (from_location.lower() in ["los angeles", "la"] and 
                  to_location.lower() in ["tokyo"] and 
                  flight.airline in ["Japan Airlines", "ANA"]):
                matching_flights.append(flight)
        
        # Filter by class type if specified
        if class_type:
            matching_flights = [f for f in matching_flights if f.class_type == class_type.lower()]
        
        return matching_flights
    
    def get_conversation_template(self, intent: str) -> str:
        """Get a random conversation template for an intent."""
        templates = self.conversation_templates.get(intent, ["I understand."])
        return random.choice(templates)
    
    def get_sample_dialogue(self, dialogue_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Get a sample dialogue by ID or return a random one."""
        if dialogue_id:
            for dialogue in self.sample_dialogues:
                if dialogue["dialogue_id"] == dialogue_id:
                    return dialogue
            return None
        
        return random.choice(self.sample_dialogues)
    
    def validate_slot_value(self, slot_type: str, value: str) -> Dict[str, Any]:
        """Validate a slot value against the ontology."""
        validation_result = {
            "valid": False,
            "confidence": 0.0,
            "suggestions": [],
            "normalized_value": value
        }
        
        if slot_type in ["from", "to"]:
            # Check against cities and airports
            value_lower = value.lower()
            for city in self.slot_ontologies["locations"]["cities"]:
                if value_lower in city.lower() or city.lower() in value_lower:
                    validation_result["valid"] = True
                    validation_result["confidence"] = 0.9
                    validation_result["normalized_value"] = city
                    break
            
            # Check against airport codes
            if not validation_result["valid"]:
                airport = self.get_airport_by_code(value)
                if airport:
                    validation_result["valid"] = True
                    validation_result["confidence"] = 0.8
                    validation_result["normalized_value"] = airport.city
        
        elif slot_type == "class_type":
            if value.lower() in self.slot_ontologies["class_types"]:
                validation_result["valid"] = True
                validation_result["confidence"] = 0.9
                validation_result["normalized_value"] = value.lower()
            else:
                validation_result["suggestions"] = self.slot_ontologies["class_types"]
        
        elif slot_type == "airline":
            value_lower = value.lower()
            for airline in self.slot_ontologies["airlines"]:
                if value_lower in airline.lower() or airline.lower() in value_lower:
                    validation_result["valid"] = True
                    validation_result["confidence"] = 0.9
                    validation_result["normalized_value"] = airline
                    break
        
        elif slot_type == "passenger_count":
            try:
                count = int(value)
                if 1 <= count <= 9:
                    validation_result["valid"] = True
                    validation_result["confidence"] = 0.9
                    validation_result["normalized_value"] = str(count)
                else:
                    validation_result["suggestions"] = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
            except ValueError:
                validation_result["suggestions"] = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
        
        return validation_result
    
    def export_to_json(self, filepath: str) -> None:
        """Export the mock database to a JSON file."""
        export_data = {
            "airports": {code: {
                "code": airport.code,
                "name": airport.name,
                "city": airport.city,
                "country": airport.country,
                "timezone": airport.timezone
            } for code, airport in self.airports.items()},
            "flights": [{
                "flight_id": flight.flight_id,
                "airline": flight.airline,
                "departure_time": flight.departure_time,
                "arrival_time": flight.arrival_time,
                "duration": flight.duration,
                "price": flight.price,
                "class_type": flight.class_type,
                "available_seats": flight.available_seats
            } for flight in self.flights],
            "conversation_templates": self.conversation_templates,
            "slot_ontologies": self.slot_ontologies,
            "sample_dialogues": self.sample_dialogues
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)


# Example usage
if __name__ == "__main__":
    db = MockDatabase()
    
    print("🗄️ Mock Database Demo")
    print("=" * 30)
    
    # Test airport lookup
    print("\n📍 Airport Lookup:")
    jfk = db.get_airport_by_code("JFK")
    print(f"JFK: {jfk.name} in {jfk.city}, {jfk.country}")
    
    nyc_airport = db.get_airport_by_city("New York")
    print(f"New York Airport: {nyc_airport.name}")
    
    # Test flight search
    print("\n✈️ Flight Search:")
    flights = db.search_flights("New York", "Paris", class_type="business")
    print(f"Found {len(flights)} business class flights from NYC to Paris:")
    for flight in flights[:3]:  # Show first 3
        print(f"  {flight.flight_id}: {flight.airline} - {flight.departure_time} - ${flight.price}")
    
    # Test slot validation
    print("\n✅ Slot Validation:")
    validation = db.validate_slot_value("from", "NYC")
    print(f"NYC validation: {validation}")
    
    validation = db.validate_slot_value("class_type", "business")
    print(f"Business class validation: {validation}")
    
    # Test sample dialogue
    print("\n💬 Sample Dialogue:")
    sample = db.get_sample_dialogue()
    print(f"Sample dialogue ID: {sample['dialogue_id']}")
    print(f"First turn: {sample['turns'][0]['user_input']}")
    
    # Export to JSON
    print("\n💾 Exporting database to JSON...")
    db.export_to_json("mock_database.json")
    print("Database exported to mock_database.json")
