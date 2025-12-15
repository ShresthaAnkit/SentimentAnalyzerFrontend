# connection.py
import streamlit as st
import time
import requests
from config import settings


def _is_backend_healthy():
    """Private helper to check connection."""
    try:
        # Fast timeout (1s) so the UI doesn't freeze while checking
        response = requests.get(f"{settings.BACKEND_URL}/health", timeout=1)
        return response.status_code == 200
    except Exception:
        return False


def _show_blocking_overlay():
    """Injects the CSS/HTML for the blur screen."""
    st.markdown(
        """
        <style>
        .connection-overlay {
            position: fixed;
            top: 0; left: 0; width: 100vw; height: 100vh;
            color:black;
            background-color: rgba(255, 255, 255, 0.8); /* White blur looks cleaner */
            backdrop-filter: blur(5px);
            z-index: 9999;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            pointer-events: all; /* Blocks all clicks behind it */
        }
        .connection-box {
            background: white;
            padding: 40px;
            border-radius: 12px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            text-align: center;
            border: 1px solid #e0e0e0;
        }
        .loader {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #ff4b4b; /* Streamlit Red */
            border-radius: 50%;
            width: 40px; height: 40px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        </style>
        
        <div class="connection-overlay">
            <div class="connection-box">
                <h2 style="margin:0;">📡 Connecting...</h2>
                <p style="color: #666;">Establishing link to AI Backend</p>
                <div class="loader"></div>
            </div>
        </div>
    """,
        unsafe_allow_html=True,
    )


def require_backend():
    """
    Call this at the VERY TOP of your app.
    If backend is down, it shows the overlay and stops execution.
    """
    if not _is_backend_healthy():
        _show_blocking_overlay()
        time.sleep(2)  # Wait a bit before retrying (prevents flickering)
        st.rerun()  # Restart the script to check again

    # If we get here, the backend is healthy!
    # The script continues running normally.
