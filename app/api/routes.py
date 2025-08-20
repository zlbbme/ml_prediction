import json
import uuid
from functools import lru_cache
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.config.settings import TASK_CONFIG, DEFAULT_LANG, SUPPORTED_LANGS
from app.models.schemas import PredictionRequest, PredictionResponse, MetadataResponse
from app.services.features_loader import get_feature_names
from app.services.predictor import run_prediction

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

# --- I18n Translations ---
@lru_cache(maxsize=1)
def load_translations():
    translations = {}
    for lang in SUPPORTED_LANGS:
        path = f"app/static/i18n/{lang}.json"
        with open(path, "r", encoding="utf-8") as f:
            translations[lang] = json.load(f)
    return translations

TRANSLATIONS = load_translations()

def get_language(lang: str = DEFAULT_LANG) -> str:
    return lang if lang in SUPPORTED_LANGS else DEFAULT_LANG

# --- API Endpoints ---
@router.get("/", response_class=HTMLResponse)
async def read_root(request: Request, lang: str = Depends(get_language)):
    """
    Serves the main HTML page, pre-populating it with data for the default task.
    """
    context = {
        "request": request,
        "lang": lang,
        "t": TRANSLATIONS[lang],
        "tasks": {name: conf for name, conf in TASK_CONFIG.items() if conf.get("enabled", True)}
    }
    return templates.TemplateResponse("index.html", context)

@router.get("/api/metadata/{task_name}", response_model=MetadataResponse)
async def get_metadata(task_name: str):
    """
    Provides metadata for a given task, used by the frontend to build the form.
    """
    if task_name not in TASK_CONFIG or not TASK_CONFIG[task_name].get("enabled", True):
        raise HTTPException(status_code=404, detail=f"Task '{task_name}' not found or not enabled.")
    
    config = TASK_CONFIG[task_name]
    try:
        features = get_feature_names(task_name)
        return MetadataResponse(
            task_name=task_name,
            display_name_zh=config["display_name_zh"],
            display_name_en=config["display_name_en"],
            features=features,
            categorical_mappings=config.get("categorical_mappings", {})
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading features for task '{task_name}': {e}")

@router.post("/api/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """
    Receives feature data, performs prediction, and returns the probability.
    """
    request_id = str(uuid.uuid4())
    task_name = request.task
    lang = get_language(request.lang)

    if task_name not in TASK_CONFIG or not TASK_CONFIG[task_name].get("enabled", True):
        raise HTTPException(status_code=404, detail=f"Task '{task_name}' not found or not enabled.")

    try:
        # Call the actual prediction service
        probability = run_prediction(task_name, request.features)

        message_prefix = TRANSLATIONS[lang]["result_prefix"]
        message_suffix = TRANSLATIONS[lang]["result_suffix"]
        
        return PredictionResponse(
            task=task_name,
            probability=round(probability * 100, 2),
            message=f"{message_prefix} {round(probability * 100, 2)}{message_suffix}",
            request_id=request_id,
        )
    except (ValueError, TypeError) as e:
        # Catches missing features or non-numeric value errors from predictor
        raise HTTPException(status_code=400, detail=str(e))
    except FileNotFoundError as e:
        # Catches errors if model or feature files are missing
        raise HTTPException(status_code=500, detail=f"A required file was not found: {e}")
    except Exception as e:
        # Generic catch-all for other unexpected errors
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred during prediction: {e}")
