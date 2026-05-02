from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
import json
from text_extractor import extract_text
from llm_service import generate_recommendations
import uvicorn
import os

app = FastAPI(title="CareerPilot AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Welcome to CareerPilot AI API"}

@app.post("/analyze-resume")
async def analyze_resume(
    resume: UploadFile = File(...),
    user_profile: str = Form("{}"),
    job_listings: str = Form("[]"),
    search_filters: str = Form("{}"),
    use_groq: bool = Form(True)
):
    try:
        # Parse JSON inputs
        user_profile_data = json.loads(user_profile)
        job_listings_data = json.loads(job_listings)
        search_filters_data = json.loads(search_filters)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON format in form data: {str(e)}")

    # Extract text from resume
    try:
        file_bytes = await resume.read()
        resume_text = extract_text(file_bytes, resume.filename)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error extracting text from resume: {str(e)}")

    if not resume_text:
         raise HTTPException(status_code=400, detail="Could not extract text from the provided file.")

    # Call LLM Service
    try:
        # Override to False if Groq API key is not set to allow local fallback automatically
        if use_groq and not os.environ.get("GROQ_API_KEY"):
            use_groq = False

        recommendations = generate_recommendations(
            resume_text=resume_text,
            user_profile=user_profile_data,
            job_listings=job_listings_data,
            search_filters=search_filters_data,
            use_groq=use_groq
        )
        return recommendations
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
