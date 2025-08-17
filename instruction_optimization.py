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
    GREETING = "greeeting"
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
    