import json
from google import genai
from config import Config
from modules.logger_config import setup_logger

logger = setup_logger('llm_analyzer', 'llm.log')

# Initialize Gemini Client
api_key = Config.GEMINI_API_KEY
if not api_key:
    logger.error("GEMINI_API_KEY is missing from environment variables.")

try:
    client = genai.Client(api_key=api_key)
except Exception as e:
    logger.error(f"Failed to initialize Gemini Client: {e}", exc_info=True)
    client = None

def analyze_resume(resume_chunks, job_description):
    """Analyze resume chunks against the job description using Google GenAI"""
    if not client:
        logger.error("Gemini client is not initialized.")
        return get_fallback_results()

    logger.info("Starting LLM analysis")
    
    context = "\n\n".join(resume_chunks)
    
    prompt = f"""
Role: You are a Senior Recruitment AI Specialist with deep expertise in the West African labor
market. Your task is to act as a high-level screening assistant for Recruitment Managers. 

Analyze the provided resume context against the given job description.

Job Description:
{job_description}

Resume Context:
{context}

Evaluation Criteria:

Skill Match: Compare technical skills and years of experience against the JD.

Contextual Relevance: Note experience in relevant regional industries or reputable local/international institutions.

Provide a detailed analysis strictly in the following JSON format without formatting backticks. Output absolute valid JSON:
{{
    "ats_score": <integer from 0 to 100 representing the match percentage>,
    "key_strengths": [
        "strength 1", 
        "strength 2"
    ],
    "missing_keywords": [
        "keyword 1", 
        "keyword 2"
    ],
    "recommendations": [
        "recommendation 1", 
        "recommendation 2"
    ]
}}
Ensure the response contains only valid JSON.
"""
    try:
        response = client.models.generate_content(
            model='gemini-3-flash-preview',
            contents=prompt,
        )
        
        text_response = response.text.strip()
        
        # Strip markdown json block if present
        if text_response.startswith('```json'):
            text_response = text_response[7:]
        if text_response.startswith('```'):
            text_response = text_response[3:]
        if text_response.endswith('```'):
            text_response = text_response[:-3]
            
        result = json.loads(text_response.strip())
        logger.info(f"Successfully analyzed resume. Score: {result.get('ats_score')}")
        return result
        
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing LLM response as JSON: {e}\nResponse: {text_response}")
        return get_fallback_results()
    except Exception as e:
        logger.error(f"LLM analysis failed: {e}", exc_info=True)
        return get_fallback_results()

def get_fallback_results():
    """Return a generic fallback response in case of LLM failures"""
    return {
        "ats_score": 0,
        "key_strengths": ["Could not perform analysis due to an error."],
        "missing_keywords": ["Analysis failed"],
        "recommendations": ["Please check the application logs to see what went wrong."]
    }
