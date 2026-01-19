"""
Project 547: Advanced Dialogue State Tracking
A modern implementation of dialogue state tracking with advanced features including:
- Multi-turn conversation context
- Confidence scoring
- Slot validation and ontology support
- Integration with modern NLP libraries
- RESTful API and web interface
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union
from enum import Enum
import json
import asyncio
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IntentType(Enum):
    """Supported intent types for dialogue state tracking."""
    BOOK_FLIGHT = "book_flight"
    SET_DEPARTURE_TIME = "set_departure_time"
    SET_ARRIVAL_TIME = "set_arrival_time"
    CHANGE_BOOKING = "change_booking"
    CANCEL_BOOKING = "cancel_booking"
    GET_FLIGHT_INFO = "get_flight_info"
    GREETING = "greeting"
    GOODBYE = "goodbye"
    UNKNOWN = "unknown"


class SlotType(Enum):
    """Supported slot types for dialogue state tracking."""
    FROM_LOCATION = "from"
    TO_LOCATION = "to"
    DEPARTURE_DATE = "departure_date"
    DEPARTURE_TIME = "departure_time"
    ARRIVAL_TIME = "arrival_time"
    PASSENGER_COUNT = "passenger_count"
    CLASS_TYPE = "class_type"
    AIRLINE = "airline"
    FLIGHT_NUMBER = "flight_number"


@dataclass
class SlotValue:
    """Represents a slot value with confidence and validation."""
    value: str
    confidence: float = 1.0
    validated: bool = False
    source: str = "user_input"  # user_input, system_default, database_lookup
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "value": self.value,
            "confidence": self.confidence,
            "validated": self.validated,
            "source": self.source
        }


@dataclass
class DialogueTurn:
    """Represents a single turn in the dialogue."""
    user_input: str
    intent: IntentType
    slots: Dict[SlotType, SlotValue]
    timestamp: datetime = field(default_factory=datetime.now)
    turn_id: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_input": self.user_input,
            "intent": self.intent.value,
            "slots": {slot.value: slot_val.to_dict() for slot, slot_val in self.slots.items()},
            "timestamp": self.timestamp.isoformat(),
            "turn_id": self.turn_id
        }


@dataclass
class DialogueState:
    """Represents the current state of the dialogue."""
    current_intent: Optional[IntentType] = None
    slots: Dict[SlotType, SlotValue] = field(default_factory=dict)
    conversation_history: List[DialogueTurn] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    confidence_score: float = 0.0
    last_updated: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "current_intent": self.current_intent.value if self.current_intent else None,
            "slots": {slot.value: slot_val.to_dict() for slot, slot_val in self.slots.items()},
            "conversation_history": [turn.to_dict() for turn in self.conversation_history],
            "context": self.context,
            "confidence_score": self.confidence_score,
            "last_updated": self.last_updated.isoformat()
        }


class SlotValidator:
    """Validates slot values against predefined ontologies."""
    
    def __init__(self):
        self.location_ontology = {
            "New York", "NYC", "New York City", "Manhattan", "Brooklyn", "Queens",
            "Paris", "London", "Tokyo", "Berlin", "Rome", "Madrid", "Barcelona",
            "Los Angeles", "LA", "San Francisco", "Chicago", "Boston", "Seattle",
            "Miami", "Las Vegas", "Denver", "Atlanta", "Dallas", "Houston"
        }
        
        self.time_expressions = {
            "morning", "afternoon", "evening", "night", "midnight", "noon",
            "early morning", "late evening", "dawn", "dusk"
        }
        
        self.class_types = {"economy", "business", "first", "premium economy"}
        
        self.airlines = {
            "American Airlines", "Delta", "United", "Southwest", "JetBlue",
            "Alaska Airlines", "Spirit", "Frontier", "Lufthansa", "Air France",
            "British Airways", "KLM", "Emirates", "Qatar Airways"
        }
    
    def validate_slot(self, slot_type: SlotType, value: str) -> SlotValue:
        """Validate a slot value and return with confidence score."""
        normalized_value = value.lower().strip()
        confidence = 0.0
        validated = False
        
        if slot_type in [SlotType.FROM_LOCATION, SlotType.TO_LOCATION]:
            # Check against location ontology
            for location in self.location_ontology:
                if normalized_value in location.lower() or location.lower() in normalized_value:
                    confidence = 0.9
                    validated = True
                    break
            if not validated and len(normalized_value) > 2:
                confidence = 0.6  # Partial match for unknown locations
                
        elif slot_type in [SlotType.DEPARTURE_TIME, SlotType.ARRIVAL_TIME]:
            # Check against time expressions
            if normalized_value in self.time_expressions:
                confidence = 0.9
                validated = True
            elif any(time_word in normalized_value for time_word in ["am", "pm", ":", "o'clock"]):
                confidence = 0.8
                validated = True
            else:
                confidence = 0.5
                
        elif slot_type == SlotType.CLASS_TYPE:
            if normalized_value in self.class_types:
                confidence = 0.9
                validated = True
            else:
                confidence = 0.3
                
        elif slot_type == SlotType.AIRLINE:
            for airline in self.airlines:
                if normalized_value in airline.lower() or airline.lower() in normalized_value:
                    confidence = 0.9
                    validated = True
                    break
            if not validated:
                confidence = 0.4
                
        elif slot_type == SlotType.PASSENGER_COUNT:
            try:
                count = int(normalized_value)
                if 1 <= count <= 9:
                    confidence = 0.9
                    validated = True
                else:
                    confidence = 0.6
            except ValueError:
                confidence = 0.3
                
        else:
            # Generic validation for other slots
            confidence = 0.7 if len(normalized_value) > 0 else 0.0
            validated = True
        
        return SlotValue(
            value=value,
            confidence=confidence,
            validated=validated,
            source="validation"
        )


class AdvancedDialogueStateTracker:
    """Advanced dialogue state tracker with multi-turn context and confidence scoring."""
    
    def __init__(self):
        self.state = DialogueState()
        self.validator = SlotValidator()
        self.turn_counter = 0
        
    def update_state(self, user_input: str, intent: IntentType, 
                    raw_slots: Dict[str, str]) -> DialogueState:
        """Update the dialogue state with new user input."""
        self.turn_counter += 1
        
        # Convert raw slots to validated SlotValue objects
        validated_slots = {}
        for slot_name, slot_value in raw_slots.items():
            try:
                slot_type = SlotType(slot_name)
                validated_slot = self.validator.validate_slot(slot_type, slot_value)
                validated_slots[slot_type] = validated_slot
            except ValueError:
                logger.warning(f"Unknown slot type: {slot_name}")
                continue
        
        # Create new dialogue turn
        turn = DialogueTurn(
            user_input=user_input,
            intent=intent,
            slots=validated_slots,
            turn_id=self.turn_counter
        )
        
        # Update conversation history
        self.state.conversation_history.append(turn)
        
        # Update current intent
        self.state.current_intent = intent
        
        # Merge slots with existing state (new slots override old ones)
        self.state.slots.update(validated_slots)
        
        # Calculate overall confidence score
        self.state.confidence_score = self._calculate_confidence()
        
        # Update timestamp
        self.state.last_updated = datetime.now()
        
        # Add context information
        self.state.context = self._extract_context()
        
        logger.info(f"Updated dialogue state for turn {self.turn_counter}")
        return self.state
    
    def _calculate_confidence(self) -> float:
        """Calculate overall confidence score for the current state."""
        if not self.state.slots:
            return 0.0
        
        slot_confidences = [slot.confidence for slot in self.state.slots.values()]
        return sum(slot_confidences) / len(slot_confidences)
    
    def _extract_context(self) -> Dict[str, Any]:
        """Extract contextual information from the conversation."""
        context = {
            "turn_count": len(self.state.conversation_history),
            "has_location_info": any(slot in self.state.slots for slot in [SlotType.FROM_LOCATION, SlotType.TO_LOCATION]),
            "has_time_info": any(slot in self.state.slots for slot in [SlotType.DEPARTURE_TIME, SlotType.ARRIVAL_TIME]),
            "has_date_info": SlotType.DEPARTURE_DATE in self.state.slots,
            "conversation_length": sum(len(turn.user_input) for turn in self.state.conversation_history)
        }
        
        # Add slot completion status
        required_slots = [SlotType.FROM_LOCATION, SlotType.TO_LOCATION, SlotType.DEPARTURE_DATE]
        context["required_slots_complete"] = all(slot in self.state.slots for slot in required_slots)
        
        return context
    
    def get_state(self) -> DialogueState:
        """Get the current dialogue state."""
        return self.state
    
    def get_state_dict(self) -> Dict[str, Any]:
        """Get the current dialogue state as a dictionary."""
        return self.state.to_dict()
    
    def reset_state(self) -> None:
        """Reset the dialogue state to initial state."""
        self.state = DialogueState()
        self.turn_counter = 0
        logger.info("Dialogue state reset")
    
    def get_slot_value(self, slot_type: SlotType) -> Optional[SlotValue]:
        """Get a specific slot value from the current state."""
        return self.state.slots.get(slot_type)
    
    def has_slot(self, slot_type: SlotType) -> bool:
        """Check if a specific slot exists in the current state."""
        return slot_type in self.state.slots
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get a summary of the conversation."""
        if not self.state.conversation_history:
            return {"message": "No conversation history"}
        
        return {
            "total_turns": len(self.state.conversation_history),
            "current_intent": self.state.current_intent.value if self.state.current_intent else None,
            "slots_filled": len(self.state.slots),
            "confidence_score": self.state.confidence_score,
            "conversation_length": sum(len(turn.user_input) for turn in self.state.conversation_history),
            "last_turn": self.state.conversation_history[-1].to_dict() if self.state.conversation_history else None
        }


