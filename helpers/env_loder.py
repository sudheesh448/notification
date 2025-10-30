import os
from typing import Optional
from fastapi import HTTPException, status
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_env_variable(key: str) -> str:
    """
    Fetch an environment variable's value and raise a ValueError if not found.

    Args:
        key (str): The name of the environment variable.

    Returns:
        str: The value of the environment variable.

    Raises:
        ValueError: If the environment variable is not set.
    """
    try:
        value = os.getenv(key)
        if value is None:
            raise ValueError(f"Environment variable '{key}' is not set.")
        return value
    except ValueError as e:
        print(f"Error: {e}")  # This will print the error to the terminal
        raise