from django.apps import AppConfig


class JmjappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'jmjapp'

    def ready(self):
      import jmjapp.signals  