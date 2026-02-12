from importlib.metadata import metadata

APP_NAME: str = "quackonomics"  # package name in pyproject.toml
meta = metadata(APP_NAME)

AUTHOR: str = meta["Author"]
APP_NAME: str = meta["Name"]
VERSION: str = meta["Version"]
