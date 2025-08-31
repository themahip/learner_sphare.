from django.urls import path
from agent.views import (
    ChatMessageView, ConversationCreateView, ConversationAnalyticsView,
    RoadMapAnalyticsView, StepAnalyticsView, OverallLearningProgressView,
    FilteredConversationsView, LearningTrendsView
)

urlpatterns = [
    path("chat/", ChatMessageView.as_view(), name="chat_message"),
    path("conversation/", ConversationCreateView.as_view(), name="conversation_create"),
    
    # Learning Analytics Endpoints
    path("analytics/conversation/<uuid:conversation_id>/", ConversationAnalyticsView.as_view(), name="conversation_analytics"),
    path("analytics/roadmap/<uuid:conversation_id>/", RoadMapAnalyticsView.as_view(), name="roadmap_analytics"),
    path("analytics/steps/<uuid:conversation_id>/", StepAnalyticsView.as_view(), name="step_analytics"),
    path("analytics/overall-progress/", OverallLearningProgressView.as_view(), name="overall_learning_progress"),
    path("analytics/filtered-conversations/", FilteredConversationsView.as_view(), name="filtered_conversations"),
    path("analytics/learning-trends/", LearningTrendsView.as_view(), name="learning_trends"),
]
