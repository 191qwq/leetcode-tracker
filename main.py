"""LeetCode Tracker - Entry point."""

import sys
import os

# Ensure the project root is on sys.path so `src` package is importable
project_dir = os.path.dirname(os.path.abspath(__file__))
if project_dir not in sys.path:
    sys.path.insert(0, project_dir)

from src.app import LeetCodeTrackerApp


def main():
    app = LeetCodeTrackerApp()
    app.run()


if __name__ == "__main__":
    main()
