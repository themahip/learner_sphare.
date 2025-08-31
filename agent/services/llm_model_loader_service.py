import os

from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv(override=True)


class LLMModelLoader:
    """
    A generic loader for llm models using langchain.
    """

    def __init__(self, model_type: str, model_name: str, temperature: float, **kwargs):
        """
        Instantiated the model name, model type and tempertature.
        """
        self.model_type = model_type
        self.model_name = model_name
        self.temperature = temperature
        self.kwargs = kwargs

    def load_models(self, **kwargs):
        """
        Loads the model according to model type
        """
        try:
            if self.model_type == "openai":
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key:
                    raise ValueError("OPENAI_API_KEY is not set in environment.")
                return ChatOpenAI(
                    model=self.model_name,
                    temperature=self.temperature,
                    api_key=api_key,
                    **self.kwargs,
                    **kwargs,
                )
            else:
                raise ValueError(f"Unsupported model_type: {self.model_type}")
        except Exception as e:
            raise e


def openai_model_loader(model_name: str, temperature: float = 0.7, **kwargs):
    """
    Loads the OpenAI model with the specified parameters.
    """
    llm_loader = LLMModelLoader(
        model_type="openai", model_name=model_name, temperature=temperature, **kwargs
    )
    return llm_loader.load_models()
