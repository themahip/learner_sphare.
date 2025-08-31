# Testing Guide for Learning Platform API

This guide provides examples for testing all the workflows in the learning platform using Postman.

## Base URL
```
http://127.0.0.1:8000/api
```

## Prerequisites
1. Make sure Django server is running on port 8000
2. Ensure you have Postman installed
3. The database should be properly migrated
4. **NEW**: Message history persistence is now enabled - conversations will maintain chat history

---

## Complete API Reference

### 1. Chat Message API
**Endpoint**: `POST /api/chat/`
**Purpose**: Process chat messages and generate responses

**Request**:
```json
{
    "user_query": "I want to learn Django web development",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response** (200):
```json
{
    "intent": "roadmap_generation",
    "ai_message": "I'll create a comprehensive Django learning roadmap for you! Here's what you'll learn:\n\n**Total Time**: 8-10 weeks\n**Level**: Intermediate\n**Your Ability After Course**: Build full-featured web applications with Django including user authentication, database management, REST APIs, and deployment to production servers.\n\n**Learning Roadmap**:\n1. Django Environment Setup and Project Creation\n2. Models and Database Design\n3. Views and URL Routing\n4. Templates and Frontend Integration\n5. User Authentication and Authorization\n6. Forms and Data Validation\n7. Admin Interface and Management\n8. REST APIs with Django REST Framework\n9. Testing and Quality Assurance\n10. Deployment and Production Setup\n\n**Learning URL**: https://docs.djangoproject.com/en/stable/intro/tutorial01/\n\nWould you like me to finalize this roadmap and start the learning process?",
    "message_history": [
        {
            "content": "I want to learn Django web development",
            "message_type": "user",
            "timestamp": "2024-01-01T12:00:00Z"
        },
        {
            "content": "I'll create a comprehensive Django learning roadmap for you! Here's what you'll learn:\n\n**Total Time**: 8-10 weeks\n**Level**: Intermediate\n**Your Ability After Course**: Build full-featured web applications with Django including user authentication, database management, REST APIs, and deployment to production servers.\n\n**Learning Roadmap**:\n1. Django Environment Setup and Project Creation\n2. Models and Database Design\n3. Views and URL Routing\n4. Templates and Frontend Integration\n5. User Authentication and Authorization\n6. Forms and Data Validation\n7. Admin Interface and Management\n8. REST APIs with Django REST Framework\n9. Testing and Quality Assurance\n10. Deployment and Production Setup\n\n**Learning URL**: https://docs.djangoproject.com/en/stable/intro/tutorial01/\n\nWould you like me to finalize this roadmap and start the learning process?",
            "message_type": "ai",
            "timestamp": "2024-01-01T12:00:01Z"
        }
    ],
    "current_reading_step": 0,
    "roadmap": {
        "RoadMap_id": 1,
        "total_time": "8-10 weeks",
        "level": "Intermediate",
        "RoadMap_finalization": false,
        "learning_url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/",
        "your_ability_after_course": "Build full-featured web applications with Django including user authentication, database management, REST APIs, and deployment to production servers.",
        "table_of_content": [...]
    }
}
```

**Error Response** (400):
```json
{
    "user_query": ["This field is required."],
    "conversation_id": ["This field is required."]
}
```

**Error Response** (500):
```json
{
    "error": "Internal server error message"
}
```

### 2. Create Conversation API
**Endpoint**: `GET /api/conversation/`
**Purpose**: Create a new conversation and get conversation ID

**Request**: No body required

**Response** (201):
```json
{
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
    "message": "Conversation created successfully"
}
```

**Error Response** (400):
```json
{
    "error": "Error message"
}
```

### 3. Conversation Analytics API
**Endpoint**: `GET /api/analytics/conversation/{conversation_id}/`
**Purpose**: Get analytics for a specific conversation

**Request**: No body required, conversation_id in URL

**Response** (200):
```json
{
    "success": true,
    "data": {
        "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
        "total_messages": 15,
        "user_messages": 8,
        "ai_messages": 7,
        "conversation_duration": "00:45:30",
        "created_at": "2024-01-01T12:00:00Z",
        "last_activity": "2024-01-01T12:45:30Z",
        "intent_distribution": {
            "roadmap_generation": 2,
            "active_learning": 10,
            "clarification": 3
        },
        "learning_progress": {
            "current_step": 3,
            "total_steps": 10,
            "completion_percentage": 30
        }
    },
    "message": "Conversation analytics retrieved successfully",
    "timestamp": "2024-01-01T12:45:30Z"
}
```

**Error Response** (404):
```json
{
    "success": false,
    "data": {},
    "message": "Conversation not found",
    "timestamp": "2024-01-01T12:45:30Z"
}
```

**Error Response** (500):
```json
{
    "success": false,
    "data": {},
    "message": "Error retrieving conversation analytics: Database connection error",
    "timestamp": "2024-01-01T12:45:30Z"
}
```

### 4. Roadmap Analytics API
**Endpoint**: `GET /api/analytics/roadmap/{conversation_id}/`
**Purpose**: Get analytics for a specific roadmap

**Request**: No body required, conversation_id in URL

**Response** (200):
```json
{
    "success": true,
    "data": {
        "roadmap_id": 1,
        "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
        "total_steps": 10,
        "completed_steps": 3,
        "current_step": 4,
        "completion_percentage": 30,
        "total_time": "8-10 weeks",
        "level": "Intermediate",
        "learning_url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/",
        "your_ability_after_course": "Build full-featured web applications with Django including user authentication, database management, REST APIs, and deployment to production servers.",
        "step_details": [
            {
                "step_number": 1,
                "title": "Django Environment Setup and Project Creation",
                "status": "completed",
                "completion_date": "2024-01-01T12:30:00Z",
                "time_spent": "00:30:00"
            },
            {
                "step_number": 2,
                "title": "Models and Database Design",
                "status": "completed",
                "completion_date": "2024-01-01T12:45:00Z",
                "time_spent": "00:15:00"
            },
            {
                "step_number": 3,
                "title": "Views and URL Routing",
                "status": "completed",
                "completion_date": "2024-01-01T13:00:00Z",
                "time_spent": "00:15:00"
            },
            {
                "step_number": 4,
                "title": "Templates and Frontend Integration",
                "status": "in_progress",
                "completion_date": null,
                "time_spent": "00:00:00"
            }
        ]
    },
    "message": "Roadmap analytics retrieved successfully",
    "timestamp": "2024-01-01T13:00:00Z"
}
```

**Error Response** (404):
```json
{
    "success": false,
    "data": {},
    "message": "No roadmap found for this conversation",
    "timestamp": "2024-01-01T13:00:00Z"
}
```

### 5. Step Analytics API
**Endpoint**: `GET /api/analytics/steps/{conversation_id}/`
**Purpose**: Get analytics for all steps in a roadmap

**Request**: No body required, conversation_id in URL

**Response** (200):
```json
{
    "success": true,
    "data": {
        "steps": [
            {
                "step_number": 1,
                "title": "Django Environment Setup and Project Creation",
                "status": "completed",
                "completion_date": "2024-01-01T12:30:00Z",
                "time_spent": "00:30:00",
                "difficulty_rating": 2,
                "user_satisfaction": 4,
                "attempts": 1
            },
            {
                "step_number": 2,
                "title": "Models and Database Design",
                "status": "completed",
                "completion_date": "2024-01-01T12:45:00Z",
                "time_spent": "00:15:00",
                "difficulty_rating": 3,
                "user_satisfaction": 4,
                "attempts": 1
            },
            {
                "step_number": 3,
                "title": "Views and URL Routing",
                "status": "completed",
                "completion_date": "2024-01-01T13:00:00Z",
                "time_spent": "00:15:00",
                "difficulty_rating": 2,
                "user_satisfaction": 5,
                "attempts": 1
            },
            {
                "step_number": 4,
                "title": "Templates and Frontend Integration",
                "status": "in_progress",
                "completion_date": null,
                "time_spent": "00:00:00",
                "difficulty_rating": null,
                "user_satisfaction": null,
                "attempts": 0
            }
        ],
        "total_steps": 10,
        "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
    },
    "message": "Step analytics retrieved successfully",
    "timestamp": "2024-01-01T13:00:00Z"
}
```

### 6. Overall Learning Progress API
**Endpoint**: `GET /api/analytics/overall-progress/`
**Purpose**: Get overall learning progress across all conversations and roadmaps

**Request**: No body required

**Response** (200):
```json
{
    "success": true,
    "data": {
        "total_conversations": 25,
        "total_roadmaps": 20,
        "active_conversations": 8,
        "completed_roadmaps": 12,
        "average_completion_rate": 75.5,
        "total_learning_time": "45:30:00",
        "average_conversation_duration": "01:49:12",
        "popular_topics": [
            {
                "topic": "Django Web Development",
                "count": 8,
                "completion_rate": 87.5
            },
            {
                "topic": "Python Programming",
                "count": 6,
                "completion_rate": 83.3
            },
            {
                "topic": "Machine Learning",
                "count": 4,
                "completion_rate": 75.0
            }
        ],
        "learning_trends": {
            "daily_active_users": 15,
            "weekly_completions": 8,
            "monthly_growth": 25.5
        },
        "user_engagement": {
            "high_engagement": 12,
            "medium_engagement": 8,
            "low_engagement": 5
        }
    },
    "message": "Overall learning progress retrieved successfully",
    "timestamp": "2024-01-01T13:00:00Z"
}
```

### 7. Filtered Conversations API
**Endpoint**: `GET /api/analytics/filtered-conversations/`
**Purpose**: Get filtered conversations with analytics

**Query Parameters**:
- `start_date`: YYYY-MM-DD format
- `end_date`: YYYY-MM-DD format
- `level`: Beginner, Intermediate, Advanced
- `completed_only`: true/false

**Request Examples**:
```
GET /api/analytics/filtered-conversations/?start_date=2024-01-01&end_date=2024-01-31&level=Intermediate&completed_only=true
```

**Response** (200):
```json
{
    "success": true,
    "data": {
        "conversations": [
            {
                "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
                "created_at": "2024-01-01T12:00:00Z",
                "last_activity": "2024-01-01T13:00:00Z",
                "level": "Intermediate",
                "topic": "Django Web Development",
                "completion_status": "in_progress",
                "completion_percentage": 30,
                "total_messages": 15,
                "learning_time": "01:00:00"
            },
            {
                "conversation_id": "660e8400-e29b-41d4-a716-446655440001",
                "created_at": "2024-01-02T10:00:00Z",
                "last_activity": "2024-01-02T11:30:00Z",
                "level": "Intermediate",
                "topic": "Python Programming",
                "completion_status": "completed",
                "completion_percentage": 100,
                "total_messages": 25,
                "learning_time": "01:30:00"
            }
        ],
        "total_count": 2,
        "filters_applied": {
            "start_date": "2024-01-01",
            "end_date": "2024-01-31",
            "level": "Intermediate",
            "completed_only": true
        }
    },
    "message": "Filtered conversations analytics retrieved successfully",
    "timestamp": "2024-01-01T13:00:00Z"
}
```

**Error Response** (400):
```json
{
    "success": false,
    "data": {},
    "message": "Invalid start_date format. Use YYYY-MM-DD",
    "timestamp": "2024-01-01T13:00:00Z"
}
```

### 8. Learning Trends API
**Endpoint**: `GET /api/analytics/learning-trends/`
**Purpose**: Get learning trends over a specified number of days

**Query Parameters**:
- `days`: Number of days (1-365, default: 30)

**Request Examples**:
```
GET /api/analytics/learning-trends/?days=7
```

**Response** (200):
```json
{
    "success": true,
    "data": {
        "trend_period": "7 days",
        "start_date": "2024-01-01",
        "end_date": "2024-01-07",
        "daily_metrics": [
            {
                "date": "2024-01-01",
                "new_conversations": 5,
                "completed_steps": 12,
                "active_users": 8,
                "learning_time": "08:30:00"
            },
            {
                "date": "2024-01-02",
                "new_conversations": 3,
                "completed_steps": 8,
                "active_users": 6,
                "learning_time": "06:15:00"
            }
        ],
        "weekly_summary": {
            "total_new_conversations": 25,
            "total_completed_steps": 89,
            "average_daily_active_users": 7.5,
            "total_learning_time": "45:30:00",
            "growth_rate": 15.5
        },
        "trend_analysis": {
            "conversation_growth": "increasing",
            "completion_rate": "stable",
            "user_engagement": "improving",
            "popular_topics": ["Django", "Python", "Machine Learning"]
        }
    },
    "message": "Learning trends for the last 7 days retrieved successfully",
    "timestamp": "2024-01-01T13:00:00Z"
}
```

**Error Response** (400):
```json
{
    "success": false,
    "data": {},
    "message": "Days must be between 1 and 365",
    "timestamp": "2024-01-01T13:00:00Z"
}
```

---

## Recent Updates (Message History Persistence)

### What's Fixed
- ✅ **Message History Storage**: All conversations now persist message history in the database
- ✅ **State Consistency**: AI messages are properly formatted as AIMessage objects
- ✅ **Database Persistence**: Message history is stored in conversation metadata
- ✅ **Cross-Session Memory**: Chat history is maintained between different API calls
- ✅ **Proper Error Handling**: Error messages are also stored in conversation history

### New Response Format
All chat responses now include a `message_history` field:
```json
{
    "intent": "active_learning",
    "ai_message": "AI response content",
    "message_history": [
        {
            "content": "User message",
            "message_type": "user",
            "timestamp": "2024-01-01T12:00:00Z"
        },
        {
            "content": "AI response",
            "message_type": "ai", 
            "timestamp": "2024-01-01T12:00:01Z"
        }
    ],
    "current_reading_step": 1,
    "roadmap": {...}
}
```

---

## Complete Workflow Testing

### Workflow 1: Create a New Conversation
**Endpoint**: `GET /api/conversation/`
**Purpose**: Create a new conversation and get conversation ID

**Postman Setup**:
1. Create a new request
2. Set method to GET
3. Enter URL: `http://127.0.0.1:8000/api/conversation/`
4. Send request
5. **Save the `conversation_id` from the response** - you'll need it for other requests

