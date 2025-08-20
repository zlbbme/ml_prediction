import joblib
from functools import lru_cache
from app.config.settings import TASK_CONFIG

@lru_cache(maxsize=None)
def load_model(model_path: str):
    """
    Loads a model from a .pkl file and caches it.
    
    Args:
        model_path (str): The file path to the model.

    Returns:
        The loaded model object.
        
    Raises:
        FileNotFoundError: If the model file does not exist.
        Exception: For other errors during model loading.
    """
    try:
        model = joblib.load(model_path)
        return model
    except FileNotFoundError:
        raise FileNotFoundError(f"Model file not found at: {model_path}")
    except Exception as e:
        raise Exception(f"Failed to load model from {model_path}: {e}")

def get_models_for_task(task_name: str) -> dict:
    """
    Gets the PSM and Voting models for a specific task.

    Args:
        task_name (str): The name of the task.

    Returns:
        dict: A dictionary containing the loaded 'psm_model' and 'voting_model'.
    """
    config = TASK_CONFIG[task_name]
    psm_model = load_model(config["psm_model_path"])
    voting_model = load_model(config["voting_model_path"])
    return {"psm_model": psm_model, "voting_model": voting_model}