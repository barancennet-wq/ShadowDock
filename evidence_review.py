"""Offline, bounded review of a user-selected JSON evidence file.

This module does not contact systems, collect data, or validate the truth of
observations. Its output describes the submitted evidence only.
"""
import argparse
import json
import os
import re
import stat
import sys
from pathlib import Path

MAX_BYTES = 256 * 1024
MAX_RECORDS = 1000
STATUSES = ("pass", "fail", "unknown")
KINDS = ("availability", "configuration", "integrity")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}", re.ASCII)


class InvalidEvidence(ValueError):
    """The input does not meet the supported schema."""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidEvidence("duplicate JSON object key")
        result[key] = value
    return result


def reject_constant(_):
    raise InvalidEvidence("non-finite JSON number")


def read_evidence(path):
    """Read at most the allowed bytes; never interpret strings as commands."""
    path = Path(path)
    if not stat.S_ISREG(path.stat().st_mode):
        raise InvalidEvidence("input must be a regular file")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise InvalidEvidence("input must be a regular file")
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise InvalidEvidence("input exceeds byte limit")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                          parse_constant=reject_constant)
    except (UnicodeError, json.JSONDecodeError, RecursionError, ValueError):
        raise InvalidEvidence("invalid or unsupported JSON") from None


def review(data):
    """Validate schema version 1 and return a deterministic, ID-free summary."""
    if type(data) is not dict or set(data) != {"schema", "records"}:
        raise InvalidEvidence("invalid top-level shape")
    if type(data["schema"]) is not int or data["schema"] != 1:
        raise InvalidEvidence("unsupported schema version")
    records = data["records"]
    if type(records) is not list or not 1 <= len(records) <= MAX_RECORDS:
        raise InvalidEvidence("record count out of range")
    summary = {kind: {status: 0 for status in STATUSES} for kind in KINDS}
    seen = set()
    for record in records:
        if type(record) is not dict or set(record) != {"id", "kind", "status"}:
            raise InvalidEvidence("invalid record shape")
        identifier, kind, status = (record[key] for key in ("id", "kind", "status"))
        if type(identifier) is not str or not IDENTIFIER.fullmatch(identifier):
            raise InvalidEvidence("invalid record ID")
        # A case-insensitive ID collision is ambiguous, not extra evidence.
        identifier = identifier.lower()
        if identifier in seen:
            raise InvalidEvidence("duplicate record ID")
        seen.add(identifier)
        if type(kind) is not str or kind not in KINDS:
            raise InvalidEvidence("unsupported record kind")
        if type(status) is not str or status not in STATUSES:
            raise InvalidEvidence("unsupported record status")
        summary[kind][status] += 1
    totals = {status: sum(summary[kind][status] for kind in KINDS)
              for status in STATUSES}
    return {"schema": 1, "record_count": len(records), "counts": summary,
            "totals": totals, "scope": "submitted_evidence_only"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="path to the local JSON evidence file")
    args = parser.parse_args(argv)
    try:
        result = review(read_evidence(args.file))
    except OSError:
        print("Error: evidence file could not be read.", file=sys.stderr)
        return 2
    except InvalidEvidence as exc:
        print(f"Error: {exc}.", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
