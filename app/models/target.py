import uuid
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
