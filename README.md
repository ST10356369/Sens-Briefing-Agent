
# AI Multimodal Interviewer

A minimal Gradio app that interviews users via text, audio (mic), or video (webcam), calls Google GenAI v1, and displays Emotional Analysis + Next Question. Cloud Run-ready.

## Features
- Text, Audio (mic), Video (webcam) inputs with friendly errors.
- Google GenAI v1 (`from google import genai`) with configurable model (`MODEL_NAME`).
- System instruction included in `contents`; continuity via “The AI previously asked: …”.
- Parses output into Emotional Analysis (right panel) and Next Question (chat).
- Container-ready; use Cloud Run `PORT`.

## Environment
- AI_API_KEY: required.
- MODEL_NAME: defaults to gemini-3-flash-preview.
- PORT: defaults to 8080. (For Local Testing)

Copy env template (Windows):
```powershell
copy .env.example .env
notepad .env
```

## Local Run (Windows)
```powershell
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
python app.py
deactivate
```

## Local Run (macOS/Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
deactivate
```

## Docker
```bash
docker build -t gradio-interviewer:latest .
docker run -e AI_API_KEY=YOUR_KEY -p 8080:8080 gradio-interviewer:latest
```

## Cloud Run
```bash
gcloud services enable run.googleapis.com cloudbuild.googleapis.com
gcloud builds submit --tag gcr.io/PROJECT_ID/gradio-interviewer:latest
gcloud run deploy gradio-interviewer \
  --image gcr.io/PROJECT_ID/gradio-interviewer:latest \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --set-env-vars AI_API_KEY=YOUR_KEY,MODEL_NAME=gemini-3-flash-preview
```

## Troubleshooting
- 429 / RESOURCE_EXHAUSTED: rate limit or quota. Wait and retry; enable billing; or switch project.

## Notes
- Change the model via .env (MODEL_NAME=) or edit DEFAULT_MODEL in app.py.
- Keep share=False in production. Cloud Run provides PORT.
- Optional health: root serves the UI; add a /healthz endpoint via FastAPI if needed.