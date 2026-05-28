# Automated Image Description CMS

This is a premium, modern, local-first Content Management System featuring automated image analysis and description generation. 

It orchestrates **Strapi** (customized for an image gallery), **n8n** (code-first workflow automation), and a **FastAPI Python Microservice** that leverages Google's `google-genai` SDK to describe uploaded images using Gemini.

---

## Architecture Overview

```
[User Uploads Image] ──> [Strapi CMS (GalleryItem)]
                              │
                              ▼ (Lifecycle afterCreate)
                     [n8n Webhook Endpoint]
                              │
                              ▼ (Fetch original image)
                     [Fetch binary from Strapi]
                              │
                              ▼ (POST /describe-image)
                     [Python Gemini API]
                              │ (google-genai call using Developer API or Vertex AI)
                              ▼
                     [Gemini 2.5 Flash]
                              │
                              ▼ (Return description text)
                     [n8n HTTP Node]
                              │
                              ▼ (PUT /api/gallery-items/:id)
                     [Update Strapi description field]
```

---

## Directory Structure

```
.
├── apps/
│   ├── strapi-gallery/        # Customized Strapi v4 application
│   │   ├── config/            # Core database & server configs
│   │   ├── src/
│   │   │   ├── api/           # GalleryItem Content-Type & hooks
│   │   │   └── index.js       # Auto-permissions bootstrapper
│   │   └── Dockerfile
│   │
│   ├── n8n/                   # n8n environment & definitions
│   │   └── workflows/         # Auto-imported workflow JSON
│   │       └── image_analysis_flow.json
│   │
│   └── gemini-api/            # FastAPI description microservice
│       ├── app/
│       │   ├── main.py        # Dual standard-key & Vertex AI modes
│       │   └── test_main.py   # Pytest suite with mock SDK
│       └── Dockerfile
│
├── docker-compose.yml         # Local development orchestrator
├── .env.example               # Config template
└── README.md                  # This file
```

---

## Getting Started

### 1. Prerequisites
- **Docker** and **Docker Compose** installed on your system.
- One of the following Google GenAI authentications:
  - **Option A (Enterprise/Keyless - Recommended):** A Google Cloud Project with the Vertex AI API enabled and Google Cloud SDK (`gcloud` CLI) installed on your host.
  - **Option B (Developer API):** A Gemini Developer API Key (from Google AI Studio).

### 2. Configuration
Copy the `.env.example` file to `.env`:
```bash
cp .env.example .env
```

#### Option A: Vertex AI with Application Default Credentials (ADC)
1. Run the following command on your host machine to generate local ADC credentials:
   ```bash
   gcloud auth application-default login
   ```
2. Open `.env` and configure:
   ```env
   USE_VERTEX_AI=true
   GOOGLE_CLOUD_PROJECT=your-gcp-project-id
   ```
The docker-compose configuration will automatically mount your local `~/.config/gcloud` folder into the `gemini-api` container to authenticate securely and keylessly.

#### Option B: Gemini Developer API Key Fallback
Open `.env` and configure:
```env
USE_VERTEX_AI=false
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

### 3. Spin Up the Cluster
Run the following command to build and launch all services in the background:
```bash
docker-compose up -d --build
```

On start:
- **PostgreSQL** initializes the database.
- **Strapi** runs database migrations, compiles the admin panel, and programmatically grants standard `Public` role permissions to `find`, `findOne`, and `update` gallery-items (ensuring zero-configuration setup).
- **n8n** starts up and automatically imports the image description workflow from `apps/n8n/workflows/image_analysis_flow.json`.
- **gemini-api** starts up the FastAPI server on port `8000`.

---

## Verification Guide

1. **Access Strapi Admin:**
   - Go to [http://localhost:1337/admin](http://localhost:1337/admin).
   - Create your administrator account.
2. **Access n8n Dashboard:**
   - Go to [http://localhost:5678](http://localhost:5678).
   - You should see the **Image Analysis Flow** active and loaded.
3. **Upload an Image:**
   - In Strapi, go to the Content Manager, select **GalleryItem**, and click **Add New Entry**.
   - Fill in a **Title** (e.g., "Beautiful Landscape") and upload an image into the **image** field.
   - Click **Save**.
4. **Behold the Automation:**
   - The Strapi lifecycle hook instantly notifies n8n.
   - n8n downloads the image, forwards it to the Python microservice, gets the Gemini description, and updates the Strapi entry.
   - Refresh the page in Strapi; the **description** field will be beautifully filled out by Gemini!
