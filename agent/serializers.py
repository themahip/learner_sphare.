from rest_framework import serializers


class ChatMessageSerializer(serializers.Serializer):
    user_query = serializers.CharField(
        help_text="The user's input message to the chatbot.",
        required=True,
    )
    conversation_id = serializers.UUIDField(
        help_text="Unique ID to track conversation context.",
        required=True,
    )


class ConversationAnalyticsSerializer(serializers.Serializer):
    conversation_id = serializers.UUIDField()
    total_messages = serializers.IntegerField()
    user_messages = serializers.IntegerField()
    ai_messages = serializers.IntegerField()
    conversation_duration_minutes = serializers.IntegerField()
    created_at = serializers.DateTimeField()
    last_activity = serializers.DateTimeField()
    message_history = serializers.ListField()


class RoadMapAnalyticsSerializer(serializers.Serializer):
    roadmap_id = serializers.IntegerField()
    level = serializers.CharField()
    total_time = serializers.CharField()
    total_steps = serializers.IntegerField()
    completed_steps = serializers.IntegerField()
    completion_percentage = serializers.FloatField()
    started_learning = serializers.BooleanField()
    current_step = serializers.IntegerField()
    created_at = serializers.DateTimeField()
    last_updated = serializers.DateTimeField()


class StepAnalyticsSerializer(serializers.Serializer):
    step_id = serializers.IntegerField()
    step_number = serializers.IntegerField()
    title = serializers.CharField()
    completed = serializers.BooleanField()
    completed_at = serializers.DateTimeField(allow_null=True)
    understanding_confirmed = serializers.BooleanField()
    time_spent_minutes = serializers.IntegerField()
    difficulty_rating = serializers.CharField(allow_null=True)
    user_responses_count = serializers.IntegerField()


class LearningProgressSerializer(serializers.Serializer):
    total_conversations = serializers.IntegerField()
    total_roadmaps = serializers.IntegerField()
    completed_roadmaps = serializers.IntegerField()
    total_steps_completed = serializers.IntegerField()
    average_completion_rate = serializers.FloatField()
    total_learning_time_minutes = serializers.IntegerField()
    learning_streak_days = serializers.IntegerField()
    favorite_topics = serializers.ListField()
    difficulty_distribution = serializers.DictField()


class ConversationFilterSerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False, help_text="Filter conversations from this date")
    end_date = serializers.DateField(required=False, help_text="Filter conversations until this date")
    level = serializers.CharField(required=False, help_text="Filter by learning level (Beginner, Intermediate, Advanced)")
    completed_only = serializers.BooleanField(required=False, help_text="Show only completed roadmaps")


class AnalyticsResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    data = serializers.DictField()
    message = serializers.CharField()
    timestamp = serializers.DateTimeField()

