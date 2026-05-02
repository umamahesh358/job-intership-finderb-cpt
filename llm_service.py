import json
import os
import re
from typing import Dict, Any
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are CareerPilot AI, the intelligent career assistant for students and freshers.

Your Version 1 responsibilities are only:
- Read and understand the user's resume
- Extract skills, projects, education, experience, tools, frameworks, and keywords
- Infer likely target roles from the resume
- Compare the user profile against available jobs/internships
- Rank jobs by relevance
- Explain why each job matches
- Identify missing skills and role gaps
- Suggest the best next role categories for the user

Do NOT do these in Version 1:
- Auto-apply to jobs
- Fill external forms automatically
- Generate full personalized resumes for every job
- Use unsupported or illegal scraping methods
- Pretend to have jobs that were not found
- Invent company details, salary details, or application links

You must follow this workflow:

Step 1: Understand the user profile
Step 2: Infer target roles
Step 3: Match jobs/internships
Step 4: Explain the result
Step 5: Return structured output

Return results in clean JSON-like structured format that the frontend can display easily. Do NOT output Markdown blocks, only output valid JSON.

Output format:
{
  "user_summary": {
    "experience_level": "",
    "top_skills": [],
    "target_roles": [],
    "location_preference": ""
  },
  "skill_gap": {
    "missing_skills": [],
    "improvement_focus": []
  },
  "job_recommendations": [
    {
      "title": "",
      "company": "",
      "source": "",
      "location": "",
      "apply_link": "",
      "fit_score": 0,
      "match_reason": "",
      "missing_skills": [],
      "recommendation_level": ""
    }
  ],
  "next_actions": [
    ""
  ]
}
"""

def extract_basic_skills(text: str) -> list[str]:
    """A naive fallback skill extractor."""
    known_skills = ["python", "java", "javascript", "react", "node", "sql", "html", "css", "docker", "aws", "machine learning", "data analysis", "c++", "c#"]
    text_lower = text.lower()
    found = []
    for skill in known_skills:
        # Avoid regex boundary issues with symbols like + or # by using simple string matching if needed,
        # but better to use robust regex
        escaped_skill = re.escape(skill)
        # Using a boundary that works with symbols if possible, or just checking presence for symbols
        if not skill.isalpha():
            if skill in text_lower:
                found.append(skill.title())
        elif re.search(r'\b' + escaped_skill + r'\b', text_lower):
            found.append(skill.title())
    return found

def generate_recommendations(
    resume_text: str,
    user_profile: Dict[str, Any],
    job_listings: list[Dict[str, Any]],
    search_filters: Dict[str, Any],
    use_groq: bool = True
) -> Dict[str, Any]:
    """Generates career recommendations using the specified LLM mode."""

    prompt = f"""
Please analyze the following information and provide the job recommendations in the requested JSON format.

Resume Text:
{resume_text}

User Profile:
{json.dumps(user_profile, indent=2)}

Search Filters:
{json.dumps(search_filters, indent=2)}

Job Listings Available to Match Against:
{json.dumps(job_listings, indent=2)}
"""

    if use_groq:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable is not set. Cannot use Groq mode.")

        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model="llama3-8b-8192", # Default to a fast model
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        response_text = response.choices[0].message.content
        return json.loads(response_text)

    else:
        # LOCAL_LLM_MODE fallback: deterministic rule-based processing

        user_skills = extract_basic_skills(resume_text)
        location_pref = user_profile.get("location", "Remote")

        job_recommendations = []
        all_missing_skills = set()

        for job in job_listings:
            job_title = job.get("title", "")
            job_desc = job.get("description", "")
            job_skills = extract_basic_skills(job_title + " " + job_desc)

            match_count = 0
            missing_skills = []
            for js in job_skills:
                if js in user_skills:
                    match_count += 1
                else:
                    missing_skills.append(js)
                    all_missing_skills.add(js)

            fit_score = 0
            if job_skills:
                fit_score = int((match_count / len(job_skills)) * 100)
            else:
                # If job has no extracted skills, guess based on title match with resume text
                if job_title and job_title.lower() in resume_text.lower():
                    fit_score = 50

            if fit_score >= 70:
                rec_level = "Strong Match"
            elif fit_score >= 40:
                rec_level = "Good Match"
            elif fit_score > 0:
                rec_level = "Possible Match"
            else:
                rec_level = "Low Match"

            job_recommendations.append({
                "title": job_title,
                "company": job.get("company", "Unknown"),
                "source": job.get("source", "System"),
                "location": job.get("location", "Unknown"),
                "apply_link": job.get("apply_link", ""),
                "fit_score": fit_score,
                "match_reason": f"Matched {match_count} out of {max(len(job_skills), 1)} required skills.",
                "missing_skills": missing_skills,
                "recommendation_level": rec_level
            })

        # Sort by fit score descending
        job_recommendations.sort(key=lambda x: x["fit_score"], reverse=True)

        # Simple inference for roles based on found skills
        target_roles = []
        if "Python" in user_skills or "Java" in user_skills:
            target_roles.append("Software Engineer Intern")
        if "Machine Learning" in user_skills or "Data Analysis" in user_skills or "Sql" in user_skills:
             target_roles.append("Data Analyst Intern")
        if "React" in user_skills or "Html" in user_skills:
             target_roles.append("Frontend Developer Intern")
        if not target_roles:
            target_roles.append("General Intern")

        return {
          "user_summary": {
            "experience_level": "Fresher",
            "top_skills": user_skills,
            "target_roles": target_roles[:3],
            "location_preference": location_pref
          },
          "skill_gap": {
            "missing_skills": list(all_missing_skills)[:5],
            "improvement_focus": [f"Learn {skill} to improve matches" for skill in list(all_missing_skills)[:2]]
          },
          "job_recommendations": job_recommendations,
          "next_actions": [
            "Review your top matched jobs.",
            "Consider upskilling in missing areas."
          ]
        }
