from django.apps import AppConfig


class AuthAppConfig(AppConfig):
    name = "apps.auth_app"

    def ready(self):
        import apps.auth_app.signals
