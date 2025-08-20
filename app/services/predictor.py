import pandas as pd
from app.config.settings import TASK_CONFIG
from app.services.features_loader import get_feature_names
from app.services.model_loader import get_models_for_task

def run_prediction(task_name: str, features: dict) -> float:
    """
    Runs the full two-step prediction process for a given task.

    Args:
        task_name (str): The name of the task (e.g., 'brain_2y').
        features (dict): A dictionary of input features from the user.

    Returns:
        float: The final predicted probability.
        
    Raises:
        ValueError: If required features are missing.
    """
    # 1. Get the correct feature order and models
    config = TASK_CONFIG[task_name]
    ordered_feature_names = get_feature_names(task_name)
    models = get_models_for_task(task_name)
    psm_model = models["psm_model"]
    voting_model = models["voting_model"]

    # 2. Validate and order the input features
    missing_features = set(ordered_feature_names) - set(features.keys())
    if missing_features:
        raise ValueError(f"Missing required features: {', '.join(missing_features)}")
    
    # Create a DataFrame with the correct column order for prediction
    input_df = pd.DataFrame([features], columns=ordered_feature_names)
    
    # Convert all columns to numeric, coercing errors. This is crucial for model compatibility.
    input_df = input_df.apply(pd.to_numeric, errors='coerce')

    # Check if any values failed to convert (are now NaN), which indicates bad input.
    if input_df.isnull().values.any():
        nan_cols = input_df.columns[input_df.isnull().any()].tolist()
        raise ValueError(f"Invalid non-numeric value provided for features: {', '.join(nan_cols)}")

    # TODO: Implement standardization logic here if needed
    # For now, we assume data is pre-processed or standardization is not applied.

    # 3. Step 1: Get PSM score
    # PSM model is a dictionary containing 'ps_model' and 'scaler'
    if isinstance(psm_model, dict):
        # Extract the actual model and scaler from the PSM dictionary
        ps_model = psm_model['ps_model']
        scaler = psm_model['scaler']
        
        # Apply standardization using the PSM scaler
        input_scaled = scaler.transform(input_df)
        input_scaled_df = pd.DataFrame(input_scaled, columns=input_df.columns)
        
        # Get PSM score using the actual logistic regression model
        psm_score = ps_model.predict_proba(input_scaled_df)[:, 1]
    else:
        # Fallback for direct sklearn model
        psm_score = psm_model.predict_proba(input_df)[:, 1]

    # 4. Step 2: Append PSM score and predict with Voting model
    psm_col_name = config.get("psm_score_col_name", "Propensity score(PS)")
    input_df_with_psm = input_df.copy()
    input_df_with_psm[psm_col_name] = psm_score

    # Reorder columns for the voting model if its training data had a specific order
    # For now, we assume the PSM score is appended at the end.
    # If the voting model was trained with a different feature order, that must be replicated here.
    
    # 5. Get final probability
    final_probability = voting_model.predict_proba(input_df_with_psm)[:, 1]

    return float(final_probability[0])