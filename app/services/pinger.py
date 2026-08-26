import requests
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
