import os
from pathlib import Path

# Base directory of the application
BASE_DIR = Path(__file__).resolve().parent.parent

# --- Task and Model Configuration ---
# This dictionary will hold all metadata for different prediction tasks.
# We'll start with 'brain_2y' and can add 'blood_2y' later.
TASK_CONFIG = {
    "brain_2y": {
        "display_name_zh": "脑病2年预测",
        "display_name_en": "Brain Disease 2-Year Prediction",
        "feature_file": os.path.join(BASE_DIR.parent, "ml_code", "SHAP_deal", "0815_output_lasso_brain_2y.xlsx"),
        "feature_exclude_cols": ["brain_out_2y"],
        "psm_model_path": os.path.join(BASE_DIR.parent, "ml_code", "SHAP_deal", "model_save", "brain_2y", "psm_model.pkl"),
        "voting_model_path": os.path.join(BASE_DIR.parent, "ml_code", "SHAP_deal", "model_save", "brain_2y", "voting_ensemble_model.pkl"),
        "psm_score_col_name": "Propensity score (PS)",
        # Placeholder for standardization stats. Format: { "feature_name": {"mean": 0.0, "std": 1.0}, ... }
        "standardization_params": {},
        # Placeholder for categorical feature mappings. Format: { "feature_name": {"0": "Male", "1": "Female"}, ... }
        "categorical_mappings": {}
    },
    "blood_2y": {
        "display_name_zh": "血液病2年预测",
        "display_name_en": "Blood Disease 2-Year Prediction",
        "enabled": False, # Disabled for now
    }
}

# --- Application Settings ---
DEFAULT_LANG = "zh"
SUPPORTED_LANGS = ["zh", "en"]