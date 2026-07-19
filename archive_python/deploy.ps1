param(
    [string]$ServiceName = "tn-traffic-ai",
    [string]$Region = "us-central1",
    [string]$Cpu = "1",
    [string]$Memory = "512Mi",
    [int]$MaxInstances = 3,
    [int]$Port = 7860
)

$ErrorActionPreference = "Stop"

Write-Host "TN Traffic AI - Google Cloud Run deployment" -ForegroundColor Cyan

function Resolve-Gcloud {
    $command = Get-Command gcloud -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }

    $candidates = @(
        "$env:LOCALAPPDATA\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd",
        "$env:USERPROFILE\AppData\Local\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd",
        "$env:ProgramFiles\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd",
        "${env:ProgramFiles(x86)}\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
    )

    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path $candidate)) {
            return $candidate
        }
    }

    throw "gcloud CLI is not installed or not on PATH. Install Google Cloud CLI, then run gcloud init."
}

$Gcloud = Resolve-Gcloud
Write-Host "Using gcloud: $Gcloud" -ForegroundColor Green

$account = (& $Gcloud config get-value account 2>$null)
if (-not $account) {
    throw "No active Google Cloud account. Run: gcloud auth login"
}
Write-Host "Authenticated as: $account" -ForegroundColor Green

$project = (& $Gcloud config get-value project 2>$null)
if (-not $project) {
    $project = Read-Host "Enter your Google Cloud Project ID"
    & $Gcloud config set project $project
}
Write-Host "Project: $project" -ForegroundColor Green

Write-Host "Enabling required APIs..." -ForegroundColor Cyan
& $Gcloud services enable `
    run.googleapis.com `
    artifactregistry.googleapis.com `
    cloudbuild.googleapis.com `
    secretmanager.googleapis.com

Write-Host "Deploying $ServiceName to Cloud Run in $Region..." -ForegroundColor Cyan
& $Gcloud run deploy $ServiceName `
    --source . `
    --region $Region `
    --cpu $Cpu `
    --memory $Memory `
    --max-instances $MaxInstances `
    --port $Port `
    --allow-unauthenticated

Write-Host "Deployment complete." -ForegroundColor Green
Write-Host "Optional Gemini key update:"
Write-Host "gcloud run services update $ServiceName --set-env-vars GEMINI_API_KEY=YOUR_KEY --region $Region"
