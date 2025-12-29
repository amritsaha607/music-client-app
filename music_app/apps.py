import sys
import threading
import time

import schedule
from django.apps import AppConfig


class CronThread(threading.Thread):
    def run(self):
        print("Started cron thread")
        while True:
            schedule.run_pending()
            time.sleep(1)


class MusicAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'music_app'

    def ready(self):
        is_runserver = 'runserver' in sys.argv
        is_manage_py = any(arg.casefold().endswith("manage.py")
                           for arg in sys.argv)

        if is_manage_py and is_runserver:
            CronThread().start()

        return super().ready()
