import logging
import json
from datetime import datetime
from typing import Dict, Any
from langchain_core.messages import AIMessage
from agent.agentstate import AgentState, MessageDict
from agent.services.active_learning_service import ActiveLearningService

logger = logging.getLogger(__name__)

def active_learning_node(state: AgentState) -> AgentState:
    """
    Active learning node that manages step-by-step learning progression.
    Uses LLM to provide interactive learning content and tracks step completion.
    """
    try:
        # Extract state information
        conversation_id = state.get("conversation_id")
        
        # Extract content from HumanMessage object
        current_message = state.get("current_message", "")
        if hasattr(current_message, 'content'):
            user_message = current_message.content.strip()
        else:
            user_message = str(current_message).strip()
            
        message_history = state.get("message_history", [])
        
        if not conversation_id:
            logger.error("No conversation_id found in state")
            return state
        
        # Initialize active learning service
        active_learning_service = ActiveLearningService(str(conversation_id))
        
        # Initialize learning session if needed
        session_init = active_learning_service.initialize_learning_session()
        if not session_init.get("success"):
            logger.error(f"Failed to initialize learning session: {session_init.get('error')}")
            error_message = f"Error initializing learning session: {session_init.get('error')}"
            state["ai_message"] = AIMessage(content=error_message)
            return state
        
        # Get AI response for learning
        learning_response = active_learning_service.get_learning_response(
            user_message, message_history
        )
        
        if not learning_response.get("success"):
            logger.error(f"Failed to get learning response: {learning_response.get('error')}")
            error_message = f"Error getting learning response: {learning_response.get('error')}"
            state["ai_message"] = AIMessage(content=error_message)
            return state
        
        # Extract AI response data
        ai_response_data = learning_response.get("ai_response", {})
        step_completed = learning_response.get("step_completed", False)
        
        # Create AI message object
        ai_message_content = ai_response_data if isinstance(ai_response_data, str) else json.dumps(ai_response_data, indent=2)
        ai_message = AIMessage(content=ai_message_content)
        
        # Update state with learning information
        state["ai_message"] = ai_message
        
        # Update learning progress in state
        progress = active_learning_service.get_learning_progress()
        if progress.get("success"):
            state["current_reading_step"] = progress.get("current_step", 1)
        
        # Add current step content to state
        state["current_step_content"] = ai_response_data
        
        # Add AI message to message history
        if "message_history" not in state:
            state["message_history"] = []
        
        # Add the AI response to message history
        ai_message_dict: MessageDict = {
            "content": ai_message_content,
            "message_type": "ai",
            "timestamp": datetime.utcnow()
        }
        state["message_history"].append(ai_message_dict)
        
        # Persist the updated message history to database
        active_learning_service.save_message_history(state["message_history"])
        
        # Log successful processing
        logger.info(
            f"Active learning node processed for conversation {conversation_id}, "
            f"step {progress.get('current_step', 0)}, "
            f"step completed: {step_completed}"
        )
        
        return state
        
    except Exception as e:
        logger.exception(f"Error in active learning node: {str(e)}")
        # Return error response in state
        error_message = f"An error occurred during learning: {str(e)}"
        state["ai_message"] = AIMessage(content=error_message)
        
        # Add error message to history
        if "message_history" not in state:
            state["message_history"] = []
        
        error_message_dict: MessageDict = {
            "content": error_message,
            "message_type": "ai",
            "timestamp": datetime.utcnow()
        }
        state["message_history"].append(error_message_dict)
        
        return state
