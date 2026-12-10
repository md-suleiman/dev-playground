"""Validate UTF-8 JSON Lines logs one record at a time.

Run: python jsonl_check.py events.jsonl (or pipe records to stdin).
Test: python -m doctest -v jsonl_check.py
Exit codes: 0 valid, 1 invalid records, 2 file or usage error.
"""
import argparse
import json
import sys
from contextlib import nullcontext


def reject_constant(token):
    raise ValueError(f"{token} is not a JSON number")


def invalid_records(lines):
    r"""Yield (line number, diagnostic) for each malformed record.

    >>> list(invalid_records([b'{"ok": true}\r\n', b'null', b'42']))
    []
    >>> [n for n, _ in invalid_records([b'{}', b'\n', b'bad', b'[]'])]
    [2, 3]
    >>> [n for n, _ in invalid_records([b'Infinity', b'-Infinity', b'NaN'])]
    [1, 2, 3]
    >>> list(invalid_records([b'"\xff"']))
    [(1, 'invalid UTF-8 at byte 2')]
    >>> list(invalid_records([]))
    []
    """
    for number, raw in enumerate(lines, 1):
        try:
            # Validate the number grammar without materializing numeric values.
            json.loads(
                raw.decode("utf-8"),
                parse_int=str,
                parse_float=str,
                parse_constant=reject_constant,
            )
        except UnicodeDecodeError as exc:
            yield number, f"invalid UTF-8 at byte {exc.start + 1}"
        except (ValueError, RecursionError) as exc:
            yield number, str(exc)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", nargs="?", default="-", help="JSON Lines file or - for stdin")
    path = parser.parse_args().file
    source = "<stdin>" if path == "-" else path
    invalid = False
    try:
        with (nullcontext(sys.stdin.buffer) if path == "-" else open(path, "rb")) as stream:
            for number, reason in invalid_records(stream):
                print(f"{source}:{number}: {reason}", file=sys.stderr)
                invalid = True
    except OSError as exc:
        print(exc, file=sys.stderr)
        return 2
    return int(invalid)


if __name__ == "__main__":
    sys.exit(main())
