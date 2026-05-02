import unittest
from llm_service import generate_recommendations, extract_basic_skills

class TestLLMService(unittest.TestCase):
    def test_extract_skills(self):
        skills = extract_basic_skills("I am good at python and react but not c++.")
        self.assertIn("Python", skills)
        self.assertIn("React", skills)
        self.assertIn("C++", skills)

    def test_local_mode_dynamic(self):
        job_listings = [
            {"title": "Python Developer", "description": "Need python and sql", "company": "TechA"},
            {"title": "React Dev", "description": "Need react and node", "company": "TechB"}
        ]
        result = generate_recommendations(
            resume_text="I know python and sql.",
            user_profile={"location": "Remote"},
            job_listings=job_listings,
            search_filters={},
            use_groq=False
        )
        self.assertIn("user_summary", result)
        self.assertIn("job_recommendations", result)

        recs = result["job_recommendations"]
        self.assertEqual(len(recs), 2)
        # Python Dev should score higher than React Dev
        self.assertEqual(recs[0]["title"], "Python Developer")
        self.assertGreater(recs[0]["fit_score"], recs[1]["fit_score"])

if __name__ == '__main__':
    unittest.main()