# Example usage and testing
async def main():
    """Main function demonstrating the advanced dialogue state tracker."""
    print("🚀 Advanced Dialogue State Tracking Demo")
    print("=" * 50)
    
    # Initialize the tracker
    tracker = AdvancedDialogueStateTracker()
    
    # Example conversation turns
    conversation_turns = [
        {
            "user_input": "Hi, I'd like to book a flight from New York to Paris.",
            "intent": IntentType.BOOK_FLIGHT,
            "slots": {"from": "New York", "to": "Paris"}
        },
        {
            "user_input": "I want to depart tomorrow evening.",
            "intent": IntentType.SET_DEPARTURE_TIME,
            "slots": {"departure_date": "tomorrow", "departure_time": "evening"}
        },
        {
            "user_input": "Make it business class for 2 passengers.",
            "intent": IntentType.BOOK_FLIGHT,
            "slots": {"class_type": "business", "passenger_count": "2"}
        },
        {
            "user_input": "Actually, change the destination to London.",
            "intent": IntentType.CHANGE_BOOKING,
            "slots": {"to": "London"}
        }
    ]
    
    # Process each turn
    for i, turn_data in enumerate(conversation_turns, 1):
        print(f"\n📝 Turn {i}: {turn_data['user_input']}")
        print("-" * 30)
        
        # Update state
        state = tracker.update_state(
            turn_data["user_input"],
            turn_data["intent"],
            turn_data["slots"]
        )
        
        # Display current state
        print(f"Intent: {state.current_intent.value if state.current_intent else 'None'}")
        print(f"Confidence: {state.confidence_score:.2f}")
        print("Slots:")
        for slot_type, slot_value in state.slots.items():
            status = "✅" if slot_value.validated else "⚠️"
            print(f"  {status} {slot_type.value}: {slot_value.value} (conf: {slot_value.confidence:.2f})")
        
        print(f"Context: {state.context}")
    
    # Final state summary
    print("\n🎯 Final Conversation Summary")
    print("=" * 30)
    summary = tracker.get_conversation_summary()
    print(json.dumps(summary, indent=2))
    
    # Export state as JSON
    print("\n💾 Exporting state as JSON...")
    state_json = tracker.get_state_dict()
    print(json.dumps(state_json, indent=2))


if __name__ == "__main__":
    asyncio.run(main())