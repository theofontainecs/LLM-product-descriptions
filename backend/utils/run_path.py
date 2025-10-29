"""
Module pour gérer le chemin de configuration.
Créé pour éviter les imports circulaires.
"""

from pathlib import Path


class RunPath:
    """Class to manage the run path for configuration files."""

    BASE_DIR = Path(__file__).parent.parent
    config_path = BASE_DIR / "config" / "run.yaml"
    path = config_path

    @classmethod
    def set_path(cls, new_path):
        """Set a new path for the configuration file"""
        cls.path = Path(new_path)

    @classmethod
    def get_path(cls):
        """Get the current configuration path"""
        return cls.path
