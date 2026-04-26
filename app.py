from flask import Flask, render_template_string, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Database Configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'study_pro.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Model
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    priority = db.Column(db.String(20), default='Medium')

# --- THE ELITE UI (Unified Template) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>StudyPro AI | Advanced Workspace</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --midnight: #060608;
            --gold: linear-gradient(135deg, #d4af37 0%, #f9e2af 100%);
            --glass: rgba(255, 255, 255, 0.02);
            --glass-border: rgba(255, 255, 255, 0.07);
            --danger: #ff4b2b;
        }

        body {
            background: radial-gradient(circle at top right, #12122b, var(--midnight));
            color: #ffffff;
            font-family: 'Plus Jakarta Sans', sans-serif;
            margin: 0; padding: 40px; min-height: 100vh;
        }

        .glass-card {
            background: var(--glass);
            backdrop-filter: blur(25px);
            -webkit-backdrop-filter: blur(25px);
            border: 1px solid var(--glass-border);
            border-radius: 30px;
            padding: 2.5rem;
            box-shadow: 0 30px 60px rgba(0,0,0,0.5);
        }

        .btn-gold {
            background: var(--gold); border: none; padding: 12px 24px;
            border-radius: 12px; font-weight: 800; cursor: pointer; transition: 0.3s;
        }

        .btn-outline {
            background: transparent; border: 1px solid #d4af37; color: #d4af37;
            padding: 8px 15px; border-radius: 10px; cursor: pointer; transition: 0.2s;
        }

        .btn-outline:hover { background: rgba(212, 175, 55, 0.1); }

        .time-control {
            font-size: 1.5rem; width: 40px; height: 40px; border-radius: 50%;
            border: 1px solid var(--glass-border); background: var(--glass);
            color: white; cursor: pointer; transition: 0.3s;
        }
        .time-control:hover { background: #d4af37; color: black; }

        input, select {
            background: rgba(255, 255, 255, 0.05); border: 1px solid var(--glass-border);
            padding: 12px; border-radius: 12px; color: white; outline: none;
        }

        .grid { display: grid; grid-template-columns: 1fr 1.6fr; gap: 40px; }

        .task-item {
            background: rgba(255, 255, 255, 0.03);
            margin-bottom: 12px; padding: 18px;
            display: flex; justify-content: space-between; align-items: center;
            border-radius: 15px; border-left: 4px solid #d4af37;
            animation: fadeIn 0.4s ease-out;
        }

        @keyframes fadeIn { from { opacity: 0; transform: scale(0.95); } to { opacity: 1; transform: scale(1); } }
    </style>
</head>
<body>

    <header style="text-align: center; margin-bottom: 50px;">
        <h1 style="background: var(--gold); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 3rem; margin: 0;">STUDYPRO AI</h1>
        <p style="opacity: 0.4; letter-spacing: 2px;">ELITE ACADEMIC ENGINE</p>
    </header>

    <div class="grid">
        <div style="display: flex; flex-direction: column; gap: 30px;">
            <div class="glass-card">
                <h3 style="color:#d4af37;">AI Architect</h3>
                <input type="text" id="subjectInput" placeholder="Subject..." style="width: 100%; box-sizing: border-box; margin-bottom: 15px;">
                <button onclick="generateRoadmap()" class="btn-gold" style="width: 100%;">Generate</button>
                <div id="roadmapOutput" style="margin-top: 20px; font-size: 0.9rem; opacity: 0.8;"></div>
            </div>

            <div class="glass-card" style="text-align: center;">
                <h3>Focus Timer</h3>
                <div style="display: flex; justify-content: center; align-items: center; gap: 20px; margin: 20px 0;">
                    <button class="time-control" onclick="adjustTime(-60)">-</button>
                    <div id="timerDisplay" style="font-size: 3.5rem; font-weight: 800; min-width: 150px;">25:00</div>
                    <button class="time-control" onclick="adjustTime(60)">+</button>
                </div>
                <button onclick="toggleTimer()" id="timerBtn" class="btn-gold" style="width: 100%;">Start Session</button>
            </div>
        </div>

        <div class="glass-card">
            <h3 style="color:#d4af37;">Task Engine</h3>
            <div style="display: flex; gap: 10px; margin-bottom: 30px;">
                <input type="text" id="taskInput" placeholder="New Objective..." style="flex: 2;">
                <select id="priorityInput">
                    <option>High</option>
                    <option>Medium</option>
                    <option>Low</option>
                </select>
                <button onclick="addTask()" class="btn-gold">Add</button>
            </div>
            <div id="taskList">
                {% for task in tasks %}
                <div class="task-item" id="task-{{ task.id }}">
                    <div>
                        <span style="font-weight: 600; display: block;">{{ task.content }}</span>
                        <small style="color: #d4af37; text-transform: uppercase;">{{ task.priority }}</small>
                    </div>
                    <button class="btn-outline" onclick="deleteTask({{ task.id }})" style="border-color: var(--danger); color: var(--danger);">Clear</button>
                </div>
                {% endfor %}
            </div>
        </div>
    </div>

    <script>
        // --- Task CRUD Logic ---
        async function addTask() {
            const content = document.getElementById('taskInput').value;
            const priority = document.getElementById('priorityInput').value;
            if(!content) return;
            const res = await fetch('/add_task', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({content, priority})
            });
            const task = await res.json();
            const div = document.createElement('div');
            div.className = 'task-item';
            div.id = `task-${task.id}`;
            div.innerHTML = `<div><span style="font-weight: 600; display: block;">${task.content}</span><small style="color: #d4af37; text-transform: uppercase;">${task.priority}</small></div><button class="btn-outline" onclick="deleteTask(${task.id})" style="border-color: var(--danger); color: var(--danger);">Clear</button>`;
            document.getElementById('taskList').prepend(div);
            document.getElementById('taskInput').value = '';
        }

        async function deleteTask(id) {
            const res = await fetch(`/delete_task/${id}`, { method: 'DELETE' });
            if(res.ok) document.getElementById(`task-${id}`).remove();
        }

        // --- AI Logic ---
        async function generateRoadmap() {
            const sub = document.getElementById('subjectInput').value;
            const out = document.getElementById('roadmapOutput');
            out.innerHTML = "Processing...";
            const res = await fetch('/generate_roadmap', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({subject: sub})
            });
            const data = await res.json();
            out.innerHTML = data.roadmap.map(s => `<p>◈ ${s}</p>`).join('');
        }

        // --- Timer Logic ---
        let seconds = 1500;
        let isRunning = false;
        let interval;

        function adjustTime(amount) {
            if (isRunning) return;
            seconds = Math.max(60, seconds + amount);
            updateDisplay();
        }

        function updateDisplay() {
            const m = Math.floor(seconds / 60);
            const s = seconds % 60;
            document.getElementById('timerDisplay').innerText = `${m}:${s < 10 ? '0' : ''}${s}`;
        }

        function toggleTimer() {
            const btn = document.getElementById('timerBtn');
            if(!isRunning) {
                isRunning = true;
                btn.innerText = "Pause Session";
                interval = setInterval(() => {
                    seconds--;
                    updateDisplay();
                    if(seconds <= 0) { clearInterval(interval); isRunning = false; }
                }, 1000);
            } else {
                isRunning = false;
                btn.innerText = "Resume Session";
                clearInterval(interval);
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def dashboard():
    tasks = Task.query.all()
    return render_template_string(HTML_TEMPLATE, tasks=tasks)

@app.route('/add_task', methods=['POST'])
def add_task():
    data = request.json
    t = Task(content=data['content'], priority=data['priority'])
    db.session.add(t)
    db.session.commit()
    return jsonify({'id': t.id, 'content': t.content, 'priority': t.priority})

@app.route('/delete_task/<int:id>', methods=['DELETE'])
def delete_task(id):
    t = Task.query.get(id)
    if t:
        db.session.delete(t)
        db.session.commit()
        return '', 204
    return '', 404

@app.route('/generate_roadmap', methods=['POST'])
def generate_roadmap():
    sub = request.json.get('subject', 'General')
    return jsonify({'roadmap': [f"Core Foundations: {sub}", f"Advanced {sub} Analysis", "Practical Lab", "Final Review"]})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)