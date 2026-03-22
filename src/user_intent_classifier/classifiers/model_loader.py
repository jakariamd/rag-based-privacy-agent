# Note: This function assumes that the model is saved in a compatible format.
# Currently not in use

def load_model(model_path):
    """
    Load the local language model for intent classification.

    Args:
        model_path (str): The path to the model file.

    Returns:
        model: The loaded language model.
    """
    import joblib

    # Load the model from the specified path
    model = joblib.load(model_path)
    return model