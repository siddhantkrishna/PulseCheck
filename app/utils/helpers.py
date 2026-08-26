from datetime import datetime

def format_timestamp(ts):
    if not ts:
        return ""
    try:
        dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%b %d, %H:%M")
    except Exception:
        return str(ts)
