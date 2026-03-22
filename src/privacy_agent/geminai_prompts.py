import os
import json
from google import genai
from pathlib import Path
from common import get_gemini_model_name, build_gemini_client
from common import get_gemini_model_name

import logging
logger = logging.getLogger(__name__)

# Load environment variables from .env file if it exists
env_file = Path(__file__).parent.parent / '.env'
if env_file.exists():
    with open(env_file) as f:
        for line in f:
            if line.strip() and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                os.environ[key] = value

# Configure the Gemini API key using an environment variable for security.
# To run this code, set up your API key:
# os.environ['GOOGLE_API_KEY'] = 'YOUR_API_KEY'
# genai.configure(api_key=os.environ["GOOGLE_API_KEY"])


def analyze_intent_gemini(prompt: str) -> dict:
    """
    Analyzes a user prompt to determine intent using the Gemini 2.5 Flash model.

    This function classifies the prompt as either an 'information' request or an 'action'
    request and identifies the specific action type if applicable.

    Args:
        prompt: The user's input string.

    Returns:
        A dictionary containing the analysis, including intent, confidence,
        action type, and the original prompt.
    """
    try:
        client = build_gemini_client()
        model_name = get_gemini_model_name(default='gemini-2.5-flash')

        generation_config = genai.types.GenerateContentConfig(
            response_mime_type="application/json"
        )

        llm_prompt = f"""
        You are an intent classification system for IoT device management. Analyze the user prompt and classify it as either "information" or "action".

        Analyze the user prompt below and respond ONLY with a valid JSON object containing:
        - "intent": Must be "information" or "action".
        - "confidence": A float between 0.1 and 0.9.
        - "action_type": If intent is "action", specify the type from [block, unblock, scan, restart, update, configure, monitor, backup, factory_reset, generic]. If intent is "information", this must be null.

        User Prompt: "{prompt}"
        """

        response = client.models.generate_content(
            model=model_name,
            contents=llm_prompt,
            config=generation_config
        )
        
        # The response.text is a clean JSON string thanks to the config
        result = json.loads(response.text)

        # --- 5. Validate and format the response ---
        if isinstance(result, dict) and "intent" in result and "confidence" in result:
            intent = result.get("intent")
            
            # Sanitize and finalize the data
            confidence = max(0.1, min(0.9, float(result.get("confidence", 0.5))))
            action_type = result.get("action_type") if intent == "action" else None
            if intent == "action" and not action_type:
                action_type = "generic" # Default for actions without a clear type
            
            return {
                'intent': intent if intent in ["information", "action"] else "information",
                'confidence': confidence,
                'action_type': action_type,
                'original_prompt': prompt
            }

    except (json.JSONDecodeError, ValueError, KeyError) as e:
        print(f"Gemini intent analysis failed due to parsing/validation: {e}")
    except Exception as e:
        print(f"An unexpected error occurred with the Gemini API: {e}")

    # Fallback response if the API call or parsing fails
    return {
        'intent': 'information',
        'confidence': 0.3,
        'action_type': None,
        'original_prompt': prompt
    }


def determine_query_type_geminai(query: str) -> str:
    """
    Use Gemini LLM to determine if the query is about device activity or general information
    
    Args:
        query: User's question
        
    Returns:
        'device_activity' or 'general_information'
    """
    try:
        client = build_gemini_client()
        model_name = get_gemini_model_name(default='gemini-2.5-flash')
        
        llm_prompt = f"""
        You are a query classification system for IoT device information requests. Analyze the user query and classify it as either "device_activity" or "general_information".

        Classification Guidelines:

        1. DEVICE_ACTIVITY: Queries about current/recent network behavior, communications, and real-time activities
           - What endpoints the device communicates with
           - Current network traffic and connections  
           - Recent activity logs and behavior patterns
           - Network communication history
           - Data transmission patterns
           - Current device status and operations
           - Turn on/off commands, settings, and configurations
           - Examples: "What is this device doing now?", "What websites does it connect to?", "Show me network activity", "What data is it sending?", "Who is it talking to?"

        2. GENERAL_INFORMATION: Queries about device capabilities, privacy policies, features, and static information
           - Device functions and capabilities
           - Privacy policies and data sharing practices
           - Security features and vulnerabilities
           - Device specifications and features
           - How the device works conceptually
           - Manufacturer information
           - Examples: "What can this device do?", "What are its privacy policies?", "How does it work?", "What data does it collect?", "Is it secure?"

        Examples:

        User: "What is this device currently communicating with?"
        Response: device_activity

        User: "Show me the network traffic for this device"
        Response: device_activity

        User: "What endpoints does this device connect to?"
        Response: device_activity

        User: "What activities is this device doing right now?"
        Response: device_activity

        User: "What can this smart TV do?"
        Response: general_information

        User: "What are the privacy policies for this device?"
        Response: general_information

        User: "How does this device work?"
        Response: general_information

        User: "Is this device secure?"
        Response: general_information

        User: "What data does this device typically collect?"
        Response: general_information

        User: "Tell me about this device's features"
        Response: general_information

        User: "Turn on guest mode for this device"
        Response: device_activity

        Now classify this query:
        User: "{query}"

        Respond with ONLY one word: either "device_activity" or "general_information"
        """

        response = client.models.generate_content(
            model=model_name,
            contents=llm_prompt
        )
        response_text = response.text.strip().lower()
        
        # Clean the response
        response_text = response_text.replace('"', '').replace("'", "").strip()
        
        # Return the classification
        if "device_activity" in response_text:
            return "device_activity"
        elif "general_information" in response_text:
            return "general_information"
        else:
            # Default fallback based on simple keyword check
            query_lower = query.lower()
            activity_keywords = ['current', 'now', 'activity', 'communication', 'endpoint', 'traffic', 'connection']
            if any(keyword in query_lower for keyword in activity_keywords):
                return "device_activity"
            return "general_information"
    
    except Exception as e:
        print(f"Gemini query classification failed: {e}")
        # Fallback to keyword-based classification
        query_lower = query.lower()
        activity_keywords = ['current', 'now', 'activity', 'communication', 'endpoint', 'traffic', 'connection']
        if any(keyword in query_lower for keyword in activity_keywords):
            return "device_activity"
        return "general_information"


