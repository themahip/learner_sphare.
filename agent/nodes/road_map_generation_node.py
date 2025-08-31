import logging
from datetime import datetime, timezone

from agent.agentstate import AgentState, MessageDict
from agent.services.roadmap_generation_service import RoadmapGenerationService
from langchain_core.messages import AIMessage

from agent.models import Conversation, RoadMap, RoadMapEachStep 

logger = logging.getLogger(__name__)

def roadmap_generation_node(state: AgentState) -> AgentState:
    """
    Identifies user intent and generates a roadmap for the user.
    Updates the AgentState and persists roadmap and steps in the database.
    """
    try:
        # Extract content from HumanMessage object
        current_message = state.get("current_message", "")
        if hasattr(current_message, 'content'):
            user_message = current_message.content.strip()
        else:
            user_message = str(current_message).strip()
            
        if not user_message:
            raise ValueError("Current user message is empty or not provided.")

        conversation_id = state.get("conversation_id")
        if not conversation_id:
            raise ValueError("Conversation ID is missing in AgentState.")

        # Get or create conversation in DB
        conversation_obj, _ = Conversation.objects.get_or_create(
            conversational_id=conversation_id
        )

        # Initialize roadmap service
        roadmap_service = RoadmapGenerationService()

        # Run roadmap generation
        conversation_history = state.get("message_history", [])
        roadmap_data = roadmap_service.run(user_message, conversation_history)

        # Update or create RoadMap object in DB
        roadmap_obj, _ = RoadMap.objects.update_or_create(
            conversation=conversation_obj,
            defaults={
                "total_time": roadmap_data.get("total_time", ""),
                "level": roadmap_data.get("level", ""),
                "learning_url": roadmap_data.get("learning_url", ""),
                "your_ability_after_course": roadmap_data.get("your_ability_after_course", ""),
                "table_of_content": roadmap_data.get("table_of_content", {}),
                "road_map_finalization": roadmap_data.get("RoadMap_finalization", False),
            }
        )

        # Delete existing steps to avoid duplicates and recreate
        RoadMapEachStep.objects.filter(road_map=roadmap_obj).delete()

        # Create steps
        for i, step in enumerate(roadmap_data.get("table_of_content", [])):
            RoadMapEachStep.objects.create(
                conversation=conversation_obj,
                road_map=roadmap_obj,
                step_number=i,
                title=step.get("title", ""),
                description=step.get("description", ""),
                completed=False
            )

        # Update state with roadmap
        state["roadmap"] = roadmap_data
        
        # Generate AI response message
        ai_response = roadmap_service.give_ai_response(roadmap_data)
        ai_message_text = ai_response.get("ai_message", "")
        state["ai_message"] = AIMessage(content=ai_message_text)

        # Append AI message to state message history
        if ai_message_text:
            if "message_history" not in state:
                state["message_history"] = []
            
            ai_message_dict = MessageDict(
                content=ai_message_text,
                message_type="ai",
                timestamp=datetime.now(timezone.utc).isoformat()
            )
            state["message_history"].append(ai_message_dict)
            
            # Save message history to database
            try:
                metadata = getattr(conversation_obj, 'metadata', {}) or {}
                metadata['message_history'] = state["message_history"]
                conversation_obj.metadata = metadata
                conversation_obj.save()
                logger.info(f"Message history saved to conversation {conversation_id}")
            except Exception as e:
                logger.error(f"Failed to save message history: {str(e)}")
        
        if roadmap_data["RoadMap_finalization"]:
            state["intent"] = "active_learning"
            
        return state

    except Exception as e:
        logger.error(f"Error in identify_intent_node: {str(e)}", exc_info=True)
        raise RuntimeError(f"Error in identify_intent_node: {str(e)}") from e

