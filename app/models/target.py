import uuid
from app.db import get_db
class Target:
    @staticmethod
    def create(url, name):
        tid = str(uuid.uuid4())[:8]
        with get_db() as conn:
            conn.execute('INSERT INTO targets (id, url, name) VALUES (?, ?, ?)', (tid, url, name))
        return tid
    @staticmethod
    def get_all():
        with get_db() as conn:
            return [dict(r) for r in conn.execute('SELECT * FROM targets').fetchall()]
    @staticmethod
    def delete(tid):
        with get_db() as conn:
            conn.execute('DELETE FROM targets WHERE id = ?', (tid,))
            conn.execute('DELETE FROM pings WHERE target_id = ?', (tid,))
