from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Tutor API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-flash-latest')
else:
    model = None

class TutorRequest(BaseModel):
    subject: str
    level: str
    learning_style: str
    language: str
    question: str

class ChallengeSubmission(BaseModel):
    user_code: str
    problem_statement: str
    language: str


class CodingChallenge(BaseModel):
    problem_statement: str
    initial_code: str
    solution_code: str
    language: str
    test_cases: Optional[list[dict]] = None

class TutorResponse(BaseModel):
    answer: str
    subject: str
    level: str
    learning_style: str
    language: str
    coding_challenge: Optional[CodingChallenge] = None

@app.get("/")
async def root():
    return {"message": "AI Tutor API is running with Gemini!"}

@app.get("/health")
async def health_check():
    status = "healthy"
    if not GEMINI_API_KEY:
        status = "configured_without_key"
    return {"status": status, "service": "AI Tutor API", "model": "gemini-1.5-pro"}

@app.post("/generate-answer", response_model=TutorResponse)
async def generate_answer(request: TutorRequest):
    try:
        if not GEMINI_API_KEY or not model:
            return TutorResponse(
                answer="Please configure your GEMINI_API_KEY in the .env file to use the AI tutor functionality.",
                subject=request.subject,
                level=request.level,
                learning_style=request.learning_style,
                language=request.language
            )
        
        # Construct the prompt based on user inputs
        prompt = f"""You are an expert AI tutor. Please provide a comprehensive answer to the following question based on these specifications:

Subject: {request.subject}
Level: {request.level}
Learning Style: {request.learning_style}
Language: {request.language}

Question: {request.question}

Please tailor your response to:
- Match the {request.level} level of understanding
- Use a {request.learning_style} approach to explanation
- Respond in {request.language}
- Focus on the {request.subject} subject area

IMPORTANT INSTRUCTIONS FOR CODING EXERCISES:
If the user is asking for a coding exercise, or if the "Hands-on" or "Kinesthetic" learning style is selected for a programming topic, you MUST provide a dedicated coding challenge.
To do this, you must include a distinct JSON block in your response containing the challenge details.
Format the JSON block explicitly like this:

```json_challenge
{{
  "problem_statement": "Brief description of the task",
  "initial_code": "Starter code for the user",
  "solution_code": "The correct solution code",
  "language": "python", // or javascript, java, etc.
  "test_cases": [ // Optional
    {{"input": "...", "expected": "..."}}
  ]
}}
```

CRITICAL: When providing a coding challenge, do NOT include the full solution code or implementation in the main text response (the 'answer' field). 
- The text response should only explain the *concepts*, the *problem statement*, and *hints* if necessary.
- The user must write the code themselves in the provided editor.
- Do NOT show the answer in the text.

IMPORTANT FORMATTING REQUIREMENTS for the textual explanation:
- Use proper markdown formatting with clear headings (##, ###)
- Put ALL code examples in code blocks using ```language syntax
- Structure your response with clear sections
- Use bullet points and numbered lists where appropriate
- Make the content visually organized and easy to follow
- When helpful for visual learners, include diagrams using ```mermaid syntax
- Use diagrams for: flowcharts, process flows, algorithms, data structures, concepts, etc.
- **MERMAID DIAGRAM SIMPLICITY:** Keep text inside diagrams extremely simple. Use short, single-word labels if possible.
- **AVOID SPECIAL CHARACTERS:** Do NOT use parentheses, quotes, or any special characters inside diagram text. For example, instead of `A[Node (with details)]`, use `A[NodeWithDetails]`. This is critical to prevent rendering errors.

DIAGRAM EXAMPLES:
- Flowchart: ```mermaid\nflowchart TD\n    A[Start] --> B[Process]\n    B --> C[End]\n```
- Sequence: ```mermaid\nsequenceDiagram\n    A->>B: Message\n    B-->>A: Response\n```
- Mind Map: ```mermaid\nmindmap\n  root((Topic))\n    Branch1\n    Branch2\n```

Provide a clear, engaging, and educational response that helps the student learn effectively."""
        
        print(f"Making Gemini API call for question: {request.question}")
        
        # Make API call to Gemini
        response = model.generate_content(prompt)
        
        answer_text = response.text
        coding_challenge = None
        
        # Parse for coding challenge JSON
        import re
        import json
        
        json_match = re.search(r'```json_challenge\s*({.*?})\s*```', answer_text, re.DOTALL)
        if json_match:
            try:
                json_str = json_match.group(1)
                challenge_data = json.loads(json_str)
                coding_challenge = CodingChallenge(**challenge_data)
                # Remove the JSON block from the displayed answer to avoid duplication
                answer_text = answer_text.replace(json_match.group(0), "")
            except Exception as parse_err:
                print(f"Error parsing coding challenge JSON: {parse_err}")
                
        print(f"Gemini API response received successfully")
        
        return TutorResponse(
            answer=answer_text,
            subject=request.subject,
            level=request.level,
            learning_style=request.learning_style,
            language=request.language,
            coding_challenge=coding_challenge
        )
        
    except Exception as e:
        print(f"Error in generate_answer: {str(e)}")
        
        # Handle specific Gemini errors if needed
        if "400" in str(e) or "API key" in str(e):
             return TutorResponse(
                answer=f"""I apologize, but there's an issue with the Gemini API key. 

**The issue:** {str(e)}

**To fix this:**
1. Get a valid API key from Google AI Studio (https://aistudio.google.com/)
2. Update your .env file with GEMINI_API_KEY=your_key_here
3. Restart the backend server""",
                subject=request.subject,
                level=request.level,
                learning_style=request.learning_style,
                language=request.language
            )
        
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")

