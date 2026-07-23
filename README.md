# 🧑‍💻 Flask Portfolio Website

A personal portfolio web app built with **Python + Flask**, showcasing projects, skills, and a working contact form.

---

## 🚀 Features

- **Home page** — Hero section, project cards, skills grid (data passed via Jinja2)
- **Contact page** — POST form with flash messages for feedback
- **Flask Routing** — `/` and `/contact` routes with GET/POST handling
- **Jinja2 Templates** — Base template inherited by all pages
- **Static files** — Custom CSS (`style.css`)
- **Responsive design** — Mobile-friendly layout

---

## 📁 Project Structure

```
portfolio/
├── app.py                  # Flask app with routes
├── requirements.txt
├── templates/
│   ├── base.html           # Base layout (navbar, footer)
│   ├── index.html          # Home page
│   └── contact.html        # Contact form page
└── static/
    └── css/
        └── style.css
```

> ⚠️ Note: `app.py` also defines `/about` and `/projects` routes, but their
> templates (`about.html`, `projects.html`) aren't included in this repo, so
> those two routes will throw a `TemplateNotFound` error if visited. Stick to
> `/` and `/contact`, or add the missing templates before using them.
> `base.html` also links to `static/js/main.js`, which isn't included either —
> harmless (the page still loads), but the browser console will show a 404
> for it.

---

## 🛠 Setup & Run

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/flask-portfolio.git
cd flask-portfolio

# 2. Create a virtual environment
python3 -m venv venv         # On Windows: py -m venv venv
source venv/bin/activate     # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

---

## 🎨 Tech Stack

- Python 3.x
- Flask 3.0
- HTML5 / CSS3
- Google Fonts (Playfair Display + DM Sans)