# AI Multimodal Interviewer

A minimal Gradio app that interviews users via text, audio (mic), or video (webcam), calls Google GenAI v1, and displays Emotional Analysis + Next Question. Cloud Run-ready.

## Features
- Text, Audio (mic), Video (webcam) inputs with size checks and friendly errors.
- Google GenAI v1 (from google import genai) default model gemini-3-flash-preview (configurable).
- System instruction included verbatim in contents; continuity via “The AI previously asked: …”.
- Parses model output into Emotional Analysis (right panel) and Next Question (chat).
- Resets inputs after submit; basic retries + file processing polling.
- Binds to 0.0.0.0:$PORT for Cloud Run.

## Config
- GOOGLE_API_KEY (primary) or GEMINI_API_KEY (fallback).
- MODEL_NAME to override default model.
- PORT default 8080.

## Local Run (Windows, with .venv)
```powershell
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
copy .env.example .env
notepad .env    # set GOOGLE_API_KEY
python app.py
# To deactivate later:
deactivate
```

## Local Run (macOS/Linux, with .venv)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and set GOOGLE_API_KEY
python app.py
# To deactivate later:
deactivate
```

## Docker
```bash
docker build -t gradio-interviewer:latest .
docker run -e GOOGLE_API_KEY=YOUR_KEY -p 8080:8080 gradio-interviewer:latest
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
  --set-env-vars GOOGLE_API_KEY=YOUR_KEY
```

## Notes
- Change the model via .env (MODEL_NAME=) or edit DEFAULT_MODEL in app.py.
- Keep share=False in production. Cloud Run provides PORT.
- Optional health: root serves the UI; add a /healthz endpoint via FastAPI if needed.
# AI Multimodal Interviewer

A minimal Gradio app that interviews users via text, audio (mic), or video (webcam), calls Google GenAI v1, and displays Emotional Analysis + Next Question. Cloud Run-ready.

## Features
- Text, Audio (mic), Video (webcam) inputs with size checks and friendly errors.
- Google GenAI v1 (`from google import genai`) default model `gemini-3-flash-preview` (configurable).
- System instruction included verbatim in `contents`; continuity via “The AI previously asked: …”.
- Parses model output into Emotional Analysis (right panel) and Next Question (chat).
- Resets inputs after submit; basic retries + file processing polling.
- Binds to `0.0.0.0:$PORT` for Cloud Run.

## Config
- `GOOGLE_API_KEY` (primary) or `GEMINI_API_KEY` (fallback).
- `MODEL_NAME` to override default model.
- `PORT` default `8080`.

## Local Run (Windows, with .venv)
```powershell
python -m venv .venv
. .venv/Scripts/activate
pip install -r [requirements.txt](http://_vscodecontentref_/12)
copy .env.example .env
notepad .env    # set GOOGLE_API_KEY
python [app.py](http://_vscodecontentref_/13)
# To deactivate later:
deactivate