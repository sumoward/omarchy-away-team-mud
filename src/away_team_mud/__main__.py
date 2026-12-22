"""Allow ``python -m away_team_mud``."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
