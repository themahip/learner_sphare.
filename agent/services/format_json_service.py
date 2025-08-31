import json
import re
from typing import Union, Dict, List, Any

import logging

logger = logging.getLogger(__name__)


class FormatJsonService:
    """
    Abstract base class for interacting with Large Language Models (LLMs).

    Attributes:
        client (InferenceClient): An instance of the InferenceClient, configured with a provider and API key.

    Methods:
        invoke_llm(system_prompt: str, user_prompt: str, model: str = "google/gemma-3-27b-it", max_tokens: int = 10000) -> Union[Dict, List, Any]:
            Abstract method to invoke the specified LLM with the given system and user prompts, and returns the raw content of the model's response.
    """

    def invoke(self, system_prompt: str, user_prompt: str):
        pass

    def _replace_quotes_and_booleans(self, string: str) -> str:
        """
        Fixes Python-style booleans and quotes to conform to JSON format.
        Also handles unescaped newlines in JSON strings.
        """
        string = self._replace_quotes(string)
        string = string.replace(": True", ": true")
        string = string.replace(": False", ": false")
        string = string.replace(": None", ": null")
        
        # Fix unescaped newlines within JSON string values
        string = self._fix_unescaped_newlines(string)
        return string

    def _replace_quotes(self, string: str) -> str:
        """
        Replaces single quotes with double quotes in the given string.
        """
        initial_string = string

        string = re.sub(r"\'\s*}", '"}', string)
        string = re.sub(r"{\s*\'", '{"', string)
        string = re.sub(r"\'\s*:", '":', string)
        string = re.sub(r":\s*\'", ':"', string)
        string = re.sub(r"\'\s*,", '",', string)
        string = re.sub(r",\s*\'", ', "', string)

        try:
            json.loads(string)
        except json.JSONDecodeError:
            return initial_string

        return string

    def _fix_unescaped_newlines(self, json_string: str) -> str:
        """
        Fix unescaped newlines within JSON string values by properly escaping them.
        """
        try:
            # First, try to parse as-is
            json.loads(json_string)
            return json_string
        except json.JSONDecodeError:
            # If it fails, likely due to unescaped characters
            # Use a more aggressive approach: replace all actual newlines with escaped ones
            # but only within string values (between quotes)
            
            result = []
            i = 0
            in_string = False
            escape_next = False
            
            while i < len(json_string):
                char = json_string[i]
                
                if escape_next:
                    result.append(char)
                    escape_next = False
                elif char == '\\':
                    result.append(char)
                    escape_next = True
                elif char == '"':
                    result.append(char)
                    in_string = not in_string
                elif in_string and char == '\n':
                    result.append('\\n')
                elif in_string and char == '\r':
                    result.append('\\r')
                elif in_string and char == '\t':
                    result.append('\\t')
                else:
                    result.append(char)
                
                i += 1
            
            return ''.join(result)

    def _extract_json_string(self, response: str) -> str:
        start = response.find("{")
        end = response.rfind("}") + 1
        json_str = response[start:end]

        opening_braces = json_str.count("{")
        closing_braces = json_str.count("}")
        if opening_braces > closing_braces:
            json_str = json_str + "}"
        return json_str

    def _load_partial_json(self, json_string: str, min_length: int = 5) -> str:
        if min_length <= 0:
            return json_string

        json_string_orig = json_string
        while len(json_string) > min_length:
            try:
                json.loads(json_string)
                return json_string
            except json.JSONDecodeError:
                json_string = json_string[:-1]

                if json_string and json_string[-1] != "}":
                    end = json_string.rfind("}") + 1
                    if end == -1:
                        break
                    json_string = json_string[:end]

        return json_string_orig

    def _separate_json_from_response(self, arguments: str) -> str:
        if "```json" in arguments:
            # Fixed regex pattern to properly handle multiline JSON
            pattern = re.compile(r"```json\s*(.*?)\s*```", re.DOTALL)
            match = pattern.search(arguments)
            if match:
                return match.group(1).strip()
        
        # Fallback: try to find JSON block without markdown markers
        return arguments

    def _parse_json_enhanced(self, response: str) -> Union[Dict, List, Any]:
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            try:
                response = self._separate_json_from_response(response)
                response = self._extract_json_string(response)
                response = self._replace_quotes_and_booleans(response)
                response = self._load_partial_json(response)
                return json.loads(response)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse JSON after all attempts. Response: {response[:200]}...")
                return {}

    def _clean_json_response(self, raw_response: str) -> Union[Dict, List, Any]:
        try:
            return json.loads(raw_response)
        except json.JSONDecodeError:
            logger.warning("Raw response is not JSON, applying enhanced parse.")
            return self._parse_json_enhanced(raw_response)

    def _clean_string_to_query(self, raw_response: str):
        pattern = r"```sparql\s*(.*?)\s*```"
        match = re.search(pattern, raw_response, re.DOTALL)
        if match:
            return match.group(1).strip()
        return raw_response.strip()