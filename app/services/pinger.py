import requests, time
def check_url(url):
    try:
        start = time.time()
        res = requests.get(url, timeout=5)
        latency = int((time.time() - start) * 1000)
        return 'UP' if res.status_code == 200 else 'DOWN', latency
    except:
        return 'DOWN', 0
def check_headers(url):
    return True
