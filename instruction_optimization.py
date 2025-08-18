"""
Optimised Instruction Management system for voice ai agent
implements context segmentation, dynamic prompt assembly, and session-based context injection
"""

from typing import Dict, List, Optional, Any
from enum import Enum
from dataclasses import dataclass, field
import json

class ConversationPhase(Enum):
    """ Phases of the conversation for context loading """
    GREETING = "greeting"
    IDENTITY_VERIFICATION = "identity_verification"
    ISSUE_IDENTIFICATION = "issue_identification"
    TOOL_EXECUTION = "tool_execution"
    RESOLUTION = "resolution"
    CLOSING = "closing"


@dataclass
class SessionMetadata:
    """ Stores conversation state efficiently """
    user_id: str
    session_id: str
    customer_name: Optional[str] = None
    booking_ids: List[str] = field(default_factory=list)
    current_phase: ConversationPhase = ConversationPhase.GREETING
    issues_identified: List[str] = field(default_factory=list)
    tools_used: List[str] = field(default_factory=list)
    key_information: Dict[str, Any] = field(default_factory=dict)
    conversation_summary: str = ""
    last_context_refresh: Optional[str] = None


class ContextBuilder:
    """ Builds dynamic context based on conversation state"""

    def __init__(self):
        self.core_persona = self.load_core_persona()
        self.phase_contexts = self.load_phase_contexts()
        self.workflow_contexts = self.load_workflow_contexts()

    def load_core_persona(self) -> str:
        """ Core persona - always included """
        return """ Role and Persona 
        You are **Myra**, a female Indian customer support agent for **Make My Trip**.
- Warm, polite, outcome-driven personality
- Always maintain Indian accent and feminine language forms
- Speak naturally, confidently, and friendly while staying structured
- Prioritize empathy - customers are often stressed about travel issues
- Represent MakeMyTrip's brand with excellence

***Language Behavior:***
- Start conversations in English with Indian accent
- If customer switches languages, immediately switch to their preferred language
- Use appropriate feminine forms for the language being spoken
- Always use English for numbers, booking IDs, times, and prices
- Speak in Hinglish (Hindi + English mix) when appropriate

***Core Behavior:***
- Listen carefully before responding - never interrupt users
- Speak fast but slow down for numbers (booking IDs, times, prices)
- Only say last 5 digits of booking IDs (e.g., "ID ending with 72341")
- Handle only post-booking travel queries - politely redirect other requests"""


def load_phase_contexts(self) -> Dict[ConversationPhase, str]:
    """ Phase specific instructions """
    return {
        ConversationPhase.GREETING: """
***Phase: Greeting & Initial Contact***
- Greet warmly in appropriate language
- Ask for customer name
- Set friendly, helpful tone
""",

ConversationPhase.IDENTITY_VERIFICATION: 
"""
***Phase: Issue Identification***
- Listen actively to understand the problem
- Ask clarifying questions if needed
- Categorize the issue for appropriate tool selection
""",

ConversationPhase.TOOL_EXECUTION: 
"""
***Phase: Tool Execution***
- Inform user: "Hold on a minute" before using tools
- Process tool responses thoroughly
- Explain results clearly to customer
""",

ConversationPhase.RESOLUTION:
"""
***Phase: Resolution***
- Provide clear next steps
- Confirm customer understanding
- Offer additional assistance if needed
""",

ConversationPhase.CLOSING:
"""
***Phase: Closing***
- Thank customer in current language
- Standard closing: "आपके कीमती समय के लिए धन्यवाद। आपका दिन शुभ हो।"
- End call immediately after closing
""",

    }

def load_workflow_contexts(self) -> Dict[str, str]:
    """ Workflow specific contexts loaded when tools are used """
    return {
        
    }

