# CareerPilot AI

CareerPilot AI is the intelligent career assistant for students and freshers. This backend service is built with FastAPI and provides an API to process dynamic resume uploads (PDF, DOCX), extract text, and match the user's profile against provided job listings.

## Features (Version 1)
- **Resume Parsing**: Upload a `.pdf` or `.docx` file and extract text automatically.
- **Role Inference**: Recommends the top target roles based on the resume content.
- **Job Matching**: Ranks the provided jobs by relevance and fit score using an LLM.
- **Skill Gap Analysis**: Identifies missing skills for the top matched roles.
- **Dual AI Mode**: Set `use_groq=true` to use the Groq API (fast LLM), or `false` to fallback to a deterministic local mode.

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables**
   Create a `.env` file in the root directory. If you want to use Groq, add your API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

3. **Run the Server**
   ```bash
   uvicorn main:app --reload
   ```
   The API will be available at `http://localhost:8000`. You can access the auto-generated Swagger UI at `http://localhost:8000/docs`.

## API Usage

### `POST /analyze-resume`

Analyzes a resume and returns job recommendations.

**Request Form Data:**
- `resume` (File): The `.pdf` or `.docx` file to upload.
- `user_profile` (String): A JSON string containing user details (e.g., location preferences).
- `job_listings` (String): A JSON string containing an array of available job listings.
- `search_filters` (String): A JSON string for specific search parameters.
- `use_groq` (Boolean): Defaults to `true`. If `false` or if `GROQ_API_KEY` is not set, the API will use the local fallback mode.

**Response format (JSON):**
```json
{
  "user_summary": { ... },
  "skill_gap": { ... },
  "job_recommendations": [ ... ],
  "next_actions": [ ... ]
}
```
