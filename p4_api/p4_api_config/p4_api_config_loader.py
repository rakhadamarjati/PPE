import yaml
import os

def config_loader():
    """
    Loads the configuration YAML file for the API directory of the project.
    """
    config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "p4_api_config.yaml"))
    with open(config_path, 'r') as file:
        return yaml.safe_load(file)
    
CONFIG = config_loader()