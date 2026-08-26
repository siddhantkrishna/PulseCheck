import os

# Define all the file contents here
files = {
    "app/config.py": """import os

class Config:
    DATABASE_PATH = os.path.join(os.getcwd(), 'data', 'pulse.db')
""",
    "app/db.py": """import sqlite3
import os
from app.config import Config

def get_db():
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS targets (
                id TEXT PRIMARY KEY,
                url TEXT NOT NULL,
                name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS pings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_id TEXT,
                status TEXT,
                latency INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
""",
    "app/models/target.py": """import uuid
from app.db import get_db

class Target:
    @staticmethod
    def create(url, name):
        tid = str(uuid.uuid4())[:8]
        with get_db() as conn:
            conn.execute('INSERT INTO targets (id, url, name) VALUES (?, ?, ?)', (tid, url, name))
            conn.commit()
        return tid

    @staticmethod
    def get_all():
        with get_db() as conn:
            rows = conn.execute('SELECT * FROM targets ORDER BY created_at DESC').fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def delete(tid):
        with get_db() as conn:
            conn.execute('DELETE FROM targets WHERE id = ?', (tid,))
            conn.execute('DELETE FROM pings WHERE target_id = ?', (tid,))
            conn.commit()
""",
    "app/models/ping.py": """from app.db import get_db

class PingLog:
    @staticmethod
    def log(target_id, status, latency):
        with get_db() as conn:
            conn.execute('INSERT INTO pings (target_id, status, latency) VALUES (?, ?, ?)', (target_id, status, latency))
            conn.commit()

    @staticmethod
    def get_recent(limit=50):
        with get_db() as conn:
            rows = conn.execute('SELECT * FROM pings ORDER BY timestamp DESC LIMIT ?', (limit,)).fetchall()
            return [dict(r) for r in rows]
""",
    "app/services/pinger.py": """import requests
import time

def check_url(url):
    try:
        start = time.time()
        res = requests.get(url, timeout=5, headers={'User-Agent': 'PulseCheck/1.0'})
        latency = int((time.time() - start) * 1000)
        status = 'UP' if res.status_code < 400 else 'DOWN'
        return status, latency
    except Exception:
        return 'DOWN', 0
""",
    "app/scheduler.py": """from apscheduler.schedulers.background import BackgroundScheduler
from app.models.target import Target
from app.models.ping import PingLog
from app.services.pinger import check_url

def ping_job():
    try:
        targets = Target.get_all()
        for t in targets:
            status, latency = check_url(t['url'])
            PingLog.log(t['id'], status, latency)
    except Exception as e:
        print("Scheduler error:", e)

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(func=ping_job, trigger="interval", seconds=10)
    scheduler.start()
""",
    "app/routes/api.py": """from flask import Blueprint, jsonify, request
from app.models.target import Target
from app.models.ping import PingLog

api_bp = Blueprint('api', __name__)

@api_bp.route('/targets', methods=['GET', 'POST'])
def targets():
    if request.method == 'POST':
        data = request.get_json() or {}
        url = data.get('url', '').strip()
        name = data.get('name', '').strip() or 'Unnamed'
        if not url:
            return jsonify({'error': 'URL required'}), 400
        tid = Target.create(url, name)
        return jsonify({'id': tid, 'status': 'created'}), 201
    return jsonify(Target.get_all())

@api_bp.route('/targets/<tid>', methods=['DELETE'])
def del_target(tid):
    Target.delete(tid)
    return jsonify({'status': 'deleted'})

@api_bp.route('/stats', methods=['GET'])
def stats():
    logs = PingLog.get_recent(50)
    return jsonify({'logs': logs})
""",
    "app/routes/views.py": """from flask import Blueprint, render_template

views_bp = Blueprint('views', __name__)

@views_bp.route('/')
def index():
    return render_template('index.html')
""",
    "app/__init__.py": """from flask import Flask
from app.config import Config
from app.db import init_db
from app.routes.api import api_bp
from app.routes.views import views_bp
from app.scheduler import start_scheduler

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    init_db()
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(views_bp)
    start_scheduler()
    return app
""",
    "run.py": """from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
""",
    "app/templates/base.html": """<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PulseCheck - Uptime Monitor</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen font-sans antialiased">
    {% block content %}{% endblock %}
</body>
</html>
""",
    "app/templates/index.html": """{% extends "base.html" %}
{% block content %}
<header class="border-b border-slate-800 bg-slate-950/80 backdrop-blur sticky top-0 z-50">
    <div class="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <div class="flex items-center gap-3">
            <div class="w-9 h-9 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400 font-bold text-lg">
                <i class="fa-solid fa-heart-pulse"></i>
            </div>
            <span class="font-extrabold text-xl tracking-tight text-white">PulseCheck</span>
        </div>
        <div class="text-xs font-semibold text-slate-400 flex items-center gap-2">
            <span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span> Service Active
        </div>
    </div>
</header>

<main class="max-w-7xl mx-auto px-6 py-8 space-y-8">
    <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div class="glass-card p-5 rounded-2xl flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400 text-xl">
                <i class="fa-solid fa-desktop"></i>
            </div>
            <div>
                <div class="text-2xl font-bold text-white" id="stat-total">0</div>
                <div class="text-xs text-slate-400 font-medium">Monitored Targets</div>
            </div>
        </div>
        <div class="glass-card p-5 rounded-2xl flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400 text-xl">
                <i class="fa-solid fa-gauge-high"></i>
            </div>
            <div>
                <div class="text-2xl font-bold text-white" id="stat-latency">--ms</div>
                <div class="text-xs text-slate-400 font-medium">Average Response Time</div>
            </div>
        </div>
        <div class="glass-card p-5 rounded-2xl flex items-center gap-4">
            <div class="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400 text-xl">
                <i class="fa-solid fa-shield-check"></i>
            </div>
            <div>
                <div class="text-2xl font-bold text-emerald-400">100%</div>
                <div class="text-xs text-slate-400 font-medium">Network Uptime Rate</div>
            </div>
        </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div class="lg:col-span-4">
            <div class="glass-card p-6 rounded-2xl sticky top-24">
                <h2 class="text-base font-bold text-white mb-4 flex items-center gap-2">
                    <i class="fa-solid fa-plus text-emerald-400"></i> Add Target Monitor
                </h2>
                <form id="add-form" class="space-y-4">
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1">Target Name</label>
                        <input id="name" type="text" placeholder="e.g. Google" required
                            class="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-white placeholder-slate-600 focus:outline-none focus:border-emerald-500">
                    </div>
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1">Target URL</label>
                        <input id="url" type="url" placeholder="https://google.com" required
                            class="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-sm text-white placeholder-slate-600 focus:outline-none focus:border-emerald-500">
                    </div>
                    <button type="submit" class="w-full bg-emerald-600 hover:bg-emerald-500 text-white font-semibold py-2.5 rounded-xl transition text-sm">
                        Start Monitoring
                    </button>
                </form>
            </div>
        </div>

        <div class="lg:col-span-8 space-y-6">
            <div class="glass-card p-5 rounded-2xl">
                <h3 class="text-sm font-bold text-slate-300 mb-3 flex items-center gap-2">
                    <i class="fa-solid fa-chart-line text-emerald-400"></i> Latency Trend (ms)
                </h3>
                <div class="h-56">
                    <canvas id="latencyChart"></canvas>
                </div>
            </div>

            <div class="glass-card rounded-2xl overflow-hidden border border-slate-800">
                <div class="p-4 border-b border-slate-800 font-bold text-sm text-slate-300 flex items-center justify-between">
                    <span>Active Monitors</span>
                </div>
                <div class="overflow-x-auto">
                    <table class="w-full text-left text-sm">
                        <thead class="bg-slate-900/80 text-xs uppercase font-semibold text-slate-400 border-b border-slate-800">
                            <tr>
                                <th class="p-4">Name</th>
                                <th class="p-4">URL</th>
                                <th class="p-4 text-right">Action</th>
                            </tr>
                        </thead>
                        <tbody id="targets-body" class="divide-y divide-slate-800/60"></tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</main>

<script src="/static/js/app.js"></script>
{% endblock %}
""",
    "app/static/css/style.css": """@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

body { font-family: 'Plus Jakarta Sans', sans-serif; }

.glass-card {
    background: rgba(15, 23, 42, 0.7);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
}

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #020617; }
::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 99px; }
""",
    "app/static/js/app.js": """let chart = null;

document.addEventListener('DOMContentLoaded', () => {
    initChart();
    fetchTargets();
    fetchStats();
    setupForm();
    setInterval(fetchStats, 5000);
});

function setupForm() {
    document.getElementById('add-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const name = document.getElementById('name').value.trim();
        const url = document.getElementById('url').value.trim();

        const res = await fetch('/api/targets', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, url })
        });

        if (res.ok) {
            document.getElementById('add-form').reset();
            fetchTargets();
            fetchStats();
        }
    });
}

async function fetchTargets() {
    const res = await fetch('/api/targets');
    const data = await res.json();
    
    document.getElementById('stat-total').textContent = data.length;
    const body = document.getElementById('targets-body');
    
    if (data.length === 0) {
        body.innerHTML = '<tr><td colspan="3" class="p-6 text-center text-slate-500 text-xs">No active monitors. Add your first URL on the left.</td></tr>';
        return;
    }

    body.innerHTML = data.map(t => `
        <tr class="hover:bg-slate-900/40 transition">
            <td class="p-4 font-semibold text-white">${escapeHtml(t.name)}</td>
            <td class="p-4 font-mono text-xs text-slate-400">${escapeHtml(t.url)}</td>
            <td class="p-4 text-right">
                <button onclick="delTarget('${t.id}')" class="text-xs text-red-400 hover:text-red-300 font-semibold px-2 py-1 rounded bg-red-500/10 border border-red-500/20">Delete</button>
            </td>
        </tr>
    `).join('');
}

window.delTarget = async function(id) {
    await fetch('/api/targets/' + id, { method: 'DELETE' });
    fetchTargets();
    fetchStats();
};

function initChart() {
    const ctx = document.getElementById('latencyChart').getContext('2d');
    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Response Time (ms)',
                data: [],
                borderColor: '#10b981',
                backgroundColor: 'rgba(16, 185, 129, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: '#64748b', font: { size: 10 } }, grid: { display: false } },
                y: { ticks: { color: '#64748b', font: { size: 10 } }, grid: { color: 'rgba(255,255,255,0.05)' } }
            }
        }
    });
}

async function fetchStats() {
    const res = await fetch('/api/stats');
    const data = await res.json();
    const logs = data.logs || [];

    if (logs.length > 0) {
        const validLats = logs.filter(l => l.latency > 0).map(l => l.latency);
        if (validLats.length > 0) {
            const avg = Math.round(validLats.reduce((a, b) => a + b, 0) / validLats.length);
            document.getElementById('stat-latency').textContent = avg + 'ms';
        }

        const reversed = [...logs].reverse();
        chart.data.labels = reversed.map(l => new Date(l.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }));
        chart.data.datasets[0].data = reversed.map(l => l.latency);
        chart.update();
    }
}

function escapeHtml(text) {
    return (text || '').replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
"""
}

# Write the files
for path, content in files.items():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

print("All files fixed successfully!")
