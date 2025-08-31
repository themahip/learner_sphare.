import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from django.db import transaction
from django.utils import timezone

from agent.models import (
    Conversation, RoadMap, UserLearningGraphEachRoadMap, 
    RoadMapEachStep, StepCompletion
)
from agent.services.llm_model_loader_service import openai_model_loader
from agent.prompts.active_learning_prompt import ACTIVE_LEARNING_PROMPT
from agent.services.format_json_service import FormatJsonService

logger = logging.getLogger(__name__)

class ActiveLearningService:
    """
    Service for managing active learning sessions with step-by-step progression
    """
    
    def __init__(self, conversation_id: str, model_name: str = "gpt-4", temperature: float = 0.7):
        self.conversation_id = conversation_id
        self.llm = openai_model_loader(model_name, temperature)
        self.format_json= FormatJsonService()
        self.conversation = None
        self.roadmap = None
        self.learning_graph = None
        self.current_step = None
        
    def initialize_learning_session(self) -> Dict[str, Any]:
        """Initialize the learning session and get current step information"""
        try:
            with transaction.atomic():
                # Get conversation and related objects
                self.conversation = Conversation.objects.get(conversational_id=self.conversation_id)
                self.roadmap = RoadMap.objects.get(conversation_id=self.conversation.conversational_id)
                
                if not self.roadmap:
                    raise ValueError("No roadmap found for this conversation. Please generate a roadmap first.")
                
                # Check if roadmap has required data
                if not hasattr(self.roadmap, 'table_of_content') or not self.roadmap.table_of_content:
                    raise ValueError("Roadmap is incomplete. Please regenerate the roadmap first.")
                
                if not self.roadmap.road_map_finalization:
                    raise ValueError("Roadmap is not finalized. Please complete roadmap generation first.")
                
                # Get or create learning graph
                self.learning_graph, created = UserLearningGraphEachRoadMap.objects.get_or_create(
                    conversation=self.conversation,
                    defaults={
                        'road_map': self.roadmap,
                        'started_learning': True,
                        'current_step': 0
                    }
                )
                
                if created:
                    self.learning_graph.started_learning = True
                    self.learning_graph.save()
                
                # Get current step
                current_step_number = self.learning_graph.current_step
                self.current_step = self._get_or_create_step(current_step_number)
                
                return {
                    "success": True,
                    "current_step": current_step_number,
                    "step_title": self.current_step.title,
                    "total_steps": len(self.roadmap.table_of_content),
                    "completed_steps": len(self.learning_graph.completed_list)
                }
                
        except Exception as e:
            logger.error(f"Error initializing learning session: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def _get_or_create_step(self, step_number: int) -> RoadMapEachStep:
        """Get existing step or create new one from roadmap"""
        try:
            step = RoadMapEachStep.objects.get(
                conversation=self.conversation,
                road_map=self.roadmap,
                step_number=step_number
            )
        except RoadMapEachStep.DoesNotExist:
            # Create step from roadmap data
            roadmap_step_data = self.roadmap.table_of_content[step_number]
            step = RoadMapEachStep.objects.create(
                conversation=self.conversation,
                road_map=self.roadmap,
                step_number=step_number,
                title=roadmap_step_data.get('title', f'Step {step_number}'),
                description=roadmap_step_data.get('description', ''),
                content=roadmap_step_data.get('content', '')
            )
        
        return step
    
    def get_learning_response(self, user_message: str, message_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get AI response for learning session"""
        try:
            # Build context for LLM
            context = self._build_llm_context(user_message, message_history)
            
            # Get LLM response
            response = self.llm.invoke(context)
            
            # Parse JSON response
            ai_response = self.format_json._clean_json_response(response.content)
            
            # Fallback if LLM doesn't return valid JSON
            if not ai_response or not isinstance(ai_response, dict):
                ai_response = self._create_fallback_response(response.content)
            
            # Update step completion status
            if ai_response.get('is_step_completed', False):
                self._mark_step_completed(ai_response)
            
            # Update learning progress
            self._update_learning_progress(ai_response)
            
            return {
                "success": True,
                "ai_response": ai_response.get("content", str(ai_response)),
                "current_step": self.learning_graph.current_step,
                "step_completed": ai_response.get('is_step_completed', False)
            }
            
        except Exception as e:
            logger.error(f"Error getting learning response: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def save_message_history(self, message_history: List[Dict[str, Any]]) -> bool:
        """Save message history to the conversation for persistence"""
        try:
            if not self.conversation:
                self.conversation = Conversation.objects.get(conversational_id=self.conversation_id)
            
            # Store message history in conversation metadata
            # We'll use a JSONField to store this temporarily until we have a proper Message model
            if hasattr(self.conversation, 'metadata'):
                # If conversation has metadata field, use it
                metadata = getattr(self.conversation, 'metadata', {}) or {}
                metadata['message_history'] = message_history
                self.conversation.metadata = metadata
                self.conversation.save()
            else:
                # Store in learning graph as fallback
                if self.learning_graph:
                    metadata = getattr(self.learning_graph, 'metadata', {}) or {}
                    metadata['message_history'] = message_history
                    self.learning_graph.metadata = metadata
                    self.learning_graph.save()
            
            logger.info(f"Message history saved for conversation {self.conversation_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving message history: {str(e)}", exc_info=True)
            return False
    
    def get_message_history(self) -> List[Dict[str, Any]]:
        """Retrieve message history from the conversation"""
        try:
            if not self.conversation:
                self.conversation = Conversation.objects.get(conversational_id=self.conversation_id)
            
            # Try to get from conversation metadata first
            if hasattr(self.conversation, 'metadata'):
                metadata = getattr(self.conversation, 'metadata', {}) or {}
                return metadata.get('message_history', [])
            
            # Fallback to learning graph metadata
            if self.learning_graph:
                metadata = getattr(self.learning_graph, 'metadata', {}) or {}
                return metadata.get('message_history', [])
            
            return []
            
        except Exception as e:
            logger.error(f"Error retrieving message history: {str(e)}", exc_info=True)
            return []
    
    def _build_llm_context(self, user_message: str, message_history: List[Dict[str, Any]]) -> str:
        """Build context for LLM including prompt and conversation history"""
        context = f"""
{ACTIVE_LEARNING_PROMPT}

## Current Learning Context

**Conversation ID:** {self.conversation_id}
**Current Step:** {self.current_step.step_number + 1}
**Step Title:** {self.current_step.title}
**Step Description:** {self.current_step.description}
**Total Steps:** {len(self.roadmap.table_of_content)}
**Completed Steps:** {len(self.learning_graph.completed_list)}

**Roadmap Level:** {self.roadmap.level}
**Learning URL:** {self.roadmap.learning_url}

**Current Step Status:**
- Completed: {self.current_step.completed}
- Understanding Confirmed: {self.current_step.understanding_confirmed}
- Time Spent: {self.current_step.time_spent_minutes} minutes

**User Message:** {user_message}

**Message History:**
{self._format_message_history(message_history)}

**Instructions:** Based on the user's message and current step status, provide an appropriate response in the required JSON format. Consider whether the user is ready to move to the next step or needs more explanation of the current concept.
"""
        return context
    
    def _format_message_history(self, message_history: List[Dict[str, Any]]) -> str:
        """Format message history for LLM context"""
        formatted = []
        for msg in message_history[-5:]:  # Last 5 messages for context
            role = "User" if msg.get('message_type') == 'user' else "Assistant"
            content = msg.get('content', '')[:200]  # Limit content length
            formatted.append(f"{role}: {content}")
        return "\n".join(formatted)
    
    def _create_fallback_response(self, llm_content: str) -> Dict[str, Any]:
        """Create fallback response if LLM doesn't return valid JSON"""
        return {
            "response_type": "concept_review",
            "step_number": self.current_step.step_number + 1,
            "step_title": self.current_step.title,
            "content": f"I apologize for the formatting issue. Let me explain this concept clearly: {llm_content}",
            "interactive_question": "Do you understand this concept? Can you explain it back to me?",
            "expected_answer": "User should be able to explain the concept in their own words",
            "is_step_completed": False,
            "understanding_confirmed": False,
            "next_action": "wait_for_answer",
            "learning_tips": ["Take your time to understand", "Ask questions if unclear", "Practice explaining concepts"],
            "examples": ["Real-world applications", "Code examples", "Analogies"],
            "user_guidance": "Please let me know if you understand this concept or if you need more explanation."
        }
    
    def _mark_step_completed(self, ai_response: Dict[str, Any]) -> None:
        """Mark current step as completed and update database"""
        try:
            with transaction.atomic():
                # Update step completion
                self.current_step.completed = True
                self.current_step.completed_at = timezone.now()
                self.current_step.understanding_confirmed = True
                self.current_step.save()
                
                # Add to completed list
                if self.current_step.step_number not in self.learning_graph.completed_list:
                    self.learning_graph.completed_list.append(self.current_step.step_number)
                
                # Update current step to next step
                next_step_number = self.current_step.step_number + 1
                if next_step_number < len(self.roadmap.table_of_content):
                    self.learning_graph.current_step = next_step_number
                    self.current_step = self._get_or_create_step(next_step_number)
                else:
                    # All steps completed
                    self.learning_graph.current_step = len(self.roadmap.table_of_content) - 1
                
                self.learning_graph.save()
                
                # Create step completion record
                StepCompletion.objects.create(
                    conversation=self.conversation,
                    step=self.current_step,
                    understanding_score=4,  # Excellent - step was completed
                    time_taken_minutes=self.current_step.time_spent_minutes
                )
                
                logger.info(f"Step {self.current_step.step_number} marked as completed for conversation {self.conversation_id}")
                
        except Exception as e:
            logger.error(f"Error marking step completed: {str(e)}", exc_info=True)
            raise
    
    def _update_learning_progress(self, ai_response: Dict[str, Any]) -> None:
        """Update learning progress based on AI response"""
        try:
            # Update step content if provided
            if ai_response.get('content'):
                self.current_step.content = ai_response.get('content')
            
            # Update user responses
            user_responses = self.current_step.user_responses or []
            user_responses.append({
                'timestamp': timezone.now().isoformat(),
                'response_type': ai_response.get('response_type'),
                'understanding_confirmed': ai_response.get('understanding_confirmed', False)
            })
            self.current_step.user_responses = user_responses
            
            # Update understanding confirmation
            if ai_response.get('understanding_confirmed'):
                self.current_step.understanding_confirmed = True
            
            self.current_step.save()
            
        except Exception as e:
            logger.error(f"Error updating learning progress: {str(e)}", exc_info=True)
    
    def get_learning_progress(self) -> Dict[str, Any]:
        """Get current learning progress"""
        try:
            if not self.learning_graph:
                self.initialize_learning_session()
            
            return {
                "success": True,
                "current_step": self.learning_graph.current_step + 1,
                "total_steps": len(self.roadmap.table_of_content),
                "completed_steps": len(self.learning_graph.completed_list),
                "completion_percentage": (len(self.learning_graph.completed_list) / len(self.roadmap.table_of_content)) * 100,
                "current_step_title": self.current_step.title if self.current_step else "No step",
                "started_learning": self.learning_graph.started_learning,
                "roadmap_level": self.roadmap.level
            }
            
        except Exception as e:
            logger.error(f"Error getting learning progress: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def reset_learning_session(self) -> Dict[str, Any]:
        """Reset learning session to start from beginning"""
        try:
            with transaction.atomic():
                if self.learning_graph:
                    self.learning_graph.current_step = 0
                    self.learning_graph.completed_list = []
                    self.learning_graph.save()
                
                # Reset all steps
                RoadMapEachStep.objects.filter(
                    conversation=self.conversation,
                    road_map=self.roadmap
                ).update(
                    completed=False,
                    completed_at=None,
                    understanding_confirmed=False,
                    user_responses=[]
                )
                
                # Get first step
                self.current_step = self._get_or_create_step(0)
                
                return {"success": True, "message": "Learning session reset successfully"}
                
        except Exception as e:
            logger.error(f"Error resetting learning session: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
