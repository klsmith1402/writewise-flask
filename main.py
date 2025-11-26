import os
from datetime import datetime
from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy
from openai import OpenAI

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///writewise.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    assignment_prompt = db.Column(db.Text, nullable=True)
    thesis = db.Column(db.Text, nullable=True)
    outline = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Project {self.title}>'

with app.app_context():
    db.create_all()

api_key = os.environ.get("OPENAI_API_KEY")
client = None

if api_key:
    client = OpenAI(api_key=api_key)

def improve_clarity(text: str) -> str:
    if not client:
        return "Error: OPENAI_API_KEY is not set. Please add your OpenAI API key to Replit Secrets with the key name 'OPENAI_API_KEY'."
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a writing assistant. Improve the grammar, clarity, and flow of the text without changing its meaning or adding new ideas. Return only the improved text."
                },
                {
                    "role": "user",
                    "content": text
                }
            ],
            temperature=0.7,
            max_tokens=1000
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error calling OpenAI API: {str(e)}"

def make_more_natural(text: str) -> str:
    if not client:
        return "Error: OPENAI_API_KEY is not set. Please add your OpenAI API key to Replit Secrets with the key name 'OPENAI_API_KEY'."
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a writing assistant. Make the text sound more natural and human. Vary sentence length, reduce repetition, and keep the same ideas. Return only the improved text."
                },
                {
                    "role": "user",
                    "content": text
                }
            ],
            temperature=0.7,
            max_tokens=1000
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error calling OpenAI API: {str(e)}"

def generate_thesis_and_outline(title: str, assignment_type: str, style: str, word_goal: str, assignment_prompt: str) -> tuple:
    if not client:
        return ("Error: OPENAI_API_KEY is not set.", "Please add your OpenAI API key to Replit Secrets.")
    
    try:
        prompt = f"""Based on the following assignment details, generate a thesis statement and outline.

Title: {title}
Assignment Type: {assignment_type}
Citation Style: {style}
Word Goal: {word_goal if word_goal else 'Not specified'}

Assignment Instructions:
{assignment_prompt}

Please respond in the following format exactly:

THESIS:
[Write a single clear thesis statement appropriate for this assignment]

OUTLINE:
I. Introduction
   A. Hook/attention grabber
   B. Background context
   C. Thesis statement

II. Body Section 1
   A. Main point
   B. Supporting evidence
   C. Analysis

III. Body Section 2
   A. Main point
   B. Supporting evidence
   C. Analysis

IV. Body Section 3
   A. Main point
   B. Supporting evidence
   C. Analysis

V. Conclusion
   A. Restate thesis
   B. Summary of main points
   C. Final thought/call to action"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are an academic writing assistant. Generate clear thesis statements and well-structured outlines for academic assignments. Follow the exact format requested."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=2000
        )
        
        content = response.choices[0].message.content.strip()
        
        if "THESIS:" in content and "OUTLINE:" in content:
            parts = content.split("OUTLINE:")
            thesis_part = parts[0].replace("THESIS:", "").strip()
            outline_part = parts[1].strip() if len(parts) > 1 else ""
        else:
            thesis_part = content[:200] if len(content) > 200 else content
            outline_part = content
        
        return (thesis_part, outline_part)
    except Exception as e:
        return (f"Error: {str(e)}", "")

@app.route("/", methods=["GET", "POST"])
def index():
    original_text = ""
    improved_text = ""
    
    if request.method == "POST":
        original_text = request.form.get("paragraph", "")
        mode = request.form.get("mode", "")
        
        if original_text and mode:
            if mode == "clarity":
                improved_text = improve_clarity(original_text)
            elif mode == "natural":
                improved_text = make_more_natural(original_text)
    
    return render_template("index.html", original_text=original_text, improved_text=improved_text)

@app.route("/outline", methods=["GET", "POST"])
def outline():
    title = ""
    assignment_type = ""
    style = ""
    word_goal = ""
    assignment_prompt = ""
    thesis = ""
    outline_text = ""
    saved = False
    
    if request.method == "POST":
        title = request.form.get("title", "")
        assignment_type = request.form.get("assignment_type", "")
        style = request.form.get("style", "")
        word_goal = request.form.get("word_goal", "")
        assignment_prompt = request.form.get("assignment_prompt", "")
        
        if title and assignment_prompt:
            thesis, outline_text = generate_thesis_and_outline(
                title, assignment_type, style, word_goal, assignment_prompt
            )
            
            if not thesis.startswith("Error"):
                project = Project(
                    title=title,
                    assignment_prompt=assignment_prompt,
                    thesis=thesis,
                    outline=outline_text
                )
                db.session.add(project)
                db.session.commit()
                saved = True
    
    return render_template(
        "outline.html",
        title=title,
        assignment_type=assignment_type,
        style=style,
        word_goal=word_goal,
        assignment_prompt=assignment_prompt,
        thesis=thesis,
        outline=outline_text,
        saved=saved
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
