# SENTRYX — AI Security Operations Center

A real-time dashboard for detecting and preventing sensitive data leakage in LLM systems.

## Features

* Prompt risk scoring
* PII & API key detection
* Threat classification
* Interactive SOC-style dashboard
* Live analytics with Plotly

## Tech Stack

* FastAPI (backend)
* Streamlit (frontend)
* Plotly (visualization)

## How to Run

### 1. Install dependencies

pip install -r requirements.txt

### 2. Start backend

uvicorn backend.server:app --reload --port 7860

### 3. Start dashboard

streamlit run dashboard/Dashboard.py

## Notes

* Backend must run before dashboard
* Default API runs on localhost:7860
