# SportShield - AI Media Provenance & Piracy Detection Graph

SportShield is a hackathon-ready prototype for sports organizations that need to register official media, fingerprint it with computer vision AI, detect copied or edited reposts, visualize spread, and generate evidence-style reports for review or takedown action.

## Problem

Sports clips, player photos, broadcast snippets, thumbnails, reels, and promotional content are valuable. They are often stolen, cropped, resized, compressed, watermarked, color-edited, clipped from videos, or reposted on unauthorized platforms. Basic file hashes fail after small edits, and manual monitoring is slow.

## Solution Overview

SportShield provides:

- Official asset registry for images and videos.
- SHA-256 checksums, perceptual hashes, and computer vision AI embeddings.
- OpenCV keyframe extraction for videos.
- C2PA-inspired provenance manifests with simulated signatures.
- Simulated internet/social scanning with edited sample reposts.
- Hybrid piracy confidence scoring.
- Google Gemini evidence analyst using `gemini-2.5-flash-lite`.
- Interactive propagation graph.
- Evidence reports for media/legal teams.
- Google Cloud Run deployment support.

## Evaluation Alignment

- Technical Merit: FastAPI backend, React frontend, OpenCV/Pillow/imagehash, Gemini API, Docker, Cloud Run readiness, local/cloud storage modes, caching, safe fallbacks.
- User Experience: Sidebar product flow, dashboard metrics, evidence details, graph, status pages, accessible severity badges.
- Alignment With Cause: Built for sports rights owners, broadcasters, leagues, and teams protecting official media.
- Innovation: Two-layer AI architecture combining visual similarity detection with Gemini-generated legal/media explanations and graph-based propagation intelligence.

## Two-Layer AI Architecture

### A. Computer Vision AI Layer

Simple hashes only detect exact copies. SportShield also uses perceptual hashes and local computer vision embeddings to detect visual similarity after modifications. Every official image and video keyframe is converted into an AI visual fingerprint. Suspicious posts are converted into embeddings and compared using cosine similarity.

This helps detect copied sports media even when it is cropped, resized, compressed, watermarked, color-edited, blurred, converted into a thumbnail, or clipped from a video.

Backend service: `backend/app/services/ai_engine.py`

### B. Google AI Gemini Layer

Gemini is used as the AI Evidence Analyst and Media Risk Explanation Engine. It receives structured detection signals only after a suspicious match is found, then returns:

- Risk category: Low, Medium, High, Critical
- Human-readable explanation
- Suggested action
- Evidence summary for reports

Primary model:

```bash
GEMINI_MODEL=gemini-2.5-flash-lite
```

Optional report model:

```bash
GEMINI_REPORT_MODEL=gemini-2.5-flash
```

Backend service: `backend/app/services/gemini_service.py`

## Hybrid Confidence Formula

SportShield exposes the scoring breakdown in the API and UI:

- 45% computer vision AI visual similarity
- 20% perceptual hash similarity
- 15% OpenCV/video keyframe matching
- 10% provenance/platform authorization check
- 10% Gemini-assisted risk interpretation

## Tech Stack

Backend:

- Python, FastAPI, SQLite
- OpenCV, Pillow, imagehash, NumPy
- Google Gemini API through Google AI Studio
- Docker and Google Cloud Run ready

Frontend:

- React, Vite
- React Flow
- Lucide icons
- Dashboard, scan workflow, detection details, graph, reports, AI/cloud status

Cloud:

- Backend: Google Cloud Run
- Frontend: Firebase Hosting or Cloud Run
- Gemini: Google AI Studio API key
- Optional: Google Cloud Storage, Firestore, Secret Manager

## Local Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```

The frontend expects the backend at `http://localhost:8000`. To change it:

```bash
VITE_API_BASE=https://YOUR_BACKEND_URL npm run build
```

## Google AI Studio Gemini Setup

1. Open Google AI Studio.
2. Create an API key.
3. Set the key only on the backend environment.

Windows PowerShell:

```powershell
$env:GEMINI_API_KEY="YOUR_KEY"
$env:GEMINI_MODEL="gemini-2.5-flash-lite"
$env:GEMINI_REPORT_MODEL="gemini-2.5-flash"
```

macOS/Linux:

```bash
export GEMINI_API_KEY="YOUR_KEY"
export GEMINI_MODEL="gemini-2.5-flash-lite"
export GEMINI_REPORT_MODEL="gemini-2.5-flash"
```

Never put `GEMINI_API_KEY` in frontend code.

## Free-Tier and Cost-Safe Design

- Uses Google AI Studio Gemini API Free Tier.
- Calls Gemini only after a suspicious visual match is detected.
- Caches Gemini responses for repeated detection signals.
- Uses short structured JSON prompts.
- Falls back to local template explanations if the key is missing or quota fails.
- Heavy production usage may require billing.

