import logging
from langchain_core.messages import SystemMessage, HumanMessage

from agent.services.llm_model_loader_service import openai_model_loader
from agent.services.format_json_service import FormatJsonService
from agent.prompts.road_map_generation_prompt import RoadmapGenerationPrompt

logger= logging.getLogger(__name__)

class RoadmapGenerationService:
    def __init__(self):
        self.open_ai_loader = openai_model_loader
        self.format_json_service = FormatJsonService()

    def run(self, user_query: HumanMessage | str, conversation_history: list) -> dict:
        """
        Identify the intent of the user query and return a dict.
        Accepts a HumanMessage or a raw string.
        """
        try:
            llm = self.open_ai_loader(model_name="gpt-4o", temperature=0.2)

            if isinstance(user_query, str):
                user_message = user_query
            else:
                user_message = user_query.content

            user_prompt= f"""Current user message: {user_message}, conversational history= {conversation_history}."""
            messages = [
                SystemMessage(content=f"{RoadmapGenerationPrompt}"),
                HumanMessage(content=user_prompt),
            ]

            json_response = llm.invoke(messages)
            if not json_response:
                raise ValueError("No response received from the LLM.")
            
            json_response_content = json_response.content
            cleaned_json_response = self.format_json_service._clean_json_response(
                json_response_content
            )

            return cleaned_json_response
        except Exception as e:
            logger.error(f"Error in IntentIdentificationService: {str(e)}", exc_info=True)
            raise Exception(f"Error in IntentIdentificationService: {str(e)}") from e
        
    def give_ai_response(self, road_map: dict) -> str:
        """
        Generate an AI response based on the identified intent.
        """
        try:
            llm = self.open_ai_loader(model_name="gpt-4o", temperature=0.2)
            messages = [
                SystemMessage(content="""You will get a JSON roadmap. Convert it into a clean, user-friendly HTML page with a Table of Contents and clear sections. Return ONLY a JSON object: {"ai_message":"<single-line HTML>"} (no \\n, \\r, or \\t). End with a question asking if the user wants to finalize the roadmap."""),
                HumanMessage(content=str(road_map)),
            ]
            json_response = llm.invoke(messages)
            if not json_response:
                raise ValueError("No response received from the LLM.")
            
            json_response_content = json_response.content
            cleaned_json_response = self.format_json_service._clean_json_response(
                json_response_content
            )
            return cleaned_json_response
        except Exception as e:
            logger.error(f"Error in IntentIdentificationService: {str(e)}", exc_info=True)
            raise Exception(f"Error in IntentIdentificationService: {str(e)}") from e