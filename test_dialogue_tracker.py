"""
Comprehensive Test Suite for Advanced Dialogue State Tracking
Tests all components including dialogue state tracker, mock database, and API endpoints.
"""

import pytest
import asyncio
import json
from datetime import datetime
from typing import Dict, Any

# Import our modules
from mock_database import MockDatabase, FlightOption, Airport
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from dialogue_tracker import (
    AdvancedDialogueStateTracker, 
    IntentType, 
    SlotType, 
    SlotValue, 
    DialogueTurn, 
    DialogueState,
    SlotValidator
)


class TestSlotValidator:
    """Test cases for SlotValidator class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.validator = SlotValidator()
    
    def test_validate_location_slot(self):
        """Test location slot validation."""
        # Valid location
        slot_value = self.validator.validate_slot(SlotType.FROM_LOCATION, "New York")
        assert slot_value.validated is True
        assert slot_value.confidence > 0.8
        
        # Invalid location
        slot_value = self.validator.validate_slot(SlotType.FROM_LOCATION, "UnknownCity")
        assert slot_value.confidence < 0.8
    
    def test_validate_time_slot(self):
        """Test time slot validation."""
        # Valid time expression
        slot_value = self.validator.validate_slot(SlotType.DEPARTURE_TIME, "evening")
        assert slot_value.validated is True
        assert slot_value.confidence > 0.8
        
        # Invalid time expression
        slot_value = self.validator.validate_slot(SlotType.DEPARTURE_TIME, "randomtime")
        assert slot_value.confidence < 0.8
    
    def test_validate_class_type_slot(self):
        """Test class type slot validation."""
        # Valid class type
        slot_value = self.validator.validate_slot(SlotType.CLASS_TYPE, "business")
        assert slot_value.validated is True
        assert slot_value.confidence > 0.8
        
        # Invalid class type
        slot_value = self.validator.validate_slot(SlotType.CLASS_TYPE, "luxury")
        assert slot_value.confidence < 0.5
    
    def test_validate_passenger_count_slot(self):
        """Test passenger count slot validation."""
        # Valid passenger count
        slot_value = self.validator.validate_slot(SlotType.PASSENGER_COUNT, "2")
        assert slot_value.validated is True
        assert slot_value.confidence > 0.8
        
        # Invalid passenger count
        slot_value = self.validator.validate_slot(SlotType.PASSENGER_COUNT, "15")
        assert slot_value.confidence < 0.8


class TestAdvancedDialogueStateTracker:
    """Test cases for AdvancedDialogueStateTracker class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = AdvancedDialogueStateTracker()
    
    def test_initial_state(self):
        """Test initial dialogue state."""
        state = self.tracker.get_state()
        assert state.current_intent is None
        assert len(state.slots) == 0
        assert len(state.conversation_history) == 0
        assert state.confidence_score == 0.0
    
    def test_update_state_single_turn(self):
        """Test updating state with a single turn."""
        user_input = "Book a flight from New York to Paris"
        intent = IntentType.BOOK_FLIGHT
        slots = {"from": "New York", "to": "Paris"}
        
        state = self.tracker.update_state(user_input, intent, slots)
        
        assert state.current_intent == intent
        assert SlotType.FROM_LOCATION in state.slots
        assert SlotType.TO_LOCATION in state.slots
        assert len(state.conversation_history) == 1
        assert state.confidence_score > 0
    
    def test_update_state_multiple_turns(self):
        """Test updating state with multiple turns."""
        # First turn
        self.tracker.update_state(
            "Book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        # Second turn
        state = self.tracker.update_state(
            "I want to depart tomorrow evening",
            IntentType.SET_DEPARTURE_TIME,
            {"departure_date": "tomorrow", "departure_time": "evening"}
        )
        
        assert len(state.conversation_history) == 2
        assert SlotType.FROM_LOCATION in state.slots
        assert SlotType.TO_LOCATION in state.slots
        assert SlotType.DEPARTURE_TIME in state.slots
        assert state.current_intent == IntentType.SET_DEPARTURE_TIME
    
    def test_slot_merging(self):
        """Test that new slots override old ones."""
        # First turn
        self.tracker.update_state(
            "Book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        # Second turn - change destination
        state = self.tracker.update_state(
            "Actually, change the destination to London",
            IntentType.CHANGE_BOOKING,
            {"to": "London"}
        )
        
        assert state.slots[SlotType.TO_LOCATION].value == "London"
        assert SlotType.FROM_LOCATION in state.slots  # Should still be there
    
    def test_confidence_calculation(self):
        """Test confidence score calculation."""
        # High confidence slots
        state = self.tracker.update_state(
            "Book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        assert state.confidence_score > 0.8
        
        # Reset and test with lower confidence slots
        self.tracker.reset_state()
        state = self.tracker.update_state(
            "Book a flight from UnknownCity to AnotherCity",
            IntentType.BOOK_FLIGHT,
            {"from": "UnknownCity", "to": "AnotherCity"}
        )
        
        assert state.confidence_score < 0.8
    
    def test_context_extraction(self):
        """Test context information extraction."""
        state = self.tracker.update_state(
            "Book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        context = state.context
        assert "turn_count" in context
        assert "has_location_info" in context
        assert context["has_location_info"] is True
        assert context["turn_count"] == 1
    
    def test_reset_state(self):
        """Test state reset functionality."""
        # Add some state
        self.tracker.update_state(
            "Book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        # Reset state
        self.tracker.reset_state()
        state = self.tracker.get_state()
        
        assert state.current_intent is None
        assert len(state.slots) == 0
        assert len(state.conversation_history) == 0
    
    def test_get_slot_value(self):
        """Test getting specific slot values."""
        self.tracker.update_state(
            "Book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        from_slot = self.tracker.get_slot_value(SlotType.FROM_LOCATION)
        assert from_slot is not None
        assert from_slot.value == "New York"
        
        # Non-existent slot
        non_existent = self.tracker.get_slot_value(SlotType.DEPARTURE_TIME)
        assert non_existent is None
    
    def test_has_slot(self):
        """Test checking if slot exists."""
        self.tracker.update_state(
            "Book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        assert self.tracker.has_slot(SlotType.FROM_LOCATION) is True
        assert self.tracker.has_slot(SlotType.TO_LOCATION) is True
        assert self.tracker.has_slot(SlotType.DEPARTURE_TIME) is False
    
    def test_conversation_summary(self):
        """Test conversation summary generation."""
        # Empty conversation
        summary = self.tracker.get_conversation_summary()
        assert "message" in summary
        
        # Add some turns
        self.tracker.update_state(
            "Book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        summary = self.tracker.get_conversation_summary()
        assert summary["total_turns"] == 1
        assert summary["current_intent"] == "book_flight"
        assert summary["slots_filled"] == 2


class TestMockDatabase:
    """Test cases for MockDatabase class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.db = MockDatabase()
    
    def test_airport_lookup_by_code(self):
        """Test airport lookup by code."""
        airport = self.db.get_airport_by_code("JFK")
        assert airport is not None
        assert airport.code == "JFK"
        assert airport.city == "New York"
        
        # Non-existent airport
        airport = self.db.get_airport_by_code("XXX")
        assert airport is None
    
    def test_airport_lookup_by_city(self):
        """Test airport lookup by city."""
        airport = self.db.get_airport_by_city("New York")
        assert airport is not None
        assert "New York" in airport.city
        
        # Non-existent city
        airport = self.db.get_airport_by_city("UnknownCity")
        assert airport is None
    
    def test_flight_search(self):
        """Test flight search functionality."""
        flights = self.db.search_flights("New York", "Paris")
        assert len(flights) > 0
        
        # Test with class filter
        business_flights = self.db.search_flights("New York", "Paris", class_type="business")
        assert len(business_flights) > 0
        assert all(flight.class_type == "business" for flight in business_flights)
    
    def test_slot_validation(self):
        """Test slot value validation."""
        # Valid location
        validation = self.db.validate_slot_value("from", "New York")
        assert validation["valid"] is True
        assert validation["confidence"] > 0.8
        
        # Invalid location
        validation = self.db.validate_slot_value("from", "UnknownCity")
        assert validation["valid"] is False
        
        # Valid class type
        validation = self.db.validate_slot_value("class_type", "business")
        assert validation["valid"] is True
        
        # Invalid class type with suggestions
        validation = self.db.validate_slot_value("class_type", "luxury")
        assert validation["valid"] is False
        assert len(validation["suggestions"]) > 0
    
    def test_conversation_templates(self):
        """Test conversation template retrieval."""
        template = self.db.get_conversation_template("greeting")
        assert isinstance(template, str)
        assert len(template) > 0
        
        # Non-existent intent
        template = self.db.get_conversation_template("nonexistent")
        assert template == "I understand."
    
    def test_sample_dialogues(self):
        """Test sample dialogue retrieval."""
        # Random dialogue
        dialogue = self.db.get_sample_dialogue()
        assert dialogue is not None
        assert "dialogue_id" in dialogue
        assert "turns" in dialogue
        
        # Specific dialogue
        dialogue = self.db.get_sample_dialogue("sample_001")
        assert dialogue is not None
        assert dialogue["dialogue_id"] == "sample_001"
        
        # Non-existent dialogue
        dialogue = self.db.get_sample_dialogue("nonexistent")
        assert dialogue is None
    
    def test_export_to_json(self):
        """Test JSON export functionality."""
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            self.db.export_to_json(temp_path)
            assert os.path.exists(temp_path)
            
            # Verify JSON content
            with open(temp_path, 'r') as f:
                data = json.load(f)
            
            assert "airports" in data
            assert "flights" in data
            assert "conversation_templates" in data
            assert "slot_ontologies" in data
            assert "sample_dialogues" in data
            
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)


class TestDataClasses:
    """Test cases for data classes."""
    
    def test_slot_value(self):
        """Test SlotValue dataclass."""
        slot_value = SlotValue("New York", 0.9, True, "user_input")
        
        assert slot_value.value == "New York"
        assert slot_value.confidence == 0.9
        assert slot_value.validated is True
        assert slot_value.source == "user_input"
        
        # Test to_dict method
        slot_dict = slot_value.to_dict()
        assert slot_dict["value"] == "New York"
        assert slot_dict["confidence"] == 0.9
    
    def test_dialogue_turn(self):
        """Test DialogueTurn dataclass."""
        slots = {SlotType.FROM_LOCATION: SlotValue("New York")}
        turn = DialogueTurn("Book a flight", IntentType.BOOK_FLIGHT, slots, turn_id=1)
        
        assert turn.user_input == "Book a flight"
        assert turn.intent == IntentType.BOOK_FLIGHT
        assert SlotType.FROM_LOCATION in turn.slots
        assert turn.turn_id == 1
        
        # Test to_dict method
        turn_dict = turn.to_dict()
        assert turn_dict["user_input"] == "Book a flight"
        assert turn_dict["intent"] == "book_flight"
    
    def test_dialogue_state(self):
        """Test DialogueState dataclass."""
        state = DialogueState()
        
        assert state.current_intent is None
        assert len(state.slots) == 0
        assert len(state.conversation_history) == 0
        assert state.confidence_score == 0.0
        
        # Test to_dict method
        state_dict = state.to_dict()
        assert state_dict["current_intent"] is None
        assert len(state_dict["slots"]) == 0


class TestIntegration:
    """Integration tests for the complete system."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = AdvancedDialogueStateTracker()
        self.db = MockDatabase()
    
    def test_complete_booking_flow(self):
        """Test a complete flight booking conversation flow."""
        # Turn 1: Initial booking request
        state = self.tracker.update_state(
            "Hi, I'd like to book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        assert state.current_intent == IntentType.BOOK_FLIGHT
        assert SlotType.FROM_LOCATION in state.slots
        assert SlotType.TO_LOCATION in state.slots
        
        # Turn 2: Set departure time
        state = self.tracker.update_state(
            "I want to depart tomorrow evening",
            IntentType.SET_DEPARTURE_TIME,
            {"departure_date": "tomorrow", "departure_time": "evening"}
        )
        
        assert SlotType.DEPARTURE_TIME in state.slots
        assert len(state.conversation_history) == 2
        
        # Turn 3: Set passenger count and class
        state = self.tracker.update_state(
            "Make it business class for 2 passengers",
            IntentType.BOOK_FLIGHT,
            {"class_type": "business", "passenger_count": "2"}
        )
        
        assert SlotType.CLASS_TYPE in state.slots
        assert SlotType.PASSENGER_COUNT in state.slots
        assert state.slots[SlotType.CLASS_TYPE].value == "business"
        
        # Turn 4: Change destination
        state = self.tracker.update_state(
            "Actually, change the destination to London",
            IntentType.CHANGE_BOOKING,
            {"to": "London"}
        )
        
        assert state.slots[SlotType.TO_LOCATION].value == "London"
        assert state.current_intent == IntentType.CHANGE_BOOKING
        
        # Verify final state
        assert len(state.slots) >= 4  # from, to, departure_time, class_type, passenger_count
        assert state.confidence_score > 0.5
    
    def test_flight_search_integration(self):
        """Test integration between dialogue state and flight search."""
        # Set up dialogue state
        self.tracker.update_state(
            "Book a flight from New York to Paris",
            IntentType.BOOK_FLIGHT,
            {"from": "New York", "to": "Paris"}
        )
        
        # Search for flights
        flights = self.db.search_flights("New York", "Paris")
        assert len(flights) > 0
        
        # Verify flight data structure
        flight = flights[0]
        assert hasattr(flight, 'flight_id')
        assert hasattr(flight, 'airline')
        assert hasattr(flight, 'price')
    
    def test_error_handling(self):
        """Test error handling in various scenarios."""
        # Test with invalid slot type
        state = self.tracker.update_state(
            "Book a flight",
            IntentType.BOOK_FLIGHT,
            {"invalid_slot": "value"}
        )
        
        # Should not crash, just ignore invalid slots
        assert state is not None
        
        # Test with empty slots
        state = self.tracker.update_state(
            "Hello",
            IntentType.GREETING,
            {}
        )
        
        assert state.current_intent == IntentType.GREETING
        assert len(state.slots) == 0


# Pytest configuration
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
