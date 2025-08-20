from pydantic import BaseModel
from typing import Dict, Any, List

class PredictionRequest(BaseModel):
    """
    Defines the structure for a prediction request.
    Features are accepted as a flexible dictionary and will be validated in the endpoint.
    """
    task: str = "brain_2y"
    lang: str = "zh"
    features: Dict[str, Any]

class PredictionResponse(BaseModel):
    """
    Defines the structure for a successful prediction response.
    """
    task: str
    probability: float
    message: str
    request_id: str
    errors: List[str] = []

class MetadataResponse(BaseModel):
    """
    Defines the structure for the task metadata response.
    This is used by the frontend to dynamically build the form.
    """
    task_name: str
    display_name_zh: str
    display_name_en: str
    features: List[str]
    categorical_mappings: Dict[str, Dict[str, str]]