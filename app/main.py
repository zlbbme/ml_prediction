from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.routes import router as api_router

app = FastAPI(
    title="Medical Prognosis Calculator",
    description="A web calculator for medical prognosis prediction.",
    version="0.1.0",
)

# Mount static files directory
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include API routes
app.include_router(api_router)

# TODO: Add application startup events (e.g., loading models and features)
# @app.on_event("startup")
# async def startup_event():
#     # This is where we will preload models and feature lists
#     pass
