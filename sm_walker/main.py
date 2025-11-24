import argparse
import logging
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

from sm_walker import RemoteStateMachine, StateExplorer, render, walk


def parse_args():
    parser = argparse.ArgumentParser(description="State Machine Walker")
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Verbose output."
    )
    parser.add_argument("--host", help="hostname:port server is on.")
    parser.add_argument(
        "output",
        help="Filename to save state visualisation to (png)",
        type=Path,
    )
    args = parser.parse_args()

    env_host = os.environ.get("SMW_HOST", None)
    if not env_host and not args.host:
        print("Host not specified. Use --host or set SMW_HOST env variable.")
        sys.exit(1)
    elif not args.host:
        args.host = env_host

    return args


def split_host(host: str):
    res = urlparse(f"//{host}")
    return (res.hostname, int(res.port))


def main():
    args = parse_args()

    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO)
    host, port = split_host(args.host)

    with RemoteStateMachine(host, port) as sm:
        explorer = StateExplorer(sm)
        walk(explorer)
        render(explorer, args.output)
