from __future__ import annotations
import os
import sys
import json

def parse_config(config_path='config.json'):
    
    # load the config file
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"No config file found at '{config_path}'")

    with open(config_path, 'r') as f:
        config = json.load(f)

    # parse CLI arguments like --key=value
    for arg in sys.argv[1:]:
        if not arg.startswith('--'):
            continue
        if '=' not in arg:
            raise ValueError(f'Invalid argument format: "{arg}". Expected --key=value')
        key, value = arg[2:].split('=', 1)

        # parse value as JSON to preserve data types
        try:
            parsed_value = json.loads(value)
        except json.JSONDecodeError:
            parsed_value = value

        config[key] = parsed_value

    return config