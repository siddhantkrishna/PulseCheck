document.addEventListener('DOMContentLoaded', () => {
    fetchTargets();
    fetchStats();
    setInterval(fetchStats, 60000);
});
document.getElementById('add-form').addEventListener('submit', async(e) => {
    e.preventDefault();
    const name = document.getElementById('name').value;
    const url = document.getElementById('url').value;
    await fetch('/api/targets', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({name,url})});
    fetchTargets();
});
async function fetchTargets() {
    const res = await fetch('/api/targets');
    const data = await res.json();
    document.getElementById('stat-total').innerText = data.length;
    document.getElementById('targets-body').innerHTML = data.map(t => 
        '<tr><td class="p-3">' + t.name + '</td><td class="p-3">' + t.url + '</td><td class="p-3"><button onclick="del(\'' + t.id + '\')" class="text-red-400">Delete</button></td></tr>'
    ).join('');
}
async function del(id) {
    await fetch('/api/targets/' + id, {method:'DELETE'});
    fetchTargets();
}
let chart;
function initChart() {
    const ctx = document.getElementById('latencyChart').getContext('2d');
    chart = new Chart(ctx, { type: 'line', data: { labels: [], datasets: [] }, options: { responsive: true, maintainAspectRatio: false } });
}
initChart();
async function fetchStats() {
    const res = await fetch('/api/stats');
    const data = await res.json();
    let lats = data.logs.map(l => l.latency).filter(l => l > 0);
    if(lats.length > 0) {
        let avg = Math.round(lats.reduce((a,b)=>a+b,0)/lats.length);
        document.getElementById('stat-latency').innerText = avg + 'ms';
    }
}
