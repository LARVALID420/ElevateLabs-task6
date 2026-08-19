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
    "handle": "kishan",
    "title": "Python Developer & BCA Student",
    "role_line": "Python developer & BCA student, building automation and data pipelines",
    "bio": (
        "I build automation, data pipelines, and finance-adjacent tools in Python. "
        "Four years managing real-money stock portfolios taught me to care about "
        "correct numbers; a builder's background taught me to ship. Currently deep in "
        "market data tooling and cloud fundamentals."
    ),
    "email": "kj.kishan.j@gmail.com",
    "github": "https://github.com/LARVALID420",
    "linkedin": "https://linkedin.com/in/kj-kishan-j",
    "location": "Bengaluru, KA",

    "meta_checks": [
        "based in Bengaluru (UTC+5:30)",
        "BCA '25-'29 at CHRIST (Deemed to be University)",
        "open to internships & freelance",
    ],

    "neofetch": [
        {"key": "OS",     "value": "Human v1.0 (student build)"},
        {"key": "Host",   "value": "Bengaluru, KA (UTC+5:30)"},
        {"key": "Role",   "value": "Python Developer / BCA Student"},
        {"key": "Uptime", "value": "BCA '25-'29 - 4 yrs portfolio mgmt"},
        {"key": "Shell",  "value": "VS Code - git - venv"},
        {"key": "Stack",  "value": "Python - C# - C++ - Pandas - AWS"},
        {"key": "Focus",  "value": "finance x automation, data pipelines"},
        {"key": "Status", "value": "open to internships", "accent": True},
    ],

    "skills": [
        {"name": "Python",           "level": 90},
        {"name": "OOP",              "level": 82},
        {"name": "DSA",              "level": 78},
        {"name": "HTML/CSS/JS",      "level": 75},
        {"name": "AWS & Azure",      "level": 65},
        {"name": "C++",              "level": 60},
        {"name": "C#",               "level": 58},
        {"name": "NumPy & Pandas",   "level": 55},
    ],

    "projects": [
        {
            "slug": "marketpulse",
            "title": "MarketPulse",
            "description": (
                "Automated Python pipeline that ingests historical stock data, detects "
                "price/volume anomalies with a rolling 30-day mean and standard "
                "deviation, and auto-generates Markdown reports with embedded charts."
            ),
            "tech": ["Python", "Pandas", "NumPy", "Matplotlib"],
            "highlight_tag": "open source",
            "perms": "-rwxr-xr-x",
            "size": "4.2K",
            "modified": "Jan 2026",
            "link": "https://github.com/LARVALID420/MarketPulse",
            "source": "https://github.com/LARVALID420/MarketPulse",
        },
        {
            "slug": "byteboard",
            "title": "ByteBoard",
            "description": (
                "Blog platform built for Christ University students to share technical "
                "knowledge and resources. Led a dev team of 12+ to launch and maintain it."
            ),
            "tech": ["DynamoDB", "Cognito", "Lambda", "Serverless"],
            "highlight_tag": "live",
            "perms": "-rwxr-xr-x",
            "size": "8.7K",
            "modified": "Nov 2025",
            "link": "https://thebyteboard-csbyc.blog",
            "source": None,
        },
        {
            "slug": "wastewise",
            "title": "WasteWise",
            "description": (
                "Grid-based simulation prototype for municipal waste collection, with a "
                "shortest-distance routing algorithm and a cyberpunk Tailwind front end."
            ),
            "tech": ["Python", "Tailwind CSS", "Algorithms"],
            "highlight_tag": "prototype",
            "perms": "-rwxr-xr-x",
            "size": "3.1K",
            "modified": "Aug 2025",
            "link": "https://github.com/LARVALID420/WasteWise",
            "source": "https://github.com/LARVALID420/WasteWise",
        },
    ],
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
