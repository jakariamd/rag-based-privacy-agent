# Note: preprocessing.py contains functions for text preprocessing 
# and entity extraction; currently not in use

import re
from typing import Dict, List, Any
from nltk.tokenize import word_tokenize

class TextPreprocessor:
    def __init__(self):
        # Common IoT device types
        self.device_types = [
            'smart bulb', 'smart light', 'smart camera', 'smart doorbell',
            'smart thermostat', 'smart speaker', 'smart tv', 'smart plug',
            'smart switch', 'smart lock', 'smart sensor', 'smart hub',
            'router', 'alexa', 'google home', 'nest', 'ring', 'philips hue'
        ]
        
        # Common parameters/values
        self.parameters = {
            'temperature': r'\b(\d+)\s*[°]?[cf]?\b',
            'brightness': r'\b(\d+)%?\s*(brightness|bright)\b',
            'color': r'\b(red|blue|green|yellow|white|purple|orange|pink)\b',
            'volume': r'\b(\d+)%?\s*(volume)\b'
        }
    
    def preprocess(self, text: str) -> str:
        """Basic text preprocessing"""
        # Convert to lowercase
        text = text.lower().strip()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\?\.\!\-]', '', text)
        
        return text
    
    def extract_entities(self, text: str) -> Dict[str, Any]:
        """Extract entities like device names, parameters, etc."""
        entities = {}
        text_lower = text.lower()
        
        # Extract device names
        devices_found = []
        for device in self.device_types:
            if device in text_lower:
                devices_found.append(device)
        
        if devices_found:
            entities['device_name'] = devices_found[0]  # Take the first match
            entities['all_devices'] = devices_found
        
        # Extract parameters
        for param_name, pattern in self.parameters.items():
            matches = re.findall(pattern, text_lower)
            if matches:
                entities[param_name] = matches[0] if isinstance(matches[0], str) else matches[0][0]
        
        # Extract action verbs
        action_verbs = ['turn on', 'turn off', 'set', 'change', 'block', 'unblock', 
                       'connect', 'disconnect', 'increase', 'decrease', 'dim']
        
        actions_found = []
        for action in action_verbs:
            if action in text_lower:
                actions_found.append(action)
        
        if actions_found:
            entities['actions'] = actions_found
        
        # Extract room/location
        rooms = ['living room', 'bedroom', 'kitchen', 'bathroom', 'office', 
                'garage', 'basement', 'dining room', 'hallway']
        
        for room in rooms:
            if room in text_lower:
                entities['location'] = room
                break
        
        return entities

def normalize_text(text):
    # Convert to lowercase
    text = text.lower()
    # Remove special characters and digits
    text = re.sub(r'[^a-z\s]', '', text)
    return text

def tokenize_text(text):
    # Normalize the text first
    normalized_text = normalize_text(text)
    # Tokenize the normalized text
    tokens = word_tokenize(normalized_text)
    return tokens

def preprocess_input(user_input):
    # Normalize and tokenize the user input
    tokens = tokenize_text(user_input)
    return tokens