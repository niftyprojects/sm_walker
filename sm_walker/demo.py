#!/usr/bin/env python3
import argparse
import logging
from pathlib import Path

from sm_walker import StateExplorer, StateMachine, render, walk

logger = logging.getLogger(__name__)


class FakeMachine(StateMachine):
    def __init__(self):
        self.cur_state = "START"
        self.states = {
            "START": ["One", "Two", "Three"],
            "One": ["FINAL", "Four", "Five"],
            "Two": ["FINAL", "Two", "One"],
            "Three": ["FINAL", "FINAL", "FINAL"],
            "Four": ["One", "Two", "FINAL"],
            "Five": ["Three", "Four", "FINAL"],
        }

    @property
    def state(self) -> str:
        return self.cur_state

    @property
    def final_state(self) -> str:
        return "FINAL"

    def move(self, vertex: int) -> str:
        cur_state = self.states[self.state][vertex]
        self.cur_state = (
            cur_state if cur_state != self.final_state else "START"
        )
        return cur_state


def run_demo(outfile: Path):
    explorer = StateExplorer(FakeMachine())
    walk(explorer)
    render(explorer, outfile)


def main():
    parser = argparse.ArgumentParser(description="State Machine Walker Demo")
    parser.add_argument(
        "output",
        help="Filename to save state visualisation to (png)",
        type=Path,
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.DEBUG)
    run_demo(args.output)


if __name__ == "__main__":
    main()
