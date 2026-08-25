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
