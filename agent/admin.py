from django.contrib import admin
from agent.models import (
    Conversation,
    RoadMap,
    UserLearningGraphEachRoadMap,
    UserLearningGraphAllRoadMaps,
    RoadMapEachStep,
    StepCompletion
)

# Register your models here.
@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['conversational_id', 'created_at']
    search_fields = ['conversational_id']
    readonly_fields = ['conversational_id', 'created_at']

@admin.register(RoadMap)
class RoadMapAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'level', 'road_map_finalization', 'created_at']
    list_filter = ['road_map_finalization', 'level', 'created_at']
    search_fields = ['conversation__conversational_id', 'level']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(UserLearningGraphEachRoadMap)
class UserLearningGraphEachRoadMapAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'road_map', 'started_learning', 'current_step', 'created_at']
    list_filter = ['started_learning', 'created_at']
    search_fields = ['conversation__conversational_id', 'road_map__level']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(UserLearningGraphAllRoadMaps)
class UserLearningGraphAllRoadMapsAdmin(admin.ModelAdmin):
    list_display = ['id', 'total_roadmaps_completed', 'created_at']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(RoadMapEachStep)
class RoadMapEachStepAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'road_map', 'step_number', 'title', 'completed', 'created_at']
    list_filter = ['completed', 'understanding_confirmed', 'difficulty_rating', 'created_at']
    search_fields = ['title', 'description', 'conversation__conversational_id']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['conversation', 'road_map', 'step_number']

@admin.register(StepCompletion)
class StepCompletionAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'step', 'understanding_score', 'time_taken_minutes', 'completed_at']
    list_filter = ['understanding_score', 'completed_at']
    search_fields = ['conversation__conversational_id', 'step__title']
    readonly_fields = ['completed_at']
