import pandas as pd
from functools import lru_cache
from app.config.settings import TASK_CONFIG

@lru_cache(maxsize=1)
def get_feature_names(task_name: str) -> list[str]:
    """
    Loads feature names from the specified Excel file for a given task,
    excluding specified columns, and caches the result.

    Args:
        task_name (str): The name of the task (e.g., 'brain_2y').

    Returns:
        list[str]: A list of feature names.
        
    Raises:
        ValueError: If the task configuration is not found or is invalid.
        FileNotFoundError: If the feature file is not found.
        RuntimeError: For other file reading errors.
    """
    if task_name not in TASK_CONFIG:
        raise ValueError(f"Task '{task_name}' not found in configuration.")

    config = TASK_CONFIG[task_name]
    feature_file = config.get("feature_file")
    exclude_cols = config.get("feature_exclude_cols", [])

    if not feature_file:
        raise ValueError(f"Feature file not configured for task '{task_name}'.")

    try:
        # Read only the header row to get column names efficiently
        df = pd.read_excel(feature_file, nrows=0)
        all_columns = df.columns.tolist()
        feature_names = [col for col in all_columns if col not in exclude_cols]
        return feature_names
    except FileNotFoundError:
        raise FileNotFoundError(f"Feature file not found at path: {feature_file}")
    except Exception as e:
        raise RuntimeError(f"Failed to read features from {feature_file}: {e}")