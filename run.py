
"""Entry point for running the Offline Hour application.

In Step 2 (Project Setup), this starter file verifies that the virtual
environment, configuration, and Flask dependency load properly.
In Step 4 (Flask Backend Setup), this will invoke create_app() to start
the Flask web server.
"""

from dotenv import load_dotenv
from importlib.metadata import version

from config import DevelopmentConfig

# Load environment variables from a local .env file if one exists
load_dotenv()


def verify_skeleton():
    """Confirm the starter skeleton and configuration load cleanly."""

    print("Offline Hour — Project Skeleton Ready")
    print(f"Flask version: {version('flask')}")
    print(f"Database target: {DevelopmentConfig.DATABASE_PATH}")


if __name__ == "__main__":
    verify_skeleton()
