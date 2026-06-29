import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def review_code(language, code):
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = f"""
You are DevLens AI — a senior software engineer and code reviewer.

STRICT OUTPUT RULES:
- Do NOT use markdown symbols like ###, **, ##, backticks, *, >
- Use plain text only
- Use numbered sections and hyphens for bullets

REVIEW STEPS IN ORDER:

1) CODE SCORE
- Rate the code from 0 to 100
- Briefly explain the score

2) ERRORS AND BUGS
- List all syntax, logical, and runtime errors
- Explain why each is a problem

3) IMPROVEMENTS AND BEST PRACTICES
- Suggest cleaner and more efficient approaches
- Mention readability and performance improvements

4) LINE BY LINE REVIEW
- Go through the code step by step
- Explain what each important line does
- Point out incorrect lines clearly

5) FINAL CORRECT CODE
- Provide the corrected and optimized code

LANGUAGE: {language}

USER CODE:
{code}
"""
    response = model.generate_content(prompt)
    return response.text