from celery import Celery
from celery.schedules import crontab # <-- NEW IMPORT

def make_celery(app):
    celery = Celery(
        app.import_name,
        backend='redis://localhost:6379/0',
        broker='redis://localhost:6379/0',
        include=['tasks']
    )
    celery.conf.update(app.config)

    # --- NEW: CELERY BEAT SCHEDULE ---
    celery.conf.beat_schedule = {
        # DEMO MODE: Runs every 1 minute so you can show the examiner!
        'send-daily-reminders': {
            'task': 'tasks.daily_deadline_reminders',
            'schedule': crontab(minute='*'), # In production, change to crontab(hour=9, minute=0)
        },
        # DEMO MODE: Runs every 2 minutes!
        'send-monthly-report': {
            'task': 'tasks.monthly_admin_report',
            'schedule': crontab(minute='*/2'), # In production, change to crontab(day_of_month='1', hour=0, minute=0)
        }
    }
    # ---------------------------------

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery