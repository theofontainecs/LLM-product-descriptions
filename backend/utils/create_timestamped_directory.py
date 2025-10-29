"""Utility for creating timestamped directories."""


from datetime import datetime
import os


def create_timestamped_directory(directory: str, filename_prefix: str):
    """Create a directory with timestamp for storing glossary files."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    directory = f"{directory}/{filename_prefix}_{timestamp}"
    os.makedirs(directory, exist_ok=True)
    return directory