def query_geminai_fallback(query: str, context: dict) -> str:
    """
    Fallback function to query Gemini LLM directly when RAG service is not available
    
    Args:
        query: User's question
        context: Device context information
        
    Returns:
        LLM response as formatted string
    """
    logger.info(f"Querying Gemini LLM fallback for query: {query} with context: {context}")
    try:
        try:
            client = build_gemini_client()
        except Exception as config_error:
            return f"❌ **API Configuration Error**: Failed to configure Gemini API - {str(config_error)}"
        
        # Extract device information from context safely
        # context: {'device_info':  {'mac_address': 'b0:f7:c4:6f:30:7f', 'ip_address': '192.168.1.166', 'is_inspected': 1, 'is_gateway': 0, 'updated_ts': 1760406867, 'metadata_json': '{"oui_vendor":"Amazon Technologies Inc.","mdns_json":[{"device_name":"28EE748E6ABA54E8-047B501B13BA7991._matter._tcp.local.","device_properties":{"T":"6"}}]}'}, 
        # 'device_name': 'Echo Dot 3rd Gen'}
        device_info = context.get('device_info', {}) if context else {}
        device_name = context.get('device_name', 'Unknown Device') if context else 'Unknown Device'
        
        # Format device details safely
        device_details = ""
        if device_info:
            for key, value in device_info.items():
                if key != 'device_name':  # Avoid duplication
                    device_details += f"- {key.replace('_', ' ').title()}: {value}\n"
        
        # Create comprehensive prompt for LLM
        llm_prompt = f"""You are an IoT device expert and privacy consultant. Answer the user's question about this specific IoT device using your knowledge of common IoT devices, privacy practices, and smart home technology.

Device Information:
- Device Name: {device_name}
- Device Details: {device_details}

User Question: {query}

Please provide a comprehensive answer that includes:
1. Direct answer to the user's question
2. Relevant privacy and security considerations
3. General best practices for this type of device

Format your response in a clear, informative manner. If you're not certain about specific details for this exact device model, mention general information for similar devices from this vendor.

Note: This response is based on general knowledge since the specialized device database is currently unavailable."""

        # Create model instance and call API
        try:
            model_name = get_gemini_model_name(default='gemini-3-flash-preview')
            response = client.models.generate_content(
                model=model_name,
                contents=llm_prompt,
                config=genai.types.GenerateContentConfig(
                    temperature=0.3,
                    top_p=0.9,
                    max_output_tokens=1000
                )
            )
            
            if not response or not response.text:
                return f"❌ **API Response Error**: No response received from Gemini API for query: '{query}'"
            
            llm_response = response.text.strip()
            
            # Format the response with clear indicators
            formatted_response = f"🤖 **General AI Knowledge Response** (RAG Database Unavailable)\n\n{llm_response}\n\n"
            formatted_response += f"💡 *Note: This response is based on general knowledge about {device_name} devices. "
            formatted_response += "For the most accurate device-specific information, please ensure the RAG service is running.*"
            
            return formatted_response
            
        except Exception as api_error:
            return f"❌ **Gemini API Call Error**: {str(api_error)} - Failed to get response for query: '{query}'"

    except Exception as e:
        return f"❌ **Unexpected Error**: {str(e)} - Please check your configuration and try again."


# --- Example Usage ---
if __name__ == '__main__':
    if "GOOGLE_API_KEY" not in os.environ:
        print("Please set the GOOGLE_API_KEY environment variable to run this example.")
    else:
        # Configure the API key
        genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
        
        # # Test intent analysis
        # intent_test_prompts = [
        #     "Please reboot my wifi router.",
        #     "Can you tell me how much data this TV has used?",
        #     "Block the smart speaker.",
        #     "Just checking in.",
        # ]

        # print("=== Intent Analysis Tests ===")
        # for p in intent_test_prompts:
        #     analysis = analyze_intent_gemini(p)
        #     print(f"Prompt: '{analysis['original_prompt']}'")
        #     print(f" -> Intent: {analysis['intent']}, Confidence: {analysis['confidence']}, Action: {analysis['action_type']}\n")

        # # Test query type classification
        # query_test_prompts = [
        #     "What is this device currently communicating with?",
        #     "Show me the network traffic for this device",
        #     "What can this smart TV do?",
        #     "What are the privacy policies for this device?",
        #     "Turn on guest mode for this device",
        #     "Is this device secure?",
        # ]

        # print("=== Query Type Classification Tests ===")
        # for q in query_test_prompts:
        #     classification = determine_query_type_geminai(q)
        #     print(f"Query: '{q}'")
        #     print(f" -> Type: {classification}\n")

        # Test LLM fallback function
        print("=== LLM Fallback Test ===")
        test_context = {
            'device_info': {
                'device_name': 'Smart TV',
                'manufacturer': 'Samsung',
                'model': 'UN65TU8000',
                'type': 'Television'
            }
        }
        test_query = "What privacy risks does this device have?"
        
        fallback_response = query_geminai_fallback(test_query, test_context)
        print(f"Query: '{test_query}'")
        print(f"Context: {test_context}")
        print(f"Response: {fallback_response[:1000]}..." if len(fallback_response) > 1000 else f"Response: {fallback_response}")