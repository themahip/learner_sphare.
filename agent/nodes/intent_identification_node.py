import logging
from datetime import datetime

from agent.agentstate import AgentState
from agent.services.intent_classification_service import IntentIdentificationService
from agent.models import Conversation
from agent.models import RoadMap
from langchain_core.messages import AIMessage

logger = logging.getLogger(__name__)

def identify_intent_node(state: AgentState) -> AgentState:
    try:
        # Extract content from HumanMessage object
        current_message = state.get("current_message", "")
        if hasattr(current_message, 'content'):
            user_message = current_message.content.strip()
        else:
            user_message = str(current_message).strip()
            
        if not user_message:
            raise ValueError("Current user message is empty or not provided.")

        conversational_id = state.get("conversation_id")
        if not conversational_id:
            raise ValueError("conversation_id is missing from the state.")

        conversation = Conversation.objects.select_related('roadmap').get(
            conversational_id=conversational_id
        )

        # Check if roadmap exists and is complete
        try:
            roadmap = conversation.roadmap
            # Only go directly to active learning if roadmap is complete and has steps
            if (roadmap.road_map_finalization and 
                hasattr(roadmap, 'table_of_content') and 
                roadmap.table_of_content and 
                len(roadmap.table_of_content) > 0):
                state["intent"] = "active_learning"
                return state
            else:
                # Roadmap exists but is incomplete, need to regenerate
                raise RoadMap.DoesNotExist

        except RoadMap.DoesNotExist:
            # No roadmap or incomplete roadmap - need to generate one
            intent_service = IntentIdentificationService()

            conversation_history = [
                msg["content"] for msg in state.get("message_history", [])
            ]
            intent_response = intent_service.run(user_message, conversation_history)

            state["intent"] = intent_response.get("intent", "")
            ai_message_text = intent_response.get("ai_message", "")
            state["ai_message"] = AIMessage(content=ai_message_text)

            if ai_message_text:
                # Add AI message to message history
                if "message_history" not in state:
                    state["message_history"] = []
                
                ai_message_dict = {
                    "content": ai_message_text,
                    "message_type": "ai",
                    "timestamp": datetime.utcnow()
                }
                state["message_history"].append(ai_message_dict)
                
                # Save message history to database
                try:
                    metadata = getattr(conversation, 'metadata', {}) or {}
                    metadata['message_history'] = state["message_history"]
                    conversation.metadata = metadata
                    conversation.save()
                    logger.info(f"Message history saved to conversation {conversational_id}")
                except Exception as e:
                    logger.error(f"Failed to save message history: {str(e)}")

            return state

    except Exception as e:
        logger.error(f"Error in identify_intent_node: {str(e)}", exc_info=True)
        raise RuntimeError(f"Error in identify_intent_node: {str(e)}") from e
