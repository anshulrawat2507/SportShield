#!/usr/bin/env bash
set -euo pipefail

: "${GOOGLE_CLOUD_PROJECT:?Set GOOGLE_CLOUD_PROJECT first}"
: "${GOOGLE_CLOUD_REGION:=us-central1}"
: "${GEMINI_MODEL:=gemini-2.5-flash-lite}"
: "${GEMINI_REPORT_MODEL:=gemini-2.5-flash}"

gcloud config set project "$GOOGLE_CLOUD_PROJECT"
gcloud builds submit --tag "gcr.io/$GOOGLE_CLOUD_PROJECT/sportshield-backend" .
gcloud run deploy sportshield-backend \
  --image "gcr.io/$GOOGLE_CLOUD_PROJECT/sportshield-backend" \
  --region "$GOOGLE_CLOUD_REGION" \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars "APP_ENV=cloud,GEMINI_MODEL=$GEMINI_MODEL,GEMINI_REPORT_MODEL=$GEMINI_REPORT_MODEL,GOOGLE_CLOUD_PROJECT=$GOOGLE_CLOUD_PROJECT,GOOGLE_CLOUD_REGION=$GOOGLE_CLOUD_REGION,USE_GCS=${USE_GCS:-false},USE_FIRESTORE=${USE_FIRESTORE:-false},CLOUD_STORAGE_BUCKET=${CLOUD_STORAGE_BUCKET:-}"
