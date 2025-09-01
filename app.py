import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

# load_dotenv()
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# if not GEMINI_API_KEY:
#     raise ValueError("GEMINI_API_KEY not found in environment variables")
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

# ✅ Load your style settings from .env
ANSWER_TONE = os.getenv("ANSWER_TONE", "Friendly and polite")
# ANSWER_LENGTH = os.getenv("ANSWER_LENGTH", "One short sentence")
ANSWER_CLARITY = os.getenv("ANSWER_CLARITY", "Clear and simple")
ANSWER_FOCUS = os.getenv("ANSWER_FOCUS", "Customer-first")

# ✅ Build style instructions
style_instructions = f"""
Please ensure your response is:
- Tone: {ANSWER_TONE}
- Clarity: {ANSWER_CLARITY}
- Focus: {ANSWER_FOCUS}
- Length: No more than 3–4 sentences. Keep it short, clear, and helpful.
- Avoid unnecessary explanations or fluff. Get to the point in a friendly tone.
"""
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

# Load your FAQs
with open("koala_living_data.json", "r") as f:
    faqs = json.load(f)

import difflib

def flatten_faqs(faq_list):
    """Flattens nested FAQ entries into a list of (question, answer) pairs."""
    flat_list = []
    for entry in faq_list:
        if "question" in entry:
            flat_list.append((entry["question"], entry["answer"]))
        else:
            for key, nested in entry.items():
                for item in nested:
                    if "question" in item:
                        flat_list.append((item["question"], item["answer"]))
    return flat_list

flat_faqs = flatten_faqs(faqs)

def find_answer(user_question):
    questions = [q for q, a in flat_faqs]
    best_match = difflib.get_close_matches(user_question, questions, n=1, cutoff=0.5)  # You can adjust the cutoff
    if best_match:
        for q, a in flat_faqs:
            if q == best_match[0]:
                return a
    return None

def main():
    print("Welcome! Type your question and press Enter (type 'exit' to quit):")
    while True:
        question = input("Q: ").strip()
        if question.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        stored_answer = find_answer(question)
        try:
            if stored_answer:
                prompt = f"{style_instructions}\nRephrase this for the customer:\n{stored_answer}"
            else:
                prompt = f"{style_instructions}\nAnswer this question:\n{question}"
            response = model.generate_content(prompt)
            print("A:", response.text.strip(), "\n")
        except Exception as e:
            print("Error:", str(e), "\n")

if __name__ == "__main__":
    main()
