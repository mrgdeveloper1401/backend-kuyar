from django.apps import AppConfig


class BuildingAppConfig(AppConfig):
    name = "apps.building_app"

    def ready(self) -> None:
        import apps.building_app.signals
