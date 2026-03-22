# IoT User Command Intent Classifier

A local language model-based system that classifies user inputs into structured intents for IoT device management. The system takes unstructured user commands (similar to ChatGPT input) and categorizes them into privacy queries, device functionality questions, status information requests, or action commands.

## Features

- **Local Processing**: Runs entirely on localhost using Ollama models
- **Fine-grained Classification**: Categorizes user inputs into 4 main intent types
- **RESTful API**: Easy integration with existing IoT management systems
- **Extensible**: Easy to add new intent categories and training examples
- **Privacy-First**: No data sent to external services

## Intent Categories

### 1. Privacy Query
- Privacy implications and policies
- Data sharing practices
- Third-party data access
- User data control options

### 2. Device Functionality Query
- Device capabilities and features
- Setup and configuration help
- Manufacturer information
- Device specifications

### 3. Device Status Information
- Current device status
- Activity logs and history
- Network communication details
- Real-time monitoring data

### 4. Device Action Command
- Device control commands (on/off, settings)
- Network management (block/unblock)
- Configuration changes
- Automation commands

## Prerequisites

- Python 3.8+
- [Ollama](https://ollama.com/) installed and running
- Recommended models: `llama2`, `mistral`, or `codellama`

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd user-intent-classifier
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Pull required Ollama model:
```bash
ollama pull llama2  # or your preferred model
```

## Configuration

Edit `config.yaml` to customize:
- Ollama model selection
- API endpoints
- Classification thresholds
- Training parameters

```yaml
ollama:
  model: "llama2"
  base_url: "http://localhost:11434"
  
api:
  host: "localhost"
  port: 6000
  
classification:
  confidence_threshold: 0.7
  max_tokens: 150
```

## Usage

### Starting the Service

```bash
python src/app.py
```

The API will be available at `http://localhost:6000`

### API Endpoints

#### Classify Intent
```bash
curl -X POST http://localhost:6000/classify \
  -H "Content-Type: application/json" \
  -d '{"user_input": "What are the privacy implications of my smart doorbell?"}'
```

Response:
```json
{
  "user_input": "What are the privacy implications of my smart doorbell?",
  "intent": "privacy-query",
  "confidence": 0.92,
  "extracted_entities": {
    "device_name": "smart doorbell",
    "query_type": "privacy_implications"
  },
  "timestamp": "2025-08-21T10:30:00Z"
}
```

#### Health Check
```bash
curl -X GET http://localhost:6000/health
```

#### Get Supported Intents
```bash
curl -X GET http://localhost:6000/intents
```

## Training Data

The system uses example-based classification. Training examples are stored in `src/data/training_examples.json`:

```json
{
  "privacy-query": [
    "What are the privacy implications of the {device_name} device?",
    "Does {device_name} device share data with third parties?",
    "Show me the privacy policy for this device"
  ],
  "device-functionality-query": [
    "What does this device do?",
    "How to setup this device?",
    "What type of device is this?"
  ]
}
```

## Model Fine-tuning (Optional)

For better accuracy, consider fine-tuning a local model:

### Using LoRA with Ollama

1. Prepare training data in JSONL format
2. Create a Modelfile:
```dockerfile
FROM llama2
PARAMETER temperature 0.3
PARAMETER top_p 0.9

SYSTEM """
You are an IoT command intent classifier. Classify user inputs into exactly one of these categories:
- privacy-query
- device-functionality-query  
- device-status-related-information
- device-action-command

Respond with only the intent category name.
"""
```

3. Build custom model:
```bash
ollama create iot-intent-classifier -f ./Modelfile
```

### Recommended Fine-tuning Approach

1. **Data Collection**: Gather 500+ examples per intent category
2. **Model Selection**: Start with `mistral-7b` for better instruction following
3. **Training**: Use tools like `unsloth` or `axolotl` for efficient fine-tuning
4. **Evaluation**: Test with holdout dataset and measure per-class accuracy

## Testing

Run unit tests:
```bash
python -m pytest tests/
```

Run integration tests:
```bash
python tests/integration_test.py
```

## Performance Optimization

- **Model Size**: Use quantized models (Q4_K_M) for faster inference
- **Caching**: Enable response caching for repeated queries
- **Batch Processing**: Process multiple queries simultaneously
- **GPU Acceleration**: Configure Ollama to use GPU if available

## Extending the System

### Adding New Intent Categories

1. Update `src/data/intents_config.json`
2. Add training examples to `training_examples.json`
3. Update the classification logic in `intent_classifier.py`

### Custom Preprocessing

Modify `src/services/preprocessing.py` to add:
- Device name extraction
- Command parameter parsing
- Context understanding

## Troubleshooting

### Common Issues

1. **Ollama not running**: Ensure Ollama service is started
2. **Model not found**: Pull the required model with `ollama pull <model-name>`
3. **Low accuracy**: Consider fine-tuning or adding more training examples
4. **Slow responses**: Use smaller/quantized models or enable GPU acceleration

### Logging

Logs are written to `logs/app.log`. Adjust logging level in `config.yaml`:

```yaml
logging:
  level: "INFO"  # DEBUG, INFO, WARNING, ERROR
  file: "logs/app.log"
```

## Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Submit pull request

## License

[Add your license information here]

## Acknowledgments

- Built with [Ollama](https://ollama.com/) for local LLM inference
- Uses [Flask](https://flask.palletsprojects.com/) for API framework
- Inspired by IoT privacy