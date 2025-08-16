import os
import fitz  # PyMuPDF
import docx
from flask import Flask, request, jsonify
from flask_cors import CORS
from sentence_transformers import SentenceTransformer, util
from keybert import KeyBERT
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)  # Allow requests from your React frontend

# --- LOAD MODELS (do this once on startup) ---
print("Loading models...")
# Model for generating sentence embeddings
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
# Model for keyword extraction
kw_model = KeyBERT()
print("Models loaded successfully.")

# --- GROQ AI CLIENT ---
try:
    groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
except Exception as e:
    print(
        f"Warning: Groq client could not be initialized. AI suggestions will be disabled. Error: {e}"
    )
    groq_client = None


# --- HELPER FUNCTIONS ---
def extract_text_from_file(file):
    """Extracts text from a file (PDF or DOCX)."""
    if file.filename.endswith(".pdf"):
        doc = fitz.open(stream=file.read(), filetype="pdf")
        text = "".join(page.get_text() for page in doc)
        doc.close()
        return text
    elif file.filename.endswith(".docx"):
        doc = docx.Document(file)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    else:
        return None


def get_ai_suggestions(job_desc, resume_text, missing_keywords):
    """Generates improvement suggestions using Groq AI."""
    if not groq_client:
        return ["AI suggestions are currently unavailable."]

    prompt = f"""
    Analyze the following resume against the job description and provide specific, actionable suggestions for improvement.
    The resume is missing these important keywords: {", ".join(missing_keywords)}.

    **Job Description:**
    ---
    {job_desc}
    ---

    **Resume Text:**
    ---
    {resume_text}
    ---

    Based on the analysis, provide 3-5 concise bullet points on how to better tailor the resume to this specific job description.
    For each bullet point, start with a bolded heading ending in a colon, like this: **This is the Heading:** This is the content.
    """

    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="llama3-8b-8192",
        )
        response_content = chat_completion.choices[0].message.content

        # --- NEW & IMPROVED PARSING LOGIC ---
        # 1. Remove any introductory sentence.
        # It looks for the first occurrence of a colon and takes everything after it.
        if ":" in response_content:
            response_content = response_content.split(":", 1)[-1].strip()

        # 2. Split the suggestions by the bullet point marker '*'.
        # This creates a list of individual suggestions.
        suggestions = [s.strip() for s in response_content.split("*") if s.strip()]

        return suggestions if suggestions else [response_content]

    except Exception as e:
        print(f"Error calling Groq API: {e}")
        return ["Failed to get AI suggestions due to an API error."]


# --- API ENDPOINT ---
@app.route("/api/analyze", methods=["POST"])
def analyze_resume():
    if "resume" not in request.files or "jobDescription" not in request.form:
        return jsonify({"error": "Missing resume file or job description"}), 400

    resume_file = request.files["resume"]
    job_description = request.form["jobDescription"]

    # 1. Extract text from resume
    resume_text = extract_text_from_file(resume_file)
    if resume_text is None:
        return jsonify({"error": "Unsupported file type"}), 400
    if not resume_text.strip():
        return jsonify({"error": "Could not extract text from resume"}), 400

    # 2. Generate embeddings
    resume_embedding = embedding_model.encode(resume_text, convert_to_tensor=True)
    jd_embedding = embedding_model.encode(job_description, convert_to_tensor=True)

    # 3. Calculate cosine similarity score
    cosine_score = util.pytorch_cos_sim(resume_embedding, jd_embedding)[0][0].item()
    match_score = round(cosine_score * 100)

    # 4. Keyword Analysis
    # Extract keywords from the job description
    jd_keywords = [
        kw[0]
        for kw in kw_model.extract_keywords(
            job_description,
            keyphrase_ngram_range=(1, 2),
            stop_words="english",
            top_n=15,
        )
    ]

    # Find which keywords are missing from the resume
    missing_keywords = [
        kw for kw in jd_keywords if kw.lower() not in resume_text.lower()
    ]

    # (Optional) Find keywords in the resume that aren't in the JD
    # resume_keywords = [kw[0] for kw in kw_model.extract_keywords(resume_text, keyphrase_ngram_range=(1, 1), stop_words='english', top_n=10)]
    # extra_keywords = [kw for kw in resume_keywords if kw.lower() not in job_description.lower()]

    # 5. Get AI-Powered Suggestions
    ai_suggestions = get_ai_suggestions(job_description, resume_text, missing_keywords)

    # 6. Send back the results
    return jsonify(
        {
            "matchScore": max(
                0, min(100, match_score)
            ),  # Clamp score between 0 and 100
            "missingKeywords": missing_keywords,
            "extraKeywords": [],  # Placeholder for now
            "aiSuggestions": ai_suggestions,
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
