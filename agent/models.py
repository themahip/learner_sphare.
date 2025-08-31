from django.db import models
import uuid


# Create your models here.
class Conversation(models.Model):
    conversational_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True, null=True, help_text="Store conversation metadata including message history")

    def __str__(self):
        return str(self.conversational_id)

class RoadMap(models.Model):
    id = models.AutoField(primary_key=True)
    conversation = models.OneToOneField(Conversation, on_delete=models.CASCADE, related_name='roadmap')
    total_time = models.CharField(max_length=100)
    road_map_finalization = models.BooleanField(default=False)
    level = models.CharField(max_length=100)
    learning_url = models.CharField(max_length=255)
    your_ability_after_course = models.TextField()
    table_of_content = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"RoadMap {self.level}"

class UserLearningGraphEachRoadMap(models.Model):
    id = models.AutoField(primary_key=True)
    conversation = models.OneToOneField(Conversation, on_delete=models.CASCADE, related_name='learning_graph_conversation')
    road_map = models.OneToOneField(RoadMap, on_delete=models.CASCADE, related_name='learning_graph_roadmap')
    started_learning = models.BooleanField(default=False)
    current_step = models.IntegerField(default=0)
    completed_list = models.JSONField(default=list, blank=True)
    summarization_of_learned_content = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Learning Graph for {self.road_map.level}"

class UserLearningGraphAllRoadMaps(models.Model):
    id = models.AutoField(primary_key=True)
    total_roadmaps_completed = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Total Roadmaps: {self.total_roadmaps_completed}"

class RoadMapEachStep(models.Model):
    id = models.AutoField(primary_key=True)
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='roadmap_steps')
    road_map = models.ForeignKey(RoadMap, on_delete=models.CASCADE, related_name='roadmap_steps')
    step_number = models.IntegerField()
    title = models.CharField(max_length=255)
    description = models.TextField()
    content = models.TextField(blank=True, null=True)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    understanding_confirmed = models.BooleanField(default=False)
    user_responses = models.JSONField(default=list, blank=True)
    time_spent_minutes = models.IntegerField(default=0)
    difficulty_rating = models.IntegerField(choices=[(1, 'Easy'), (2, 'Medium'), (3, 'Hard')], null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['conversation', 'road_map', 'step_number']
        ordering = ['step_number']

    def __str__(self):
        return f"Step {self.step_number}: {self.title}"

class StepCompletion(models.Model):
    id = models.AutoField(primary_key=True)
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='step_completions')
    step = models.ForeignKey(RoadMapEachStep, on_delete=models.CASCADE, related_name='completions')
    completed_at = models.DateTimeField(auto_now_add=True)
    understanding_score = models.IntegerField(choices=[(1, 'Poor'), (2, 'Fair'), (3, 'Good'), (4, 'Excellent')])
    user_feedback = models.TextField(blank=True, null=True)
    time_taken_minutes = models.IntegerField()
    
    def __str__(self):
        return f"Step {self.step.step_number} completed at {self.completed_at}"
