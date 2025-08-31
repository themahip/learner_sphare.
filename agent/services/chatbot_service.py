import logging
import importlib.util
from typing import Any
from uuid import UUID

from agent.nodes.build_initial_state import build_initial_state
from agent.graph.chatbot_graph import chatbot_graph
from agent.models import Conversation

logger = logging.getLogger(__name__)

class ChatBotService:
    """
    this is the serrvice that will invoke the chatbot graph.
    """

    def chatbot_service(
        self, user_query: str, conversation_id: UUID) -> dict:
        """
        This method will invoke the chatbot graph and return the response.
        """
        try:
            if not conversation_id:
                raise ValueError("conversation_id is required")
            
            conversation= Conversation.objects.get(conversational_id= conversation_id)
            
            
            # Build the initial state
            initial_state = build_initial_state(
                user_query, conversation_id
            )

            config= {"configurable":{"thread_id": conversation_id}}

            # Run the graph with the initial state
            final_state = chatbot_graph.invoke(initial_state, config)

            # Extract the response from the final state
            response = {
                "intent": final_state.get("intent", ""),
                "ai_message": final_state.get("ai_message", ""),
                "message_history": final_state.get("message_history", []),
                "current_reading_step": final_state.get("current_reading_step", 0),
                "roadmap": final_state.get("roadmap", {}),
            }

            return response
        
        except Conversation.DoesNotExist:
            logger.error(f"Conversation with id {conversation_id} does not exist.", exc_info=True)
            raise ValueError(f"Conversation with id {conversation_id} does not exist.")
        
        except Exception as e:
            logger.error(f"Error in chatbot_service: {str(e)}", exc_info=True)
            raise Exception(f"Error in chatbot_service: {str(e)}") from e