import logging
from datetime import datetime, timedelta
from django.db.models import Count, Avg, Sum, Q, F
from django.utils import timezone
from django.db.models.functions import TruncDate

from agent.models import (
    Conversation, RoadMap, UserLearningGraphEachRoadMap, 
    RoadMapEachStep, StepCompletion, UserLearningGraphAllRoadMaps
)

logger = logging.getLogger(__name__)


class LearningAnalyticsService:
    """
    Service class for calculating learning analytics and metrics.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def get_conversation_analytics(self, conversation_id):
        """
        Get analytics for a specific conversation.
        """
        try:
            conversation = Conversation.objects.get(conversational_id=conversation_id)
            
            # Get message history from metadata
            message_history = conversation.metadata.get('message_history', [])
            
            # Calculate message counts
            user_messages = len([msg for msg in message_history if msg.get('message_type') == 'user'])
            ai_messages = len([msg for msg in message_history if msg.get('message_type') == 'ai'])
            total_messages = len(message_history)
            
            # Calculate conversation duration
            if message_history:
                first_message_time = datetime.fromisoformat(message_history[0]['timestamp'].replace('Z', '+00:00'))
                last_message_time = datetime.fromisoformat(message_history[-1]['timestamp'].replace('Z', '+00:00'))
                duration_minutes = int((last_message_time - first_message_time).total_seconds() / 60)
            else:
                duration_minutes = 0
            
            # Get last activity
            last_activity = conversation.updated_at if hasattr(conversation, 'updated_at') else conversation.created_at
            
            return {
                'conversation_id': str(conversation.conversational_id),
                'total_messages': total_messages,
                'user_messages': user_messages,
                'ai_messages': ai_messages,
                'conversation_duration_minutes': duration_minutes,
                'created_at': conversation.created_at,
                'last_activity': last_activity,
                'message_history': message_history
            }
            
        except Conversation.DoesNotExist:
            raise ValueError(f"Conversation with ID {conversation_id} not found")
        except Exception as e:
            self.logger.error(f"Error getting conversation analytics: {str(e)}")
            raise
    
    def get_roadmap_analytics(self, conversation_id):
        """
        Get analytics for a specific roadmap.
        """
        try:
            conversation = Conversation.objects.get(conversational_id=conversation_id)
            
            try:
                roadmap = RoadMap.objects.get(conversation=conversation)
                learning_graph = UserLearningGraphEachRoadMap.objects.get(conversation=conversation)
                steps = RoadMapEachStep.objects.filter(conversation=conversation, road_map=roadmap)
                
                total_steps = steps.count()
                completed_steps = steps.filter(completed=True).count()
                completion_percentage = (completed_steps / total_steps * 100) if total_steps > 0 else 0
                
                return {
                    'roadmap_id': roadmap.id,
                    'level': roadmap.level,
                    'total_time': roadmap.total_time,
                    'total_steps': total_steps,
                    'completed_steps': completed_steps,
                    'completion_percentage': round(completion_percentage, 2),
                    'started_learning': learning_graph.started_learning,
                    'current_step': learning_graph.current_step,
                    'created_at': roadmap.created_at,
                    'last_updated': roadmap.updated_at
                }
                
            except (RoadMap.DoesNotExist, UserLearningGraphEachRoadMap.DoesNotExist):
                return None
                
        except Conversation.DoesNotExist:
            raise ValueError(f"Conversation with ID {conversation_id} not found")
        except Exception as e:
            self.logger.error(f"Error getting roadmap analytics: {str(e)}")
            raise
    
    def get_step_analytics(self, conversation_id):
        """
        Get analytics for all steps in a roadmap.
        """
        try:
            conversation = Conversation.objects.get(conversational_id=conversation_id)
            
            try:
                roadmap = RoadMap.objects.get(conversation=conversation)
                steps = RoadMapEachStep.objects.filter(conversation=conversation, road_map=roadmap)
                
                step_analytics = []
                for step in steps:
                    # Get user responses count
                    user_responses_count = len(step.user_responses) if step.user_responses else 0
                    
                    # Get difficulty rating as string
                    difficulty_rating = None
                    if step.difficulty_rating:
                        difficulty_map = {1: 'Easy', 2: 'Medium', 3: 'Hard'}
                        difficulty_rating = difficulty_map.get(step.difficulty_rating, 'Unknown')
                    
                    step_analytics.append({
                        'step_id': step.id,
                        'step_number': step.step_number,
                        'title': step.title,
                        'completed': step.completed,
                        'completed_at': step.completed_at,
                        'understanding_confirmed': step.understanding_confirmed,
                        'time_spent_minutes': step.time_spent_minutes,
                        'difficulty_rating': difficulty_rating,
                        'user_responses_count': user_responses_count
                    })
                
                return step_analytics
                
            except RoadMap.DoesNotExist:
                return []
                
        except Conversation.DoesNotExist:
            raise ValueError(f"Conversation with ID {conversation_id} not found")
        except Exception as e:
            self.logger.error(f"Error getting step analytics: {str(e)}")
            raise
    
    def get_overall_learning_progress(self):
        """
        Get overall learning progress across all conversations and roadmaps.
        """
        try:
            # Basic counts
            total_conversations = Conversation.objects.count()
            total_roadmaps = RoadMap.objects.count()
            completed_roadmaps = RoadMap.objects.filter(road_map_finalization=True).count()
            
            # Steps analytics
            total_steps = RoadMapEachStep.objects.count()
            completed_steps = RoadMapEachStep.objects.filter(completed=True).count()
            average_completion_rate = (completed_steps / total_steps * 100) if total_steps > 0 else 0
            
            # Time analytics
            total_learning_time = RoadMapEachStep.objects.aggregate(
                total_time=Sum('time_spent_minutes')
            )['total_time'] or 0
            
            # Learning streak (conversations in last 7 days)
            seven_days_ago = timezone.now() - timedelta(days=7)
            recent_conversations = Conversation.objects.filter(
                created_at__gte=seven_days_ago
            ).count()
            
            # Favorite topics (most common levels)
            favorite_topics = list(RoadMap.objects.values('level').annotate(
                count=Count('id')
            ).order_by('-count')[:5])
            
            # Difficulty distribution
            difficulty_distribution = {
                'Easy': RoadMapEachStep.objects.filter(difficulty_rating=1).count(),
                'Medium': RoadMapEachStep.objects.filter(difficulty_rating=2).count(),
                'Hard': RoadMapEachStep.objects.filter(difficulty_rating=3).count(),
                'Unrated': RoadMapEachStep.objects.filter(difficulty_rating__isnull=True).count()
            }
            
            return {
                'total_conversations': total_conversations,
                'total_roadmaps': total_roadmaps,
                'completed_roadmaps': completed_roadmaps,
                'total_steps_completed': completed_steps,
                'average_completion_rate': round(average_completion_rate, 2),
                'total_learning_time_minutes': total_learning_time,
                'learning_streak_days': min(recent_conversations, 7),
                'favorite_topics': [topic['level'] for topic in favorite_topics],
                'difficulty_distribution': difficulty_distribution
            }
            
        except Exception as e:
            self.logger.error(f"Error getting overall learning progress: {str(e)}")
            raise
    
    def get_filtered_conversations(self, filters=None):
        """
        Get filtered conversations based on criteria.
        """
        try:
            queryset = Conversation.objects.all()
            
            if filters:
                if filters.get('start_date'):
                    queryset = queryset.filter(created_at__date__gte=filters['start_date'])
                
                if filters.get('end_date'):
                    queryset = queryset.filter(created_at__date__lte=filters['end_date'])
                
                if filters.get('level'):
                    queryset = queryset.filter(roadmap__level=filters['level'])
                
                if filters.get('completed_only'):
                    queryset = queryset.filter(roadmap__road_map_finalization=True)
            
            # Get analytics for each conversation
            conversations_analytics = []
            for conversation in queryset:
                try:
                    conv_analytics = self.get_conversation_analytics(conversation.conversational_id)
                    roadmap_analytics = self.get_roadmap_analytics(conversation.conversational_id)
                    
                    conversations_analytics.append({
                        'conversation': conv_analytics,
                        'roadmap': roadmap_analytics
                    })
                except Exception as e:
                    self.logger.warning(f"Could not get analytics for conversation {conversation.conversational_id}: {str(e)}")
                    continue
            
            return conversations_analytics
            
        except Exception as e:
            self.logger.error(f"Error getting filtered conversations: {str(e)}")
            raise
    
    def get_learning_trends(self, days=30):
        """
        Get learning trends over a specified number of days.
        """
        try:
            end_date = timezone.now()
            start_date = end_date - timedelta(days=days)
            
            # Daily conversation counts
            daily_conversations = Conversation.objects.filter(
                created_at__range=(start_date, end_date)
            ).annotate(
                date=TruncDate('created_at')
            ).values('date').annotate(
                count=Count('id')
            ).order_by('date')
            
            # Daily completed steps
            daily_completed_steps = RoadMapEachStep.objects.filter(
                completed_at__range=(start_date, end_date)
            ).annotate(
                date=TruncDate('completed_at')
            ).values('date').annotate(
                count=Count('id')
            ).order_by('date')
            
            # Daily learning time
            daily_learning_time = RoadMapEachStep.objects.filter(
                updated_at__range=(start_date, end_date)
            ).annotate(
                date=TruncDate('updated_at')
            ).values('date').annotate(
                total_time=Sum('time_spent_minutes')
            ).order_by('date')
            
            return {
                'daily_conversations': list(daily_conversations),
                'daily_completed_steps': list(daily_completed_steps),
                'daily_learning_time': list(daily_learning_time),
                'period_days': days
            }
            
        except Exception as e:
            self.logger.error(f"Error getting learning trends: {str(e)}")
            raise
