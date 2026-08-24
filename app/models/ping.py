from app.db import get_db
class PingLog:
    @staticmethod
    def log(target_id, status, latency):
        with get_db() as conn:
            conn.execute('INSERT INTO pings (target_id, status, latency) VALUES (?, ?, ?)', (target_id, status, latency))
    @staticmethod
    def get_recent(limit=50):
        with get_db() as conn:
            return [dict(r) for r in conn.execute('SELECT * FROM pings ORDER BY timestamp DESC LIMIT ?', (limit,)).fetchall()]
