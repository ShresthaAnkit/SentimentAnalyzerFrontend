from api_client import request_backend
from schemas import PreprocessRequest
from config import settings

BACKEND_URL = settings.BACKEND_URL


def get_available_models():
    return request_backend("GET", "/models")


def preprocess_text(req_body: PreprocessRequest):
    data = request_backend("POST", "/preprocess", payload=req_body.model_dump())
    return data["text"]


def register_model(model_name: str, source: str = "transformers"):
    payload = {"source": source, "model_name": model_name}
    return request_backend("POST", "/models", payload=payload)


def analyze_text(engine_name: str, text: str):
    payload = {"engine_name": engine_name, "text": text}
    return request_backend("POST", "/analyze", payload=payload)


def health_check():
    return request_backend("GET", "/health")
