import uuid
import logging
from datetime import datetime, date

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drf_yasg.utils import swagger_auto_schema

from agent.serializers import (
    ChatMessageSerializer, ConversationAnalyticsSerializer, 
    RoadMapAnalyticsSerializer, StepAnalyticsSerializer,
    LearningProgressSerializer, ConversationFilterSerializer,
    AnalyticsResponseSerializer
)
from agent.models import Conversation
from agent.services.chatbot_service import ChatBotService
from agent.services.learning_analytics_service import LearningAnalyticsService

logger = logging.getLogger(__name__) 

class ChatMessageView(APIView):
    """
    API view to handle chat messages.
    """

    @swagger_auto_schema(
        request_body=ChatMessageSerializer,
        responses={200: "Chatbot response returned successfully"},
    )
    def post(self, request, *args, **kwargs):
        """
        Handle POST requests to process chat messages.
        """
        serializer = ChatMessageSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)

        user_query = serializer.validated_data["user_query"]
        conversation_id = serializer.validated_data["conversation_id"]
        try:
            chatbot_service = ChatBotService()
            response = chatbot_service.chatbot_service(
                user_query=user_query,
                conversation_id=str(conversation_id),
            )
            return Response(response, status=200)
        except Exception as e:
            logger.error(f"Error in ChatMessageView: {str(e)}", exc_info=True)
            return Response({"error": str(e)}, status=500)


class ConversationCreateView(APIView):
    """
    API view to create a new conversation.
    """

    def get(self, request, *args, **kwargs):
        """
        Handle GET requests to create a new conversation.
        """
        try:

            # Generate UUID
            conversation_id = str(uuid.uuid4())

            #save the conversation to the database
            Conversation.objects.create(conversational_id= conversation_id)

            return Response(
                {"conversation_id": conversation_id, "message": "Conversation created successfully"},
                status=status.HTTP_201_CREATED,
            )

        except Exception as e:
            logger.error(f"Error in ConversationCreateView: {str(e)}", exc_info=True)
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ConversationAnalyticsView(APIView):
    """
    API view to get analytics for a specific conversation.
    """
    
    def get(self, request, conversation_id, *args, **kwargs):
        """
        Get analytics for a specific conversation.
        """
        try:
            analytics_service = LearningAnalyticsService()
            analytics = analytics_service.get_conversation_analytics(conversation_id)
            
            response_data = {
                'success': True,
                'data': analytics,
                'message': 'Conversation analytics retrieved successfully',
                'timestamp': datetime.now()
            }
            
            return Response(response_data, status=200)
            
        except ValueError as e:
            return Response({
                'success': False,
                'data': {},
                'message': str(e),
                'timestamp': datetime.now()
            }, status=404)
        except Exception as e:
            logger.error(f"Error in ConversationAnalyticsView: {str(e)}", exc_info=True)
            return Response({
                'success': False,
                'data': {},
                'message': f"Error retrieving conversation analytics: {str(e)}",
                'timestamp': datetime.now()
            }, status=500)


class RoadMapAnalyticsView(APIView):
    """
    API view to get analytics for a specific roadmap.
    """
    
    def get(self, request, conversation_id, *args, **kwargs):
        """
        Get analytics for a specific roadmap.
        """
        try:
            analytics_service = LearningAnalyticsService()
            analytics = analytics_service.get_roadmap_analytics(conversation_id)
            
            if analytics is None:
                return Response({
                    'success': False,
                    'data': {},
                    'message': 'No roadmap found for this conversation',
                    'timestamp': datetime.now()
                }, status=404)
            
            response_data = {
                'success': True,
                'data': analytics,
                'message': 'Roadmap analytics retrieved successfully',
                'timestamp': datetime.now()
            }
            
            return Response(response_data, status=200)
            
        except ValueError as e:
            return Response({
                'success': False,
                'data': {},
                'message': str(e),
                'timestamp': datetime.now()
            }, status=404)
        except Exception as e:
            logger.error(f"Error in RoadMapAnalyticsView: {str(e)}", exc_info=True)
            return Response({
                'success': False,
                'data': {},
                'message': f"Error retrieving roadmap analytics: {str(e)}",
                'timestamp': datetime.now()
            }, status=500)


