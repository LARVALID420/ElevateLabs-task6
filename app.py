import json
import os
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_wtf import CSRFProtect

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(32))
csrf = CSRFProtect(app)

MESSAGES_FILE = Path(__file__).parent / 'messages.jsonl'
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

personal_info = {
    "name": "Kishan Jagadish",
    "title": "Python Developer & BCA Student",
    "bio": "Python developer with working knowledge of C# and C++, and four years of hands-on experience managing stock portfolios. Combines a builder's coding background (automation, data pipelines) with practical, real-money market exposure, drawn to roles at the intersection of finance and technology.",
    "email": "kj.kishan.j@gmail.com",
    "github": "https://github.com/LARVALID420",
    "linkedin": "https://linkedin.com/in/kj-kishan-j",
    "skills": ["Python", "C#", "C++", "NumPy & Pandas", "AWS & Azure", "DSA", "OOP", "HTML/CSS/JavaScript"],
    "projects": [
        {
            "title": "MarketPulse: Stock Data Pipeline & Anomaly Report Generator",
            "description": "Automated Python pipeline that ingests historical stock data, detects statistical price/volume anomalies (rolling 30-day mean/std deviation), and auto-generates Markdown reports with embedded charts.",
            "tech": ["Python", "Pandas", "NumPy"],
            "link": "https://github.com/LARVALID420/MarketPulse"
        },
        {
            "title": "ByteBoard",
            "description": "Blog platform built for Christ University students to share technical knowledge and resources.",
            "tech": ["DynamoDB", "Cognito", "Lambda", "Serverless"],
            "link": "https://thebyteboard-csbyc.blog"
        },
        {
            "title": "WasteWise",
            "description": "Grid-based simulation prototype for waste collection, with a shortest-distance routing algorithm and a Tailwind CSS front end.",
            "tech": ["Python", "Tailwind CSS"],
            "link": "https://github.com/LARVALID420/WasteWise"
        }
    ]
}


def save_message(name, email, message):
    entry = {
        'name': name,
        'email': email,
        'message': message,
        'submitted_at': datetime.now(timezone.utc).isoformat(),
    }
    with MESSAGES_FILE.open('a', encoding='utf-8') as f:
        f.write(json.dumps(entry) + '\n')


@app.route('/')
def index():
    return render_template('index.html', info=personal_info)


@app.route('/about')
def about():
    return redirect(url_for('index') + '#about')


@app.route('/projects')
def projects():
    return redirect(url_for('index') + '#projects')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        message = request.form.get('message', '').strip()
        if not name or not email or not message:
            flash('Please fill in all fields.', 'error')
        elif not EMAIL_RE.match(email):
            flash('Please enter a valid email address.', 'error')
        else:
            save_message(name, email, message)
            flash(f"Thanks {name}! Your message has been received.", 'success')
            return redirect(url_for('contact'))
    return render_template('contact.html', info=personal_info)


if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG', '1') == '1')
