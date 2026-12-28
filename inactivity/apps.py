"""App config for Inactivity."""

from django.apps import AppConfig

from inactivity import __version__


class InactivityConfig(AppConfig):
    """App config for Inactivity."""

    name = "inactivity"
    label = "inactivity"
    verbose_name = f"Inactivity v{__version__}"
