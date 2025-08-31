import logging
from datetime import datetime
from typing import Dict, Any, Optional
from django.db import transaction
from django.utils import timezone

from agent.models import (
    Conversation, RoadMapEachStep, StepCompletion, 
    UserLearningGraphEachRoadMap
)

logger = logging.getLogger(__name__)

class StepCompletionService:
    """
    Service for managing step completion and progress tracking
    """
    
    def __init__(self, conversation_id: str):
        self.conversation_id = conversation_id
        self.conversation = None
        self.learning_graph = None
        
    def _get_conversation_objects(self):
        """Get conversation and related objects"""
        if not self.conversation:
            self.conversation = Conversation.objects.get(conversational_id=self.conversation_id)
            self.learning_graph = getattr(self.conversation, 'learning_graph_conversation', None)
    
    def mark_step_completed(self, step_number: int, understanding_score: int = 4, 
                           user_feedback: str = "", time_taken_minutes: int = 0) -> Dict[str, Any]:
        """
        Mark a specific step as completed and update all related records
        """
        try:
            with transaction.atomic():
                self._get_conversation_objects()
                
                # Get the step
                step = RoadMapEachStep.objects.get(
                    conversation=self.conversation,
                    step_number=step_number
                )
                
                # Update step completion status
                step.completed = True
                step.completed_at = timezone.now()
                step.understanding_confirmed = True
                step.time_spent_minutes = time_taken_minutes
                step.save()
                
                # Update learning graph
                if self.learning_graph:
                    if step_number not in self.learning_graph.completed_list:
                        self.learning_graph.completed_list.append(step_number)
                    
                    # Move to next step if available
                    roadmap = getattr(self.conversation, 'roadmap', None)
                    if roadmap and roadmap.table_of_content:
                        total_steps = len(roadmap.table_of_content)
                        if step_number + 1 < total_steps:
                            self.learning_graph.current_step = step_number + 1
                        else:
                            # All steps completed
                            self.learning_graph.current_step = total_steps - 1
                    
                    self.learning_graph.save()
                
                # Create completion record
                completion = StepCompletion.objects.create(
                    conversation=self.conversation,
                    step=step,
                    understanding_score=understanding_score,
                    user_feedback=user_feedback,
                    time_taken_minutes=time_taken_minutes
                )
                
                logger.info(f"Step {step_number} marked as completed for conversation {self.conversation_id}")
                
                return {
                    "success": True,
                    "step_completed": step_number,
                    "completion_id": completion.id,
                    "next_step": self.learning_graph.current_step if self.learning_graph else None,
                    "message": f"Step {step_number} completed successfully"
                }
                
        except RoadMapEachStep.DoesNotExist:
            logger.error(f"Step {step_number} not found for conversation {self.conversation_id}")
            return {"success": False, "error": f"Step {step_number} not found"}
        except Exception as e:
            logger.error(f"Error marking step {step_number} completed: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def update_step_progress(self, step_number: int, progress_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update step progress without marking it as completed
        """
        try:
            with transaction.atomic():
                self._get_conversation_objects()
                
                # Get the step
                step = RoadMapEachStep.objects.get(
                    conversation=self.conversation,
                    step_number=step_number
                )
                
                # Update step fields based on progress data
                if 'content' in progress_data:
                    step.content = progress_data['content']
                
                if 'understanding_confirmed' in progress_data:
                    step.understanding_confirmed = progress_data['understanding_confirmed']
                
                if 'user_responses' in progress_data:
                    current_responses = step.user_responses or []
                    current_responses.append({
                        'timestamp': timezone.now().isoformat(),
                        'response_type': progress_data.get('response_type', 'progress_update'),
                        'understanding_confirmed': progress_data.get('understanding_confirmed', False),
                        'user_input': progress_data.get('user_input', ''),
                        'ai_response': progress_data.get('ai_response', '')
                    })
                    step.user_responses = current_responses
                
                if 'time_spent_minutes' in progress_data:
                    step.time_spent_minutes = progress_data['time_spent_minutes']
                
                if 'difficulty_rating' in progress_data:
                    step.difficulty_rating = progress_data['difficulty_rating']
                
                step.save()
                
                logger.info(f"Step {step_number} progress updated for conversation {self.conversation_id}")
                
                return {
                    "success": True,
                    "step_updated": step_number,
                    "message": f"Step {step_number} progress updated successfully"
                }
                
        except RoadMapEachStep.DoesNotExist:
            logger.error(f"Step {step_number} not found for conversation {self.conversation_id}")
            return {"success": False, "error": f"Step {step_number} not found"}
        except Exception as e:
            logger.error(f"Error updating step {step_number} progress: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def get_step_status(self, step_number: int) -> Dict[str, Any]:
        """
        Get current status of a specific step
        """
        try:
            self._get_conversation_objects()
            
            step = RoadMapEachStep.objects.get(
                conversation=self.conversation,
                step_number=step_number
            )
            
            return {
                "success": True,
                "step_number": step.step_number,
                "title": step.title,
                "description": step.description,
                "completed": step.completed,
                "completed_at": step.completed_at.isoformat() if step.completed_at else None,
                "understanding_confirmed": step.understanding_confirmed,
                "time_spent_minutes": step.time_spent_minutes,
                "difficulty_rating": step.difficulty_rating,
                "user_responses_count": len(step.user_responses) if step.user_responses else 0
            }
            
        except RoadMapEachStep.DoesNotExist:
            return {"success": False, "error": f"Step {step_number} not found"}
        except Exception as e:
            logger.error(f"Error getting step {step_number} status: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def get_learning_progress_summary(self) -> Dict[str, Any]:
        """
        Get overall learning progress summary
        """
        try:
            self._get_conversation_objects()
            
            if not self.learning_graph:
                return {"success": False, "error": "No learning graph found"}
            
            # Get all steps for this conversation
            steps = RoadMapEachStep.objects.filter(
                conversation=self.conversation
            ).order_by('step_number')
            
            completed_steps = steps.filter(completed=True)
            in_progress_steps = steps.filter(completed=False, understanding_confirmed=True)
            not_started_steps = steps.filter(completed=False, understanding_confirmed=False)
            
            # Calculate time statistics
            total_time_spent = sum(step.time_spent_minutes for step in completed_steps)
            avg_time_per_step = total_time_spent / len(completed_steps) if completed_steps else 0
            
            return {
                "success": True,
                "total_steps": steps.count(),
                "completed_steps": completed_steps.count(),
                "in_progress_steps": in_progress_steps.count(),
                "not_started_steps": not_started_steps.count(),
                "completion_percentage": (completed_steps.count() / steps.count()) * 100 if steps.count() > 0 else 0,
                "current_step": self.learning_graph.current_step,
                "total_time_spent_minutes": total_time_spent,
                "average_time_per_step_minutes": avg_time_per_step,
                "started_learning": self.learning_graph.started_learning,
                "completed_list": self.learning_graph.completed_list
            }
            
        except Exception as e:
            logger.error(f"Error getting learning progress summary: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def reset_step_progress(self, step_number: int) -> Dict[str, Any]:
        """
        Reset progress for a specific step
        """
        try:
            with transaction.atomic():
                self._get_conversation_objects()
                
                step = RoadMapEachStep.objects.get(
                    conversation=self.conversation,
                    step_number=step_number
                )
                
                # Reset step progress
                step.completed = False
                step.completed_at = None
                step.understanding_confirmed = False
                step.user_responses = []
                step.time_spent_minutes = 0
                step.save()
                
                # Remove from completed list if present
                if self.learning_graph and step_number in self.learning_graph.completed_list:
                    self.learning_graph.completed_list.remove(step_number)
                    self.learning_graph.save()
                
                # Delete completion records
                StepCompletion.objects.filter(
                    conversation=self.conversation,
                    step=step
                ).delete()
                
                logger.info(f"Step {step_number} progress reset for conversation {self.conversation_id}")
                
                return {
                    "success": True,
                    "step_reset": step_number,
                    "message": f"Step {step_number} progress reset successfully"
                }
                
        except RoadMapEachStep.DoesNotExist:
            return {"success": False, "error": f"Step {step_number} not found"}
        except Exception as e:
            logger.error(f"Error resetting step {step_number} progress: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
    
    def get_step_analytics(self, step_number: int) -> Dict[str, Any]:
        """
        Get detailed analytics for a specific step
        """
        try:
            self._get_conversation_objects()
            
            step = RoadMapEachStep.objects.get(
                conversation=self.conversation,
                step_number=step_number
            )
            
            # Get completion records
            completions = StepCompletion.objects.filter(step=step)
            
            analytics = {
                "success": True,
                "step_number": step.step_number,
                "title": step.title,
                "total_attempts": completions.count(),
                "average_understanding_score": 0,
                "total_time_spent": step.time_spent_minutes,
                "user_responses_analysis": {
                    "total_responses": len(step.user_responses) if step.user_responses else 0,
                    "response_types": {},
                    "understanding_trend": []
                }
            }
            
            # Calculate average understanding score
            if completions.exists():
                total_score = sum(c.understanding_score for c in completions)
                analytics["average_understanding_score"] = total_score / completions.count()
            
            # Analyze user responses
            if step.user_responses:
                response_types = {}
                understanding_trend = []
                
                for response in step.user_responses:
                    response_type = response.get('response_type', 'unknown')
                    response_types[response_type] = response_types.get(response_type, 0) + 1
                    
                    understanding_trend.append({
                        'timestamp': response.get('timestamp'),
                        'understanding_confirmed': response.get('understanding_confirmed', False)
                    })
                
                analytics["user_responses_analysis"]["response_types"] = response_types
                analytics["user_responses_analysis"]["understanding_trend"] = understanding_trend
            
            return analytics
            
        except RoadMapEachStep.DoesNotExist:
            return {"success": False, "error": f"Step {step_number} not found"}
        except Exception as e:
            logger.error(f"Error getting step {step_number} analytics: {str(e)}", exc_info=True)
            return {"success": False, "error": str(e)}
