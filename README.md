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

> `/about` and `/projects` redirect to the matching `#about` / `#projects`
> section on the home page rather than rendering separate pages.

---

## 🛠 Setup & Run

```bash
# 1. Clone the repo
git clone https://github.com/LARVALID420/ElevateLabs-task6.git
cd ElevateLabs-task6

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