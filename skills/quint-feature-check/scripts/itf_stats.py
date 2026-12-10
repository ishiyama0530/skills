#!/usr/bin/env python3
"""Summarize transition counts in one ITF trace or a directory of *.itf.json files."""

import argparse
import json
from pathlib import Path


def trace_length(path):
    with path.open(encoding="utf-8") as stream:
        trace = json.load(stream)
    states = trace.get("states") if isinstance(trace, dict) else None
    if not isinstance(states, list) or not states or not all(isinstance(s, dict) for s in states):
        raise ValueError("expected a nonempty array of state objects in 'states'")
    return len(states) - 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="one ITF file or a trace directory")
    source = parser.parse_args().path
    try:
        files = sorted(source.rglob("*.itf.json")) if source.is_dir() else [source]
        if not files:
            parser.error(f"{source}: no *.itf.json files")
        lengths = []
        for path in files:
            try:
                lengths.append(trace_length(path))
            except (OSError, ValueError) as error:
                parser.error(f"{path}: {error}")
    except OSError as error:
        parser.error(str(error))

    transitions = sum(lengths)
    print(json.dumps({
        "traces": len(lengths),
        "states": transitions + len(lengths),
        "transitions": transitions,
        "min_steps": min(lengths),
        "max_steps": max(lengths),
    }))


if __name__ == "__main__":
    main()
