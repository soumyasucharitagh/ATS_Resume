from flask import Flask, request, jsonify
import joblib
import pandas as pd
import fitz  # PyMuPDF for PDF processing
import docx
import re
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Load the trained model
model = joblib.load("ats_score_model.pkl")

# Predefined keywords and skills list
job_keywords = {"python", "sql", "machine learning", "data analysis", "excel", "power bi", "tableau"}
skill_list = {"python", "sql", "excel", "tableau", "power bi", "tensorflow", "keras"}

# Function to extract text from PDF or DOCX files
import os
import tempfile

# Updated function to handle file correctly
def extract_text_from_file(file):
    # Save the uploaded file temporarily
    temp_file_path = os.path.join(tempfile.gettempdir(), file.filename)
    file.save(temp_file_path)

    text = ""
    if temp_file_path.endswith(".pdf"):
        doc = fitz.open(temp_file_path)
        for page in doc:
            text += page.get_text("text")
        doc.close()  # Explicitly close the PDF document
    elif temp_file_path.endswith(".docx"):
        doc = docx.Document(temp_file_path)
        for para in doc.paragraphs:
            text += para.text + " "
        doc = None  # Dereference the docx object to ensure it's closed

    os.remove(temp_file_path)  # Remove the temporary file after processing
    return text



# Function to extract features from resume text
def extract_features_from_text(text):
    word_count = len(text.split())
    words = set(re.findall(r'\b\w+\b', text.lower()))
    keyword_match_percent = len(words & job_keywords) / len(job_keywords) * 100 if job_keywords else 0
    skill_relevance = len(words & skill_list) / len(skill_list) * 10 if skill_list else 0
    grammar_quality = 100 - (len(re.findall(r'[^a-zA-Z0-9 .,]', text)) / max(1, word_count) * 100)  # Approx grammar check
    work_experience_years = len(re.findall(r'(\d+)\s+years?', text))  # Rough count of years mentioned
    education_level = 4 if "phd" in words else 3 if "masters" in words else 2 if "bachelor" in words else 1
    project_count = len(re.findall(r'project', text.lower()))
    certifications = len(re.findall(r'certification', text.lower()))
    
    return {
        "keyword_match_percent": keyword_match_percent,
        "resume_length": word_count,
        "skill_relevance": skill_relevance,
        "grammar_quality": grammar_quality,
        "work_experience_years": work_experience_years,
        "education_level": education_level,
        "project_count": project_count,
        "certifications": certifications
    }

# Function to predict ATS score
def predict_ats_score(file):
    text = extract_text_from_file(file)
    features = extract_features_from_text(text)
    features_df = pd.DataFrame([features])
    prediction = model.predict(features_df)
    return prediction[0]

# Route to handle resume upload and prediction
@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400
    try:
        model = joblib.load("ats_score_model.pkl")
    except Exception as e:
        print(f"Error loading model: {e}")
        exit(1)

    # Predict the ATS score
    score = predict_ats_score(file)
    return jsonify({"ATS_score": score})

if __name__ == "__main__":
    app.run(debug=True)
