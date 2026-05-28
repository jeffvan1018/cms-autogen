import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from google import genai
from google.genai import types

app = FastAPI(
    title="Gemini Image Description API",
    description="A microservice to generate descriptive captions/alt text for uploaded images using Gemini 2.5 Flash."
)

def get_client():
    # USE_VERTEX_AI defaults to true
    use_vertex = os.getenv("USE_VERTEX_AI", "true").lower() in ("true", "1", "yes")
    if use_vertex:
        # Vertex AI mode: standard google-genai client automatically discovers Application Default Credentials (ADC).
        # This mode does not require or check for a GEMINI_API_KEY.
        project = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION") or os.getenv("GOOGLE_CLOUD_REGION") or "us-central1"
        return genai.Client(vertexai=True, project=project, location=location)
    else:
        # Standard Developer API mode looks for GEMINI_API_KEY env var
        if not os.getenv("GEMINI_API_KEY"):
            raise HTTPException(
                status_code=500, 
                detail="GEMINI_API_KEY environment variable is not set. Please set it for standard Developer API fallback."
            )
        return genai.Client()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/describe-image")
async def describe_image(file: UploadFile = File(...)):
    # Validate mime type is an image
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid image.")

    try:
        image_bytes = await file.read()
        client = get_client()

        # Use the efficient gemini-2.5-flash model
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=file.content_type
                ),
                "Generate a highly descriptive text for this image suitable for alt text and CMS image gallery descriptions. Focus on subjects, colors, layout, and mood. Keep it natural. Do NOT include any conversational introduction, preamble, introductory remarks, or concluding thoughts."
            ],
            config=types.GenerateContentConfig(
                system_instruction="You are an automated CMS backend image analyzer. You must generate ONLY the direct description content. You MUST NOT include any conversational filler, intro, or wrap-up (such as 'Here are...', 'Based on...', 'Sure...', or 'These are...') under any circumstances."
            )
        )

        if not response or not response.text:
            raise HTTPException(status_code=500, detail="Gemini failed to generate a response.")

        return {"description": response.text}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image with Gemini: {str(e)}")
