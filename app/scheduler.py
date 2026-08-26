from apscheduler.schedulers.background import BackgroundScheduler
from app.models.target import Target
from app.models.ping import PingLog
from app.services.pinger import check_url

def ping_job():
    targets = Target.get_all()
    for t in targets:
        status, latency = check_url(t['url'])
        PingLog.log(t['id'], status, latency)

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(func=ping_job, trigger="interval", seconds=30)
    scheduler.start()
