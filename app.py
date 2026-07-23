from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'portfolio_secret_key_2024'

personal_info = {
    "name": "Kishan Jagadish",
    "title": "Full-Stack Developer & Creative Technologist",
    "bio": "I build beautiful, functional web experiences. Passionate about clean code, thoughtful design, and solving real-world problems with technology.",
    "email": "kj.kishan.j@gmail.com",
    "github": "https://github.com/LARVALID420",
    "linkedin": "https://linkedin.com/in/kj-kishan-j",
    "skills": ["Python", "Flask", "JavaScript", "React", "HTML/CSS", "SQL", "Git", "REST APIs"],
    "projects": [
        {
            "title": "E-Commerce Platform",
            "description": "A full-stack online store with cart, payments, and admin dashboard.",
            "tech": ["Python", "Flask", "PostgreSQL", "Stripe"],
            "link": "#"
        },
        {
            "title": "Weather Dashboard",
            "description": "Real-time weather app using OpenWeatherMap API with beautiful visualizations.",
            "tech": ["JavaScript", "Chart.js", "REST API"],
            "link": "#"
        },
        {
            "title": "Task Manager App",
            "description": "Collaborative task management tool with real-time updates and team features.",
            "tech": ["React", "Node.js", "Socket.io", "MongoDB"],
            "link": "#"
        }
    ]
}

messages = []

@app.route('/')
def index():
    return render_template('index.html', info=personal_info)

@app.route('/about')
def about():
    return render_template('about.html', info=personal_info)

@app.route('/projects')
def projects():
    return render_template('projects.html', info=personal_info)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        message = request.form.get('message', '').strip()
        if not name or not email or not message:
            flash('Please fill in all fields.', 'error')
        else:
            messages.append({'name': name, 'email': email, 'message': message})
            flash(f"Thanks {name}! Your message has been received.", 'success')
            return redirect(url_for('contact'))
    return render_template('contact.html', info=personal_info)

if __name__ == '__main__':
    app.run(debug=True)
