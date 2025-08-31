from uuid import uuid4, UUID
from datetime import datetime
from typing import Optional, List
from langchain_core.messages import HumanMessage

from agent.agentstate import AgentState, MessageDict, RoadMap
from agent.models import Conversation, RoadMap as RoadMapModel, UserLearningGraphEachRoadMap


def build_initial_state(user_query: str, conversation_id: Optional[UUID] = None) -> AgentState:
    # Get or create conversation
    if conversation_id:
        conversation = Conversation.objects.filter(conversational_id=conversation_id).first()
        if not conversation:
            conversation = Conversation.objects.create(conversational_id=conversation_id)
    else:
        conversation = Conversation.objects.create()

    # Default empty roadmap data
    roadmap_data: RoadMap = {
        "RoadMap_id": 0,
        "total_time": "",
        "level": "",
        "RoadMap_finalization": False,
        "learning_url": "",
        "your_ability_after_course": "",
        "table_of_content": []
    }

    # Try fetching roadmap
    roadmap_obj = getattr(conversation, "roadmap", None)
    if roadmap_obj:
        roadmap_data = {
            "RoadMap_id": roadmap_obj.id or 0,
            "total_time": roadmap_obj.total_time or "",
            "level": roadmap_obj.level or "",
            "RoadMap_finalization": bool(roadmap_obj.road_map_finalization),
            "learning_url": roadmap_obj.learning_url or "",
            "your_ability_after_course": roadmap_obj.your_ability_after_course or "",
            "table_of_content": roadmap_obj.table_of_content or []
        }

    # Try fetching learning graph
    learning_graph = getattr(conversation, "learning_graph_conversation", None)
    current_step = learning_graph.current_step if (learning_graph and learning_graph.current_step is not None) else 0

    
    # Try to get from conversation metadata first
    # if hasattr(conversation, 'metadata') and conversation.metadata:
    #     stored_history = conversation.metadata.get('message_history', [])
    #     if stored_history:
    #         message_history = stored_history
    
    # # If no stored history, try learning graph metadata as fallback
    # if not message_history and learning_graph and hasattr(learning_graph, 'metadata') and learning_graph.metadata:
    #     stored_history = learning_graph.metadata.get('message_history', [])
    #     if stored_history:
    #         message_history = stored_history
    
    # # Add current user query to message history if it's not already there
    # current_query_exists = any(
    #     msg.get('content') == user_query and msg.get('message_type') == 'user' 
    #     for msg in message_history
    # )
    
    # if not current_query_exists and user_query:
    #     message_history.append({
    #         "content": user_query,
    #         "message_type": "user",
    #         "timestamp": datetime.utcnow()
    #     })

    # Build final agent state
    state: AgentState = {
        "conversation_id": conversation.conversational_id,
        "current_message": HumanMessage(content=user_query or ""),
        "intent": "learn_new_topic",
        "roadmap": roadmap_data,
        "current_reading_step": current_step,
        "ai_message": None
    }

    return state
