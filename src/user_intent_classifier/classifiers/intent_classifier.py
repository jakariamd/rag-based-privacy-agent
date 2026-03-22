import requests
import json
from typing import Tuple, Dict, Any
import logging

logger = logging.getLogger(__name__)

class IntentClassifier:
    def __init__(self, model_name: str = "llama2", base_url: str = "http://localhost:11434"):
        """
        Initialize the Intent Classifier
        
        Args:
            model_name: Name of the Ollama model to use
            base_url: Base URL for Ollama API
        """
        self.model_name = model_name
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"
        
        # Intent categories
        self.intent_categories = [
            "privacy-query",
            "device-functionality-query",
            "device-status-related-information",
            "device-action-command"
        ]
    
    def test_connection(self) -> bool:
        """Test connection to Ollama API"""
        try:
            response = requests.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models = response.json()
                available_models = [model['name'] for model in models.get('models', [])]
                if self.model_name not in available_models:
                    raise Exception(f"Model '{self.model_name}' not found. Available models: {available_models}")
                return True
            else:
                raise Exception(f"Ollama API returned status code: {response.status_code}")
        except requests.exceptions.ConnectionError:
            raise Exception("Cannot connect to Ollama. Make sure Ollama is running on localhost:11434")
    
    def classify(self, user_input: str) -> Tuple[str, float]:
        """
        Classify user input into intent category
        
        Args:
            user_input: User's input text
            
        Returns:
            Tuple of (intent_category, confidence_score)
        """
        prompt = self._build_classification_prompt(user_input)
        
        try:
            response = self._call_ollama_api(prompt)
            intent, confidence = self._parse_response(response)
            return intent, confidence
        except Exception as e:
            logger.error(f"Error classifying intent: {str(e)}")
            return "unknown", 0.0
    
    def _build_classification_prompt(self, user_input: str) -> str:
        """Build the classification prompt for the LLM"""
        prompt = f"""
You are an IoT device command intent classifier. Your task is to classify user inputs into exactly one of these categories:

1. privacy-query - Questions about data privacy, sharing, policies, user control
2. device-functionality-query - Questions about what devices do, setup, specifications
3. device-status-related-information - Questions about current status, activities, network info
4. device-action-command - Commands to control devices, change settings, perform actions

Examples:
- "What privacy implications does my smart camera have?" -> privacy-query
- "How do I set up this smart bulb?" -> device-functionality-query  
- "What's the current status of my thermostat?" -> device-status-related-information
- "Turn off the living room lights" -> device-action-command

User Input: "{user_input}"

Respond with only the category name (e.g., "privacy-query"). Be precise and confident.

Category:"""
        
        return prompt
    
    def _call_ollama_api(self, prompt: str) -> str:
        """Call Ollama API with the given prompt"""
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "top_p": 0.9,
                "max_tokens": 50
            }
        }
        
        response = requests.post(
            self.api_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()["response"].strip()
        else:
            raise Exception(f"Ollama API error: {response.status_code} - {response.text}")
    
    def _parse_response(self, response: str) -> Tuple[str, float]:
        """Parse the LLM response to extract intent and confidence"""
        response = response.lower().strip()

        # TODO: implement proper confidence scoring
        # Check if response matches any of our intent categories
        for intent in self.intent_categories:
            if intent in response:
                # Simple confidence scoring based on exact match
                confidence = 0.9 if response == intent else 0.5
                return intent, confidence
        
        # Fallback: try to match partial responses
        if "privacy" in response:
            return "privacy-query", 0.6
        elif "functionality" in response or "function" in response:
            return "device-functionality-query", 0.6
        elif "status" in response or "information" in response:
            return "device-status-related-information", 0.6
        elif "action" in response or "command" in response:
            return "device-action-command", 0.6
        
        return "unknown", 0.1