class IntentProcessor:
    def __init__(self, intent_classifier):
        self.intent_classifier = intent_classifier

    def process_input(self, user_input):
        preprocessed_input = self.preprocess_input(user_input)
        intent = self.intent_classifier.classify(preprocessed_input)
        structured_output = {
            "user-input": user_input,
            "intent": intent
        }
        return structured_output

    def preprocess_input(self, user_input):
        # Implement preprocessing logic here (e.g., normalization, tokenization)
        return user_input.strip().lower()  # Example preprocessing step