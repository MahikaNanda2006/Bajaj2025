import google.generativeai as genai

# Configure with your Gemini API key
genai.configure(api_key="AIzaSyAnay_kA5BVgnPiymxbKBVp-IgUJ_7Q1Pg")

def ask_llm(query: str, context: str) -> str:
    """
    Uses Google's Gemini model to answer a query given some context.
    """
    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""
    You are a helpful insurance policy assistant. 
    Context: {context}
    Question: {query}
    Answer concisely and clearly.
    """

    response = model.generate_content(prompt)
    return response.text.strip()