class StepAnalyticsView(APIView):
    """
    API view to get analytics for all steps in a roadmap.
    """
    
    def get(self, request, conversation_id, *args, **kwargs):
        """
        Get analytics for all steps in a roadmap.
        """
        try:
            analytics_service = LearningAnalyticsService()
            analytics = analytics_service.get_step_analytics(conversation_id)
            
            response_data = {
                'success': True,
                'data': {
                    'steps': analytics,
                    'total_steps': len(analytics),
                    'conversation_id': conversation_id
                },
                'message': 'Step analytics retrieved successfully',
                'timestamp': datetime.now()
            }
            
            return Response(response_data, status=200)
            
        except ValueError as e:
            return Response({
                'success': False,
                'data': {},
                'message': str(e),
                'timestamp': datetime.now()
            }, status=404)
        except Exception as e:
            logger.error(f"Error in StepAnalyticsView: {str(e)}", exc_info=True)
            return Response({
                'success': False,
                'data': {},
                'message': f"Error retrieving step analytics: {str(e)}",
                'timestamp': datetime.now()
            }, status=500)


class OverallLearningProgressView(APIView):
    """
    API view to get overall learning progress across all conversations and roadmaps.
    """
    
    def get(self, request, *args, **kwargs):
        """
        Get overall learning progress.
        """
        try:
            analytics_service = LearningAnalyticsService()
            analytics = analytics_service.get_overall_learning_progress()
            
            response_data = {
                'success': True,
                'data': analytics,
                'message': 'Overall learning progress retrieved successfully',
                'timestamp': datetime.now()
            }
            
            return Response(response_data, status=200)
            
        except Exception as e:
            logger.error(f"Error in OverallLearningProgressView: {str(e)}", exc_info=True)
            return Response({
                'success': False,
                'data': {},
                'message': f"Error retrieving overall learning progress: {str(e)}",
                'timestamp': datetime.now()
            }, status=500)


class FilteredConversationsView(APIView):
    """
    API view to get filtered conversations with analytics.
    """
    
    def get(self, request, *args, **kwargs):
        """
        Get filtered conversations with analytics.
        """
        try:
            # Parse query parameters
            filters = {}
            
            if request.query_params.get('start_date'):
                try:
                    filters['start_date'] = date.fromisoformat(request.query_params['start_date'])
                except ValueError:
                    return Response({
                        'success': False,
                        'data': {},
                        'message': 'Invalid start_date format. Use YYYY-MM-DD',
                        'timestamp': datetime.now()
                    }, status=400)
            
            if request.query_params.get('end_date'):
                try:
                    filters['end_date'] = date.fromisoformat(request.query_params['end_date'])
                except ValueError:
                    return Response({
                        'success': False,
                        'data': {},
                        'message': 'Invalid end_date format. Use YYYY-MM-DD',
                        'timestamp': datetime.now()
                    }, status=400)
            
            if request.query_params.get('level'):
                filters['level'] = request.query_params['level']
            
            if request.query_params.get('completed_only'):
                filters['completed_only'] = request.query_params['completed_only'].lower() == 'true'
            
            analytics_service = LearningAnalyticsService()
            analytics = analytics_service.get_filtered_conversations(filters)
            
            response_data = {
                'success': True,
                'data': {
                    'conversations': analytics,
                    'total_count': len(analytics),
                    'filters_applied': filters
                },
                'message': 'Filtered conversations analytics retrieved successfully',
                'timestamp': datetime.now()
            }
            
            return Response(response_data, status=200)
            
        except Exception as e:
            logger.error(f"Error in FilteredConversationsView: {str(e)}", exc_info=True)
            return Response({
                'success': False,
                'data': {},
                'message': f"Error retrieving filtered conversations: {str(e)}",
                'timestamp': datetime.now()
            }, status=500)


class LearningTrendsView(APIView):
    """
    API view to get learning trends over time.
    """
    
    def get(self, request, *args, **kwargs):
        """
        Get learning trends over a specified number of days.
        """
        try:
            # Parse days parameter
            days = 30  # default
            if request.query_params.get('days'):
                try:
                    days = int(request.query_params['days'])
                    if days <= 0 or days > 365:
                        return Response({
                            'success': False,
                            'data': {},
                            'message': 'Days must be between 1 and 365',
                            'timestamp': datetime.now()
                        }, status=400)
                except ValueError:
                    return Response({
                        'success': False,
                        'data': {},
                        'message': 'Invalid days parameter. Must be a number',
                        'timestamp': datetime.now()
                    }, status=400)
            
            analytics_service = LearningAnalyticsService()
            analytics = analytics_service.get_learning_trends(days)
            
            response_data = {
                'success': True,
                'data': analytics,
                'message': f'Learning trends for the last {days} days retrieved successfully',
                'timestamp': datetime.now()
            }
            
            return Response(response_data, status=200)
            
        except Exception as e:
            logger.error(f"Error in LearningTrendsView: {str(e)}", exc_info=True)
            return Response({
                'success': False,
                'data': {},
                'message': f"Error retrieving learning trends: {str(e)}",
                'timestamp': datetime.now()
            }, status=500)