**Expected Response**:
```json
{
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
    "message": "Conversation created successfully"
}
```

### Workflow 2: Generate Learning Roadmap
**Endpoint**: `POST /api/chat/`
**Purpose**: Generate initial learning roadmap

**Request Body**:
```json
{
    "user_query": "I want to learn Django web development",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Expected Response**: See Chat Message API response above

### Workflow 3: Modify Roadmap
**Endpoint**: `POST /api/chat/`
**Purpose**: Modify existing roadmap based on user feedback

**Request Body**:
```json
{
    "user_query": "Can you make this roadmap more focused on APIs and remove frontend parts?",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Workflow 4: Start Active Learning
**Endpoint**: `POST /api/chat/`
**Purpose**: Begin active learning process

**Request Body**:
```json
{
    "user_query": "Yes, let's start learning! I'm ready to begin with Django Environment Setup.",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Workflow 5: Continue Learning - Answer Questions
**Endpoint**: `POST /api/chat/`
**Purpose**: Continue learning by answering AI questions

**Request Body**:
```json
{
    "user_query": "Virtual environments are important because they isolate project dependencies and prevent conflicts between different projects. They also make it easier to manage package versions for each project.",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Workflow 6: Complete a Learning Step
**Endpoint**: `POST /api/chat/`
**Purpose**: Complete current learning step

**Request Body**:
```json
{
    "user_query": "I would create separate virtual environments for each project. For Project A, I'd create django_env_A and install Django 3.2. For Project B, I'd create django_env_B and install Django 4.2. When working on Project A, I'd activate django_env_A, and when working on Project B, I'd activate django_env_B. This way, each project has its own isolated dependencies.",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Workflow 7: Ask for Clarification During Learning
**Endpoint**: `POST /api/chat/`
**Purpose**: Get clarification on concepts

**Request Body**:
```json
{
    "user_query": "I'm ready for Step 2, but can you explain what ORM means first?",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Workflow 8: Test Message History Persistence
**Endpoint**: `POST /api/chat/`
**Purpose**: Verify message history is properly maintained

**Request Body**:
```json
{
    "user_query": "Can you remind me what we discussed earlier?",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

---

## Analytics Testing Workflows

### Test Conversation Analytics
**Endpoint**: `GET /api/analytics/conversation/{conversation_id}/`
**Purpose**: Get detailed analytics for a specific conversation

### Test Roadmap Analytics
**Endpoint**: `GET /api/analytics/roadmap/{conversation_id}/`
**Purpose**: Get analytics for a specific roadmap

### Test Step Analytics
**Endpoint**: `GET /api/analytics/steps/{conversation_id}/`
**Purpose**: Get analytics for all steps in a roadmap

### Test Overall Learning Progress
**Endpoint**: `GET /api/analytics/overall-progress/`
**Purpose**: Get system-wide learning progress

### Test Filtered Conversations
**Endpoint**: `GET /api/analytics/filtered-conversations/?start_date=2024-01-01&end_date=2024-01-31&level=Intermediate&completed_only=true`
**Purpose**: Get filtered conversations with analytics

### Test Learning Trends
**Endpoint**: `GET /api/analytics/learning-trends/?days=7`
**Purpose**: Get learning trends over specified period

---

## Postman Collection Setup

### 1. Create New Collection
- Name: "Learning Platform API"
- Description: "Complete API testing for learning platform with all endpoints"

### 2. Create Environment Variables
- `base_url`: `http://127.0.0.1:8000/api`
- `conversation_id`: (leave empty, will be set by first request)

### 3. Set Up All Requests

#### Core Learning Workflows
1. **Create Conversation** (GET) - `{{base_url}}/conversation/`
2. **Generate Roadmap** (POST) - `{{base_url}}/chat/`
3. **Modify Roadmap** (POST) - `{{base_url}}/chat/`
4. **Start Learning** (POST) - `{{base_url}}/chat/`
5. **Continue Learning** (POST) - `{{base_url}}/chat/`
6. **Complete Step** (POST) - `{{base_url}}/chat/`
7. **Ask Questions** (POST) - `{{base_url}}/chat/`
8. **Test Message History** (POST) - `{{base_url}}/chat/`

#### Analytics Endpoints
9. **Conversation Analytics** (GET) - `{{base_url}}/analytics/conversation/{{conversation_id}}/`
10. **Roadmap Analytics** (GET) - `{{base_url}}/analytics/roadmap/{{conversation_id}}/`
11. **Step Analytics** (GET) - `{{base_url}}/analytics/steps/{{conversation_id}}/`
12. **Overall Progress** (GET) - `{{base_url}}/analytics/overall-progress/`
13. **Filtered Conversations** (GET) - `{{base_url}}/analytics/filtered-conversations/?start_date=2024-01-01&end_date=2024-01-31&level=Intermediate&completed_only=true`
14. **Learning Trends** (GET) - `{{base_url}}/analytics/learning-trends/?days=7`

### 4. Use Tests Tab for Automation
```javascript
// For Create Conversation request
if (pm.response.code === 201) {
    const response = pm.response.json();
    pm.environment.set("conversation_id", response.conversation_id);
}

// For Chat requests, use the conversation_id variable
// In Body: {"conversation_id": "{{conversation_id}}"}

// Test message history persistence
if (pm.response.code === 200) {
    const response = pm.response.json();
    const messageHistory = response.message_history || [];
    
    // Verify message history exists
    pm.test("Message history exists", function() {
        pm.expect(messageHistory).to.be.an('array');
    });
    
    // Verify message count increases
    pm.test("Message count increases", function() {
        pm.expect(messageHistory.length).to.be.greaterThan(0);
    });
    
    // Verify message types
    pm.test("Message types are correct", function() {
        messageHistory.forEach(function(msg) {
            pm.expect(msg.message_type).to.be.oneOf(['user', 'ai']);
            pm.expect(msg.content).to.be.a('string');
            pm.expect(msg.timestamp).to.be.a('string');
        });
    });
}

// Test analytics responses
if (pm.response.code === 200) {
    const response = pm.response.json();
    
    pm.test("Response has success field", function() {
        pm.expect(response).to.have.property('success');
    });
    
    pm.test("Response has data field", function() {
        pm.expect(response).to.have.property('data');
    });
    
    pm.test("Response has message field", function() {
        pm.expect(response).to.have.property('message');
    });
    
    pm.test("Response has timestamp field", function() {
        pm.expect(response).to.have.property('timestamp');
    });
}
```

---

## Testing Scenarios Summary

### Complete Learning Flow Test
1. **Create Conversation** → Get conversation_id
2. **Generate Roadmap** → Learn Django
3. **Modify Roadmap** → Focus on APIs
4. **Start Learning** → Begin Step 1
5. **Answer Questions** → Demonstrate understanding
6. **Complete Step** → Move to next step
7. **Ask Questions** → Get clarification
8. **Test Message History** → Verify persistence

### Analytics Testing
1. **Conversation Analytics** → Verify conversation metrics
2. **Roadmap Analytics** → Verify roadmap progress
3. **Step Analytics** → Verify step completion
4. **Overall Progress** → Verify system metrics
5. **Filtered Conversations** → Verify filtering
6. **Learning Trends** → Verify trend analysis

### Message History Specific Tests
1. **Persistence Test** → Verify messages are saved to database
2. **Retrieval Test** → Verify messages can be loaded from database
3. **Cross-Session Test** → Verify history maintained between different API calls
4. **Message Count Test** → Verify message count increases correctly
5. **Timestamp Test** → Verify timestamps are preserved

### Edge Cases to Test
1. **Invalid conversation_id** → Should return error
2. **Empty user_query** → Should return validation error
3. **Non-existent conversation** → Should return 404
4. **Malformed JSON** → Should return 400
5. **Invalid date formats** → Should return 400
6. **Invalid days parameter** → Should return 400
7. **Database connection issues** → Should handle gracefully

---

## Troubleshooting

### Common Issues
1. **Port already in use**: Kill process or use different port
2. **Database connection**: Check PostgreSQL settings in .env
3. **Import errors**: Ensure all dependencies are installed
4. **Migration issues**: Run `python manage.py migrate`
5. **Message history not persisting**: Check if metadata field exists in Conversation model
6. **Analytics endpoints returning 404**: Verify conversation_id exists and has associated data

### Debug Steps
1. Check Django server logs for errors
2. Verify database migrations are applied
3. Check if models are properly registered in admin
4. Verify URL patterns are correct
5. Check conversation metadata in database
6. Verify message_history field in responses
7. Test analytics endpoints with valid conversation_id

---

## Success Criteria

✅ **All workflows execute without errors**
✅ **Database records are created correctly**
✅ **State transitions work as expected**
✅ **AI responses are coherent and helpful**
✅ **Error handling works properly**
✅ **Admin interface shows all data**
✅ **Message history persists between API calls**
✅ **Message history is stored in database**
✅ **Message history can be retrieved from database**
✅ **Message count increases with each interaction**
✅ **Timestamps are preserved correctly**
✅ **All analytics endpoints return proper data**
✅ **Filtering and query parameters work correctly**
✅ **Error responses follow consistent format**
✅ **All endpoints return proper HTTP status codes**

---

## Message History Testing Checklist

### Basic Functionality
- [ ] Messages are added to history after each interaction
- [ ] Both user and AI messages are stored
- [ ] Message types are correctly identified
- [ ] Timestamps are included and accurate

### Persistence Testing
- [ ] Message history survives server restarts
- [ ] Message history is maintained across different API calls
- [ ] Message history is stored in database metadata
- [ ] Message history can be loaded from database

### Edge Cases
- [ ] Empty messages are handled gracefully
- [ ] Very long messages don't break the system
- [ ] Special characters in messages are preserved
- [ ] Error messages are also stored in history

### Performance
- [ ] Message history doesn't significantly slow down responses
- [ ] Large conversation histories are handled efficiently
- [ ] Database queries for metadata are optimized

## Analytics Testing Checklist

### Response Format
- [ ] All analytics endpoints return consistent response structure
- [ ] Success/error responses follow standard format
- [ ] Timestamps are included in all responses
- [ ] Data field contains expected analytics information

### Data Accuracy
- [ ] Conversation analytics reflect actual conversation data
- [ ] Roadmap analytics show correct progress
- [ ] Step analytics display accurate completion status
- [ ] Overall progress metrics are calculated correctly

### Query Parameters
- [ ] Date filtering works correctly
- [ ] Level filtering returns appropriate results
- [ ] Completion status filtering functions properly
- [ ] Days parameter validation works for trends

### Error Handling
- [ ] Invalid conversation_id returns 404
- [ ] Invalid date formats return 400
- [ ] Invalid days parameter returns 400
- [ ] Database errors are handled gracefully

This comprehensive testing guide covers all API endpoints from the views.py file with complete request/response examples, testing workflows, and success criteria. Test each endpoint systematically to ensure the entire system functions correctly.




