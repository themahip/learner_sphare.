from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import InMemorySaver

from agent.models import RoadMap

from agent.nodes.intent_identification_node import identify_intent_node
from agent.nodes.road_map_generation_node import roadmap_generation_node
from agent.nodes.active_learning_node import active_learning_node
from agent.agentstate import AgentState

def intent_classification_edge(state: AgentState) -> str:
    """Determine next step based on intent classification"""
    intent = state.get("intent", "")
    conversation_id= state.get("conversation_id", None)
    road_map = RoadMap.objects.filter(conversation__conversational_id=conversation_id).first()
    road_map_finalization = road_map.road_map_finalization if road_map else False


    if intent == "active_learning" and road_map_finalization:
        return "active_learning"
    elif not road_map_finalization:
        return "roadmap_generation"
    else:
        return "END"

def roadmap_generation_edge(state: AgentState) -> str:
    """Determine next step after roadmap generation"""
    intent = state.get("intent", "other")
    if intent == "active_learning":
        return "active_learning"
    else:
        return "END"

def build_chatbot_graph() -> StateGraph:
    """
    This function builds the chatbot graph.
    """
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("identify_intent", identify_intent_node)
    graph.add_node("roadmap_generation", roadmap_generation_node)
    graph.add_node("active_learning", active_learning_node)

    # Conditional edges
    graph.add_conditional_edges(
        "identify_intent",
        intent_classification_edge,
        {
            "END": END,
            "roadmap_generation": "roadmap_generation",
            "active_learning": "active_learning",
        },
    )

    graph.add_conditional_edges(
        "roadmap_generation",
        roadmap_generation_edge,
        {
            "active_learning": "active_learning",
            "END": END,
        }
    )

    # Direct edge from active_learning to END
    graph.add_edge("active_learning", END)

    # Entry point
    graph.set_entry_point("identify_intent")

    return graph


memory = InMemorySaver()
chatbot_graph = build_chatbot_graph().compile(checkpointer=memory)
