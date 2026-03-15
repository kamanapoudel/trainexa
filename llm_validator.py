import requests
import json
import os
from dotenv import load_dotenv
load_dotenv()

# Feature flag: use ChatGPT if True, Ollama if False
USE_CHATGPT = True

# For ChatGPT
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
print(f"🔐 OpenAI API Key loaded: {'✅ Yes' if OPENAI_API_KEY else '❌ No - not found'}")

CHATGPT_ENDPOINT = "https://api.openai.com/v1/chat/completions"
# CHATGPT_MODEL = "gpt-4"  # You can switch to "gpt-3.5-turbo" if needed
CHATGPT_MODEL = "gpt-3.5-turbo"


# For Ollama
OLLAMA_ENDPOINT = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "codegemma:2b"

def validate_answer(question, expected_output, user_code, actual_output):
    """
    Accepts evaluation data from Streamlit and sends it to the selected LLM
    based on the USE_CHATGPT flag. Actual_output is the full multi-question prompt in batch mode.
    """
    prompt = (
        "You are evaluating trainee answers to Linux command-line questions.\n\n"
        "Each question includes:\n"
        "- The question\n"
        "- The expected output (the exact command or syntax that should be used)\n"
        "- The user's submitted code\n"
        "- The actual output (if any)\n\n"
        
        "Evaluation Criteria:\n"
        "1. Compare the user's submitted code strictly to the expected output.\n"
        "2. Assign a score of 1 only if the user's code:\n"
        "   - Exactly matches the expected output, OR\n"
        "   - Contains all required elements (commands, flags, syntax, structure) in the correct order and format.\n"
        "3. Assign a score of 0 if:\n"
        "   - Any required part is missing, incorrect, malformed, out of order, or syntactically wrong.\n"
        "   - The code has partial correctness, incorrect flags, misplaced arguments, or other deviations.\n"
        "4. Do NOT infer intent. Do NOT assume partial correctness.\n"
        "5. The comparison must be case-sensitive and syntax-sensitive.\n"
        "6. You must not fix or improve the user's code — only evaluate it.\n\n"

        "Return ONLY this JSON format:\n"
        "{\n"
        "  \"answers\": [\n"
        "    { \"question\": string, \"score\": 0 or 1 },\n"
        "    ...\n"
        "  ]\n"
        "}\n\n"

        "✅ Example:\n"
        "If two questions are evaluated, and only the second one is correct, return:\n"
        "{\n"
        "  \"answers\": [\n"
        "    { \"question\": \"First question text\", \"score\": 0 },\n"
        "    { \"question\": \"Second question text\", \"score\": 1 }\n"
        "  ]\n"
        "}\n\n"

        "Now evaluate the following trainee answers:\n\n"
        f"{actual_output}"
    )

    try:
        print("📤 Prompt sent to LLM:")
        print(prompt)

        if USE_CHATGPT:
            headers = {
                "Authorization": f"Bearer {OPENAI_API_KEY}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": CHATGPT_MODEL,
                "messages": [
                    {"role": "system", "content": "You are an expert code evaluator."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2
            }

            response = requests.post(CHATGPT_ENDPOINT, headers=headers, json=payload, timeout=120)
            response.raise_for_status()

            model_reply = response.json()["choices"][0]["message"]["content"].strip()

        else:
            response = requests.post(OLLAMA_ENDPOINT, json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            }, timeout=120)
            response.raise_for_status()

            model_reply = response.json().get("response", "").strip()

        print("\n📥 Raw LLM Response:")
        print(model_reply)

        return model_reply

    except Exception as e:
        print(f"❌ Error during validation: {e}")
        return f"Error: {e}"
