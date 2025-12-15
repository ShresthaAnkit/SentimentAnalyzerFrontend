import requests
from typing import Literal, Any
from config import settings
from exceptions import APIError

# Remove trailing slash if present to avoid // in URLs
BACKEND_URL = settings.BACKEND_URL.rstrip("/")


def request_backend(
    method: Literal["GET", "POST", "DELETE"],
    endpoint: str,
    payload: dict | None = None,
    params: dict | None = None,
) -> Any:
    """
    Centralized function to handle all Backend requests.
    """
    url = f"{BACKEND_URL}/{endpoint.lstrip('/')}"

    try:
        response = requests.request(
            method=method,
            url=url,
            json=payload,
            params=params,
            timeout=1000,  # Good practice: fail after 10s instead of hanging forever
        )

        # 1. Happy Path: 200-299
        if response.ok:
            return response.json()

        # 2. Error Path: Try to extract the clean message from Backend
        try:
            error_data = response.json()
            # Support both 'detail' (FastAPI default) and 'message' (Custom)
            error_msg = (
                error_data.get("detail") or error_data.get("message") or "Unknown error"
            )
        except ValueError:
            # If response isn't JSON (e.g., Nginx 502 Bad Gateway HTML page)
            error_msg = f"Server Error ({response.status_code}): {response.text[:50]}"

        # Raise a clean exception for Streamlit to catch
        raise APIError(error_msg)

    except requests.exceptions.ConnectionError:
        raise APIError("Could not connect to the backend server. Is it running?")
    except requests.exceptions.Timeout:
        raise APIError("Request timed out. The server took too long to respond.")
    except requests.exceptions.RequestException as e:
        # Catch-all for other requests library errors
        raise APIError(f"Communication Error: {str(e)}")
