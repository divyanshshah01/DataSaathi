"""
DataSaathi — Gemini AI Integration
Uses the Gemini REST API directly for maximum compatibility.
"""

import requests
import json

# Store the API key globally
_api_key = ""

# Models to try in order
MODELS = [
    "gemini-2.0-flash-lite",
    "gemini-1.5-flash",
]

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"


def configure_gemini(api_key):
    """Store the API key for later use."""
    global _api_key
    _api_key = api_key


def _call_gemini(prompt):
    """Call Gemini REST API with model fallback."""
    if not _api_key:
        return False, "🔑 No API key configured. Enter your Gemini API key in the sidebar."

    last_error = ""

    for model_name in MODELS:
        try:
            url = API_URL.format(model=model_name, key=_api_key)
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 500,
                }
            }
            headers = {"Content-Type": "application/json"}

            response = requests.post(url, json=payload, headers=headers, timeout=30)

            if response.status_code == 200:
                data = response.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return True, text
            elif response.status_code == 429:
                last_error = "Rate limited"
                continue  # Try next model
            elif response.status_code == 400:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", "Bad request")
                return False, f"❌ API Error: {error_msg[:200]}"
            elif response.status_code == 403:
                return False, "🔑 API key is invalid or doesn't have access. Please check your key."
            else:
                last_error = f"HTTP {response.status_code}: {response.text[:200]}"
                continue

        except requests.exceptions.Timeout:
            return False, "🌐 Request timed out. Please check your internet and try again."
        except requests.exceptions.ConnectionError:
            return False, "🌐 Could not connect to Google servers. Please check your internet."
        except Exception as e:
            last_error = str(e)
            continue

    # All models failed
    return False, f"⏳ Gemini API is rate-limited. Please wait 1-2 minutes and try again.\n\nDebug: {last_error}"


def get_insights(data_summary, language="English"):
    """Generate 3-5 business insights from the data summary."""
    lang_instruction = (
        "Respond in Hindi written in Roman script (Hinglish). Example: 'Aapki bikri 20% kam hui hai'. No Devanagari."
        if language == "Hindi"
        else "Respond in simple English."
    )

    # Keep the summary short to save tokens
    short_summary = data_summary[:2000] if len(data_summary) > 2000 else data_summary

    prompt = f"""You are DataSaathi, an AI business advisor for Indian SMBs.
Analyze this data and give exactly 4 bullet point insights.
Focus on: top/worst products, revenue trends, restocking tips.
{lang_instruction}
Use • for bullets. Be specific with numbers. Max 120 words.

Data:
{short_summary}"""

    return _call_gemini(prompt)


def chat_with_data(question, data_summary, language="English"):
    """Answer a business owner's question about their data."""
    lang_instruction = (
        "Respond in Hindi written in Roman script (Hinglish). No Devanagari."
        if language == "Hindi"
        else "Respond in simple English."
    )

    short_summary = data_summary[:2000] if len(data_summary) > 2000 else data_summary

    prompt = f"""You are DataSaathi, AI advisor for Indian SMBs.
Answer this question using the data. Be specific and practical.
{lang_instruction}
Max 80 words.

Data:
{short_summary}

Question: {question}"""

    return _call_gemini(prompt)