@app.post("/verify-challenge")
async def verify_challenge(submission: ChallengeSubmission):
    try:
        if not GEMINI_API_KEY or not model:
             raise HTTPException(status_code=500, detail="Gemini API not configured")
        
        prompt = f"""You are a code evaluator.
        
Problem: {submission.problem_statement}
Language: {submission.language}

User's Code:
```{submission.language}
{submission.user_code}
```

Please evaluate if the user's code correctly solves the problem. 
- Ignore minor syntax errors if the logic is sound, but prefer correct syntax.
- If it works, return valid=True.
- Provide brief feedback.

Return your response in this JSON format ONLY:
{{
  "is_correct": boolean,
  "feedback": "string"
}}
"""
        response = model.generate_content(prompt)
        text = response.text
        
        import json
        import re
        
        # Clean up code blocks if present
        text = re.sub(r'```json\n|```', '', text).strip()
        
        result = json.loads(text)
        return result
        
    except Exception as e:
        print(f"Error verifying challenge: {e}")
        return {"is_correct": False, "feedback": f"Error verifying code: {str(e)}"}


@app.get("/subjects")
async def get_subjects():
    return {
        "subjects": [
            "Mathematics",
            "Science",
            "Physics",
            "Chemistry",
            "Biology",
            "Computer Science",
            "History",
            "Geography",
            "Literature",
            "Economics",
            "Psychology",
            "Philosophy",
            "Art",
            "Music",
            "Language Learning",
            "Other"
        ]
    }

@app.get("/levels")
async def get_levels():
    return {
        "levels": [
            "Beginner",
            "Elementary",
            "Intermediate",
            "Advanced",
            "Expert"
        ]
    }

@app.get("/learning-styles")
async def get_learning_styles():
    return {
        "learning_styles": [
            "Visual (diagrams, charts, images)",
            "Auditory (verbal explanations)",
            "Kinesthetic (hands-on, practical)",
            "Reading/Writing (text-based)",
            "Logical (step-by-step reasoning)",
            "Social (group discussions)",
            "Solitary (self-study)"
        ]
    }

@app.get("/languages")
async def get_languages():
    return {
        "languages": [
            "English",
            "Spanish",
            "French",
            "German",
            "Italian",
            "Portuguese",
            "Chinese",
            "Japanese",
            "Korean",
            "Arabic",
            "Hindi",
            "Russian",
            "Other"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 