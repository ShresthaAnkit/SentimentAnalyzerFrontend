import streamlit as st
from api_calls import (
    preprocess_text,
    get_available_models,
    register_model,
    analyze_text,
)
from exceptions import APIError
from schemas import PreprocessRequest
from connection_test import require_backend

# ---- PAGE CONFIG ----
st.set_page_config(page_title="Sentiment Analysis", layout="wide", page_icon="⚡")

require_backend()

# ---- SESSION STATE INITIALIZATION ----
if "processed_text" not in st.session_state:
    st.session_state["processed_text"] = ""
if "analysis_result" not in st.session_state:
    st.session_state["analysis_result"] = None

st.title("⚡ Sentiment Analysis App")

# ==========================================
# 1. MODEL MANAGEMENT (Register New Models)
# ==========================================
with st.expander("⚙️ Model Management (Register Hugging Face Models)", expanded=False):
    st.caption("Add a new model from Hugging Face to the available list.")

    col_reg_input, col_reg_btn = st.columns([3, 1])

    with col_reg_input:
        new_model_id = st.text_input(
            "Hugging Face Model ID",
            placeholder="e.g., distilbert-base-uncased-finetuned-sst-2-english",
        )

    with col_reg_btn:
        st.write("")  # Vertical spacer to align button
        st.write("")
        if st.button("➕ Register Model", use_container_width=True):
            if new_model_id.strip():
                with st.spinner(f"Registering {new_model_id}..."):
                    try:
                        reg_response = register_model(new_model_id)                        
                        st.success(reg_response.get("message", "Model registration initiated."))
                    except APIError as e:
                        st.error(f"⚠️ {str(e)}")
            else:
                st.warning("Please enter a valid Model ID.")

st.markdown("---")

# ==========================================
# 2. PREPROCESSING WORKFLOW
# ==========================================
col_input, col_arrow, col_output = st.columns([1, 0.1, 1])

with col_input:
    st.subheader("1️⃣ Input Text")
    input_text = st.text_area(
        "Raw Input:",
        height=200,
        placeholder="Type or paste text here…",
    )

    # Preprocessing Options
    st.write(" **Preprocessing Options:**")
    c1, c2, c3 = st.columns(3)
    with c1:
        lowercase = st.checkbox("Lowercase", value=True)
    with c2:
        remove_punctuations = st.checkbox("Remove Punctuation", value=True)
    with c3:
        remove_stopwords = st.checkbox("Remove Stopwords", value=False)

    # SUBMIT BUTTON FOR PREPROCESSING
    if st.button("⬇️ Preprocess & Update", use_container_width=True, type="primary"):
        if input_text.strip():
            with st.spinner("Processing..."):
                try:
                    result = preprocess_text(
                        PreprocessRequest(
                            text=input_text,
                            lowercase=lowercase,
                            remove_punctuations=remove_punctuations,
                            remove_stopwords=remove_stopwords,
                        )
                    )
                    st.session_state["processed_text"] = result
                except APIError as e:
                    st.error(f"❌ Preprocess Failed: {str(e)}")
                except Exception as e:
                    st.exception(f"An unexpected error occurred: {str(e)}")
        else:
            st.warning("Please enter text first.")
            st.session_state["processed_text"] = ""

with col_arrow:
    # Vertically align the arrow
    st.write("")
    st.write("")
    st.write("")
    st.write("")
    st.markdown("<h3 style='text-align: center;'>👉</h3>", unsafe_allow_html=True)

with col_output:
    st.subheader("2️⃣ Processed Text")
    st.text_area(
        "Ready for analysis:",
        value=st.session_state["processed_text"],
        height=250,
        disabled=True,  # Make it read-only
    )

st.markdown("---")

# ==========================================
# 3. ANALYSIS SECTION
# ==========================================
st.subheader("3️⃣ Sentiment Analysis")

# Layout for analysis controls
col_model_select, col_analyze_btn = st.columns([3, 1])

# Fetch latest models (will update after registration thanks to st.rerun)
try:
    available_models = get_available_models()
except APIError as e:
    st.error(f"⚠️ Failed to fetch models: {str(e)}")
    available_models = []

with col_model_select:
    model_choice = st.selectbox(
        "Select a Model:",
        available_models,
        help="Choose a registered model for inference.",
    )

with col_analyze_btn:
    st.write("")  # Spacing
    st.write("")
    analyze_clicked = st.button("🚀 Run Analysis", use_container_width=True)

# Logic for Analysis
if analyze_clicked:
    st.session_state["analysis_result"] = None
    txt_to_analyze = st.session_state["processed_text"]

    # Fallback: if user didn't preprocess, try using raw text
    if not txt_to_analyze and input_text:
        st.info("Using raw text since no processed text was found.")
        txt_to_analyze = input_text

    if txt_to_analyze:
        with st.spinner(f"Analyzing with {model_choice}..."):
            try:
                response = analyze_text(model_choice, txt_to_analyze)
                st.session_state["analysis_result"] = response
            except APIError as e:
                st.error(f"❌ Analysis Failed: {str(e)}")
            except Exception as e:
                st.exception(f"An unexpected error occurred: {str(e)}")
    else:
        st.warning("Input text is empty.")

# ==========================================
# 4. RESULTS DISPLAY
# ==========================================
if st.session_state["analysis_result"]:
    st.markdown("### 📊 Results")

    # You can customize this based on what your API returns (JSON/List/Dict)
    result_data = st.session_state["analysis_result"]

    # Example: Pretty print JSON or create metrics
    st.json(result_data)

    # Example: If your API returns [{'label': 'POSITIVE', 'score': 0.99}]
    if isinstance(result_data, list) and len(result_data) > 0:
        try:
            top_result = result_data[0]
            if isinstance(top_result, list):
                top_result = top_result[0]  # Handle nested lists

            lbl = top_result.get("label", "Unknown")
            score = top_result.get("score", 0)

            st.metric(label="Sentiment", value=lbl, delta=f"{score:.2%}")
        except APIError as e:
            st.error(f"⚠️ {str(e)}")
        except Exception as e:
            st.exception(
                f"An unexpected error occurred while displaying results: {str(e)}"
            )
