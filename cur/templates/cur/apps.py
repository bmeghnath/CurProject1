from django.apps import AppConfig

class curConfig(AppConfig):
    name = 'cur'
    def ready(self):
        import cur.templates.cur.signals

