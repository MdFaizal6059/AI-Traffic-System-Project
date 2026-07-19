# Google Cloud Run Deployment Guide (GCP Free Tier)

This guide provides step-by-step instructions for containerizing and deploying the **TN Traffic AI** Gradio application to Google Cloud Run. By utilizing the configurations provided in `deploy.sh` and selecting the appropriate region, you can run this application entirely within the **GCP Free Tier** limits.

---

## 📊 GCP Free Tier Overview for Cloud Run

Google Cloud Run offers a generous free tier that resets monthly. To stay within the free tier, we target the following parameters:
- **Eligible Regions:** `us-central1`, `us-east1`, or `us-west1` (we use `us-central1` by default).
- **Free Quotas (per month):**
  - **Requests:** 2 million free requests.
  - **Compute Time:** 180,000 vCPU-seconds.
  - **Memory:** 360,000 GB-seconds.
- **Resource Constraints (Applied in `deploy.sh`):**
  - **vCPU:** 1 CPU (Allocated only during request processing).
  - **Memory:** 512 MB.
  - **Max Instances:** Limited to `3` to prevent billing spikes in case of traffic surges.

---

## 🛠️ Step 1: Set Up Your Google Cloud Project

1. **Create a GCP Project:**
   - Go to the [Google Cloud Console](https://console.cloud.google.com/).
   - Click the project dropdown in the top-left and select **New Project**.
   - Enter a project name (e.g., `tn-traffic-ai-project`) and copy the generated **Project ID** (you will need this during deployment).

2. **Enable Billing:**
   - Go to the **Billing** section in the Cloud Console.
   - Link a valid billing account to your project. 
   > [!IMPORTANT]
   > Google Cloud requires a billing account linked to the project to use Cloud Build and Cloud Run, even though the resources used will fall under the Free Tier limits.

---

## 💻 Step 2: Install and Configure Google Cloud CLI

1. **Install the gcloud CLI:**
   - **Windows:** Download and run the [Google Cloud CLI Installer](https://dl.google.com/dl/cloudsdk/channels/rapid/GoogleCloudSDKInstaller.exe).
   - **macOS/Linux:** Run the installation script via terminal or download the package from [GCP CLI Documentation](https://cloud.google.com/sdk/docs/install).

2. **Initialize gcloud CLI:**
   Open your terminal (PowerShell, Git Bash, or CMD) and run:
   ```bash
   gcloud init
   ```
   - Follow the prompts to log in to your Google Account.
   - Select your newly created project.

3. **Verify Authentication:**
   ```bash
   gcloud auth login
   ```

---

## 🔑 Step 3: Configure environment variables (Gemini API Key)

The application requires a `GEMINI_API_KEY` to connect to the Gemini API. You can configure this key on Cloud Run using one of the following methods:

### Option A: Standard Environment Variable (Recommended for simplicity)
You can inject the API key directly as an environment variable when updating or deploying the service.
Run the following command after deployment:
```bash
gcloud run services update tn-traffic-ai \
    --set-env-vars GEMINI_API_KEY="YOUR_GEMINI_API_KEY_HERE" \
    --region us-central1
```

### Option B: Cloud Secret Manager (Best practice for security)
1. Enable the Secret Manager API:
   ```bash
   gcloud services enable secretmanager.googleapis.com
   ```
2. Create the secret:
   ```bash
   echo -n "YOUR_GEMINI_API_KEY_HERE" | gcloud secrets create GEMINI_API_KEY --data-file=-
   ```
3. Grant the Cloud Run service account access to the secret:
   ```bash
   # Get the default Compute Engine service account used by Cloud Run
   PROJECT_NUMBER=$(gcloud projects describe $(gcloud config get-value project) --format="value(projectNumber)")
   
   gcloud secrets add-iam-policy-binding GEMINI_API_KEY \
       --member="serviceAccount:${PROJECT_NUMBER}-compute@developer.gserviceaccount.com" \
       --role="roles/secretmanager.secretAccessor"
   ```
4. Update the Cloud Run service to mount the secret:
   ```bash
   gcloud run services update tn-traffic-ai \
       --set-secrets=GEMINI_API_KEY=GEMINI_API_KEY:latest \
       --region us-central1
   ```

---

## 🚀 Step 4: Execute the Deployment

You can deploy using the automated `deploy.sh` script if you have Git Bash, WSL, or a bash terminal, or execute the equivalent commands directly in PowerShell.

### Using Bash (Git Bash / WSL / Linux / macOS)
1. Navigate to the project root:
   ```bash
   cd "/c/Users/acer/OneDrive/문서/New project"
   ```
2. Make the script executable:
   ```bash
   chmod +x deploy.sh
   ```
3. Run the deployment script:
   ```bash
   ./deploy.sh
   ```

### Using Windows PowerShell (Native)
If you do not have a bash terminal installed, run these equivalent PowerShell commands:
```powershell
# Set variables
$env:PROJECT_ID = (gcloud config get-value project)
if (-not $env:PROJECT_ID) {
    $env:PROJECT_ID = Read-Host "Enter your Google Cloud Project ID"
    gcloud config set project $env:PROJECT_ID
}

# Enable required APIs
Write-Host "Enabling APIs..." -ForegroundColor Cyan
gcloud services enable run.googleapis.com `
                       artifactregistry.googleapis.com `
                       cloudbuild.googleapis.com `
                       secretmanager.googleapis.com

# Deploy to Cloud Run
Write-Host "Deploying to Cloud Run..." -ForegroundColor Cyan
gcloud run deploy tn-traffic-ai `
    --source . `
    --region us-central1 `
    --cpu 1 `
    --memory 512Mi `
    --max-instances 3 `
    --port 7860 `
    --allow-unauthenticated
```

---

## 🔗 Step 5: Access and Verify Your App

Once the deployment completes, the CLI will display the Service URL:

```text
Service [tn-traffic-ai] revision [tn-traffic-ai-00001-abc] has been deployed and is serving 100% of traffic.
Service URL: https://tn-traffic-ai-xxxxxx-uc.a.run.app
```

1. Copy the **Service URL** and open it in your browser.
2. Ensure you have added the `GEMINI_API_KEY` (using either Option A or B in Step 3), otherwise the AI orchestration features will throw errors.
3. You can monitor logs and performance using the Google Cloud Run Console.

---

## 🧹 Step 6: Cleaning Up (Optional)

If you need to stop the service or delete the resources to ensure zero potential charges:

1. **Delete the Cloud Run Service:**
   ```bash
   gcloud run services delete tn-traffic-ai --region us-central1
   ```
2. **Clean up Docker Images in Artifact Registry:**
   Go to the Google Cloud Console -> **Artifact Registry** -> delete the repositories created for `tn-traffic-ai`.
