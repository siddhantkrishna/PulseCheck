let chart = null;

document.addEventListener('DOMContentLoaded', () => {
    initChart();
    fetchTargets();
    fetchStats();
    setupForm();
    setInterval(fetchStats, 15000);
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

    body.innerHTML = data.map(t => 
        <tr class="hover:bg-slate-900/40 transition">
            <td class="p-4 font-semibold text-white">\</td>
            <td class="p-4 font-mono text-xs text-slate-400">\</td>
            <td class="p-4 text-right">
                <button onclick="delTarget('\')" class="text-xs text-red-400 hover:text-red-300 font-semibold px-2 py-1 rounded bg-red-500/10 border border-red-500/20">Delete</button>
            </td>
        </tr>
    ).join('');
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
        chart.data.labels = reversed.map(l => new Date(l.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }));
        chart.data.datasets[0].data = reversed.map(l => l.latency);
        chart.update();
    }
}

function escapeHtml(text) {
    return (text || '').replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
