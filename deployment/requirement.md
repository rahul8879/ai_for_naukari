docker
gcloud ( use this url to download if commond not found https://docs.cloud.google.com/sdk/docs/install-sdk)



docker build --platform linux/amd64 \
  -t genai-class-app:v1 .


docker run -d --name genai-class-container \
  --platform linux/amd64 \
  -p 8181:8080 --env-file .env genai-class-app:v1




code ---> image ----> publish 


export PROJECT_ID="jupyter-last-sheet"
export REGION="asia-south1"
export REPO_NAME="genai-class-repo"
export SERVICE_NAME="genai-class-app"
export IMAGE_NAME="genai-class-app"
export IMAGE_TAG="v1"

gcloud billing accounts list

export BILLING_ACCOUNT="01B271-A1936D-46B5F5"

gcloud services enable run.googleapis.com \
  artifactregistry.googleapis.com iam.googleapis.com \
  iamcredentials.googleapis.com sts.googleapis.com \
  secretmanager.googleapis.com cloudresourcemanager.googleapis.com \
  --project="$PROJECT_ID"
gcloud services list --enabled --project="$PROJECT_ID"


gcloud artifacts repositories create "$REPO_NAME" \
  --repository-format=docker --location="$REGION" \
  --description="Docker repository for GenAI CI/CD demo" \
  --project="$PROJECT_ID"





export PROJECT_ID="jupyter-last-sheet"
export REGION="asia-south1"
export REPO_NAME="genai-class-repo"
export SERVICE_NAME="genai-class-app"
export IMAGE_NAME="genai-class-app"
export IMAGE_TAG="v1"
export IMAGE_URI="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO_NAME}/${IMAGE_NAME}:${IMAGE_TAG}"
echo "$IMAGE_URI"


export RUNTIME_SA="genai-class-runtime"
export RUNTIME_SA_EMAIL="${RUNTIME_SA}@${PROJECT_ID}.iam.gserviceaccount.com"

export SECRET_NAME="genai-class-openai-key"


gcloud iam service-accounts create "$RUNTIME_SA" \
  --display-name="GenAI Demo Runtime" --project="$PROJECT_ID"


