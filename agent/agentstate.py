from datetime import datetime
from typing import List, TypedDict, Optional, Dict, Any
from uuid import uuid4, UUID
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

class MessageDict(TypedDict):
    content: str
    message_type: str  # 'user' or 'ai'
    timestamp: datetime

class RoadmapStepDict(TypedDict):
    step_id: int
    title: str
    description: str

class RoadMap(TypedDict):
    RoadMap_id: int
    total_time: str
    level: str
    RoadMap_finalization: bool
    learning_url: str
    your_ability_after_course: str
    table_of_content: List[RoadmapStepDict]

class AgentState(TypedDict):
    conversation_id: UUID
    current_message: HumanMessage
    message_history: List[MessageDict]
    intent: str
    roadmap: RoadMap
    current_reading_step: int
    ai_message: AIMessage

class ChatBotAgentState(TypedDict):
    """State for the chatbot graph execution"""
    conversation_id: UUID
    user_session: str
    current_message: str
    message_history: List[MessageDict]
    user_intent: str
    roadmap: RoadMap
    current_reading_step: int
    ai_response: str
    llm_messages: Optional[List[Any]]
    step_completion_status: Optional[Dict[str, Any]]
    learning_progress: Optional[Dict[str, Any]]
    current_step_content: Optional[str]
    step_understanding_confirmed: Optional[bool]