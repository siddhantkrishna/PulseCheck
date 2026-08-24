import uuid
from app.db import get_db
class Target:
    @staticmethod
    def create(url, name):
        tid = str(uuid.uuid4())[:8]
        with get_db() as conn:
            conn.execute('INSERT INTO targets (id, url, name) VALUES (?, ?, ?)', (tid, url, name))
        return tid
