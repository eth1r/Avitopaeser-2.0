import logging.config
import os
import yaml


def setup_logging(config_path: str | None = None) -> None:
    root = os.getcwd()
    path = config_path or os.path.join(root, "config", "logging.yaml")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        logging.config.dictConfig(config)
    else:
        logging.basicConfig(level=logging.INFO)



