document.addEventListener('DOMContentLoaded', () => {
    fetchTargets();
    fetchStats();
    setInterval(fetchStats, 60000);
});