The app visibly shows:

- Gemini configured
- Gemini free-tier mode
- Gemini unavailable / fallback mode

## Environment Variables

```bash
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash-lite
GEMINI_REPORT_MODEL=gemini-2.5-flash
GOOGLE_CLOUD_PROJECT=
GOOGLE_CLOUD_REGION=us-central1
CLOUD_STORAGE_BUCKET=
USE_GCS=false
USE_FIRESTORE=false
APP_ENV=local
```

## Demo Flow

1. Open the app.
2. Open AI Status and Cloud Status.
3. Show Gemini status and model `gemini-2.5-flash-lite`.
4. Upload an official sports image or video.
5. Show SHA-256, perceptual hash, CV embedding, and provenance manifest.
6. Run Simulated Internet Scan.
7. The seed generator creates resized, cropped, blurred, compressed, watermarked, and color-edited suspicious copies.
8. Review unauthorized detections in the table.
9. Open Detection Details.
10. Show Computer Vision AI Analysis and Gemini Risk Explanation.
11. Open Propagation Graph.
12. Generate an evidence report.
13. Explain Cloud Run deployment and future scalability.

## Google Cloud Deployment

### Backend on Cloud Run

```bash
gcloud auth login
gcloud config set project PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com
cd backend
gcloud builds submit --tag gcr.io/PROJECT_ID/sportshield-backend
gcloud run deploy sportshield-backend \
  --image gcr.io/PROJECT_ID/sportshield-backend \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars APP_ENV=cloud,GEMINI_MODEL=gemini-2.5-flash-lite,GEMINI_REPORT_MODEL=gemini-2.5-flash,GOOGLE_CLOUD_PROJECT=PROJECT_ID,GOOGLE_CLOUD_REGION=us-central1,USE_GCS=false,USE_FIRESTORE=false
```

Add `GEMINI_API_KEY` as a Cloud Run environment variable or use Secret Manager for a deployed hackathon demo.

### Frontend

Firebase Hosting:

```bash
cd frontend
npm install
VITE_API_BASE=https://YOUR_CLOUD_RUN_URL npm run build
firebase init hosting
firebase deploy
```

Cloud Run can also host the frontend Dockerfile if preferred.

## Cloud Architecture

- React frontend for operators and judges.
- FastAPI backend on Google Cloud Run.
- Gemini API through Google AI Studio API key.
- Local SQLite metadata for demo mode.
- Optional Firestore for cloud metadata.
- Local filesystem media for demo mode.
- Optional Google Cloud Storage for uploaded media.
- Cloud Run environment variables or Secret Manager for secrets.

## API Endpoints

- `POST /assets/upload`
- `GET /assets`
- `GET /assets/{asset_id}`
- `GET /assets/{asset_id}/manifest`
- `POST /scan/run`
- `GET /scan/results`
- `GET /scan/results/{result_id}`
- `GET /graph/{asset_id}`
- `POST /reports/{asset_id}`
- `GET /ai/status`
- `GET /ai/gemini-status`
- `GET /cloud/status`

## Security and Privacy

- Uploaded file types are validated.
- File size is limited for demo safety.
- SHA-256 hashes are generated.
- Gemini API key is never exposed to the frontend.
- Computer vision similarity runs server-side.
- Gemini receives structured detection signals for explanation and evidence generation.
- Raw local filesystem paths are not exposed in normal frontend responses.

## Performance and Scalability

- Embeddings are cached.
- Gemini explanations are cached.
- Fingerprints are not recomputed unless media changes.
- Batch scanning is used for sample posts.
- The architecture can scale to Cloud Storage, Firestore, Pub/Sub background scanning, Vertex AI embeddings, vector databases, distributed crawlers, and automated takedown workflows.

## Limitations

- The provenance manifest is C2PA-inspired and not a real C2PA certificate.
- Social scanning is simulated with local sample posts.
- The default CV embedding is a cost-safe local OpenCV fallback rather than a large CLIP model.
- PDF export is represented by JSON export in the prototype UI.

## Future Scope

- Real C2PA signing and verification
- Real social platform crawler integrations
- Live broadcast stream monitoring
- Automated takedown notice generation
- Athlete face/logo misuse detection
- Multilingual legal report generation using Gemini
- Blockchain timestamping for proof of ownership
- Rights marketplace integration
- Enterprise dashboard for leagues and broadcasters
- Pub/Sub event-based scanning pipeline
- Vertex AI scalable embedding service

## Why This Is More Than Upload-and-Compare

SportShield combines official provenance, robust AI fingerprints, video keyframe intelligence, license/platform authorization checks, Gemini-generated evidence language, and a propagation graph. The result is a media intelligence workflow that helps sports organizations understand not only whether content was copied, but why it matters and how it spread.
