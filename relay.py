"""relay: small CLI for the planner/executor workflow. Rules are in PROTOCOL.md."""
import sys

from relaykit.cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
