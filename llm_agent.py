import os
import json
import groq
from groq import Groq
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type
import config

# Initialize Groq client
client = Groq(api_key=config.GROQ_API_KEY)

# Define retry conditions: wait exponentially from 2s up to 10s, max 5 attempts.
retry_decorator = retry(
    wait=wait_exponential(multiplier=1, min=2, max=10),
    stop=stop_after_attempt(5),
    retry=retry_if_exception_type((groq.APIError, groq.RateLimitError, groq.InternalServerError)),
    reraise=True
)

@retry_decorator
def triage_email(subject, body):
    """
    Stage 1: Cheap triage to determine if an email is a genuine query.
    Returns a dictionary: {"is_query": bool}
    """
    system_prompt = (
        "You are an email triage assistant. Your job is to determine if an incoming email is a "
        "genuine customer query that requires a response based on knowledge documents. "
        "Ignore spam, marketing, automated notifications, or casual chatter. "
        "Return ONLY a JSON object with a single boolean key 'is_query'."
    )
    
    user_prompt = f"Subject: {subject}\n\nBody:\n{body}"
    
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.0,
        response_format={"type": "json_object"}
    )
    
    result_text = response.choices[0].message.content
    try:
        return json.loads(result_text)
    except Exception as e:
        print(f"Failed to parse triage JSON: {result_text}")
        return {"is_query": False}

@retry_decorator
def draft_response(subject, body, knowledge_context):
    """
    Stage 2: Heavy reasoning to draft a response strictly grounded in the knowledge context.
    Returns a dictionary: {"answer_found": bool, "draft_body": "..."}
    """
    system_prompt = (
        "You are a customer support agent. You must draft a helpful, polite email reply to the user's query. "
        "CRITICAL RULES:\n"
        "1. You MUST use ONLY the information provided in the 'Knowledge Context'.\n"
        "2. If the answer to the user's query cannot be fully determined from the Knowledge Context, you MUST set 'answer_found' to false and leave 'draft_body' empty.\n"
        "3. Do not invent, hallucinate, or assume any information.\n"
        "4. Return ONLY a JSON object with two keys: 'answer_found' (boolean) and 'draft_body' (string)."
    )
    
    user_prompt = f"--- Knowledge Context ---\n{knowledge_context}\n\n--- Customer Email ---\nSubject: {subject}\n\nBody:\n{body}"
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.0,
        response_format={"type": "json_object"}
    )
    
    result_text = response.choices[0].message.content
    try:
        return json.loads(result_text)
    except Exception as e:
        print(f"Failed to parse drafting JSON: {result_text}")
        return {"answer_found": False, "draft_body": ""}

if __name__ == "__main__":
    print("Testing Phase 4 LLM Integration...")
    try:
        test_subject = "How do I reset my password?"
        test_body = "Hi, I forgot my password and can't log in. Can you help?"
        test_context = "To reset your password, click the 'Forgot Password' link on the login page and follow the email instructions."
        
        print("\nRunning Triage...")
        triage_result = triage_email(test_subject, test_body)
        print(f"Triage Result: {triage_result}")
        
        print("\nRunning Drafting...")
        draft_result = draft_response(test_subject, test_body, test_context)
        print(f"Draft Result:\n{json.dumps(draft_result, indent=2)}")
        
    except Exception as e:
        print(f"Error testing LLM Agent: {e}")
