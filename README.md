# Career Mentor

An AI-powered career mentor for BCA graduates. Upload your resume, choose a
target job, and get a skill gap report with a personal study plan, downloadable
as a PDF.

## Features
- Reads your resume (PDF) and finds your current skills
- Skill gap report and a 4, 8 or 12 week study plan, based on your weekly study hours
- Custom target job option
- Mock interview page: 5 questions for your target job, with feedback on your answers
- Best-fit role prediction from a small scikit-learn model, with the detected skills shown
- Download the plan as PDF or text

## Tech stack
Python, Streamlit, Google Gemini API, scikit-learn, pypdf, fpdf2

## How to run
1. Clone this repo
2. Install packages: pip install -r requirements.txt
3. Get a free API key from Google AI Studio
4. Create a .env file containing: GEMINI_API_KEY=your-key-here
5. Train the role model (optional, a trained model is included): python train_model.py
6. Run: python -m streamlit run app.py

## Limitations
- Advice is AI-generated and can contain mistakes. Verify courses and links.
- The role prediction model is trained on synthetic skill data, so its accuracy on real resumes has not been measured.
- The model only knows the skills listed in train_model.py.
- Scanned (image-only) PDF resumes are not supported.
- Resume text is sent to Google's Gemini API to generate advice.

## What I learned
(Write 3 or 4 lines in your own words.)
