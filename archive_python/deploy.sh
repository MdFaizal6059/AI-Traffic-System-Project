#!/bin/bash

# TN Traffic AI - Google Cloud Run Automated Deployment Script
# Optimized for GCP Free Tier limits.

# Exit immediately if a command exits with a non-zero status
set -e

# --- Configuration Settings ---
SERVICE_NAME="tn-traffic-ai"
REGION="us-central1"
CPU="1"
MEMORY="512Mi"
MAX_INSTANCES="3"
PORT="7860"

echo "================================================================="
echo "        TN Traffic AI - Google Cloud Run Deployer"
echo "================================================================="

# 1. Verify gcloud installation
if ! command -v gcloud &> /dev/null; then
    echo "Error: gcloud CLI is not installed or not in PATH."
    echo "Please download and install the Google Cloud SDK:"
    echo "https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# 2. Check active GCP account
ACTIVE_ACCOUNT=$(gcloud config get-value account 2>/dev/null)
if [ -z "$ACTIVE_ACCOUNT" ]; then
    echo "Error: No active Google Cloud account found."
    echo "Please authenticate by running: gcloud auth login"
    exit 1
fi
echo "Authenticated as: $ACTIVE_ACCOUNT"

# 3. Check and set GCP Project
CURRENT_PROJECT=$(gcloud config get-value project 2>/dev/null)
if [ -z "$CURRENT_PROJECT" ]; then
    echo "No active Google Cloud Project is set."
    read -p "Enter your Google Cloud Project ID: " PROJECT_ID
    gcloud config set project "$PROJECT_ID"
    CURRENT_PROJECT="$PROJECT_ID"
else
    echo "Active Google Cloud Project: $CURRENT_PROJECT"
    read -p "Deploy to this project? (y/n) [y]: " confirm
    confirm=${confirm:-y}
    if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
        read -p "Enter target Google Cloud Project ID: " PROJECT_ID
        gcloud config set project "$PROJECT_ID"
        CURRENT_PROJECT="$PROJECT_ID"
    fi
fi

# 4. Enable Required GCP APIs
echo "Ensuring required APIs are enabled (run.googleapis.com, artifactregistry.googleapis.com, cloudbuild.googleapis.com)..."
gcloud services enable \
    run.googleapis.com \
    artifactregistry.googleapis.com \
    cloudbuild.googleapis.com \
    secretmanager.googleapis.com

# 5. Build and Deploy
echo "Building Docker container image and deploying to Cloud Run..."
echo "This will upload your code to Cloud Build, build the container, and deploy it."
echo "Service Name: $SERVICE_NAME"
echo "Region:       $REGION"
echo "Specs:        $CPU CPU, $MEMORY RAM, Max Instances: $MAX_INSTANCES"
echo "Port:         $PORT"
echo "-----------------------------------------------------------------"

# Run the deployment command
gcloud run deploy "$SERVICE_NAME" \
    --source . \
    --region "$REGION" \
    --cpu "$CPU" \
    --memory "$MEMORY" \
    --max-instances "$MAX_INSTANCES" \
    --port "$PORT" \
    --allow-unauthenticated

# 6. Success Output
echo "-----------------------------------------------------------------"
echo "Deployment complete!"
echo "-----------------------------------------------------------------"
echo "GCP Free Tier limits have been configured to prevent unexpected costs."
echo "To set environment variables (such as GEMINI_API_KEY), run:"
echo "  gcloud run services update $SERVICE_NAME --set-env-vars GEMINI_API_KEY=YOUR_KEY --region $REGION"
echo "================================================================="
