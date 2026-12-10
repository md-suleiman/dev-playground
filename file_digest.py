"""Compute or verify the SHA-256 digest of a file.

Run: python file_digest.py archive.zip [--expect HEX_DIGEST]
Test: python -m doctest -v file_digest.py
Exit codes: 0 success, 1 mismatch, 2 file or usage error.
"""
import argparse
import hashlib
import re
import sys


def sha256_stream(stream):
    """Read the stream in bounded chunks and return its hexadecimal digest.

    >>> from io import BytesIO
    >>> sha256_stream(BytesIO(b''))
    'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
    >>> data = b'abc' * 500_000
    >>> sha256_stream(BytesIO(data)) == hashlib.sha256(data).hexdigest()
    True
    """
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest()


def expected_digest(value):
    """Validate and normalize a SHA-256 value supplied on the command line.

    >>> expected_digest('AB' * 32) == 'ab' * 32
    True
    >>> expected_digest('xyz')
    Traceback (most recent call last):
        ...
    argparse.ArgumentTypeError: expected 64 hexadecimal characters
    """
    if re.fullmatch(r"[0-9A-Fa-f]{64}", value) is None:
        raise argparse.ArgumentTypeError("expected 64 hexadecimal characters")
    return value.lower()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", help="path of the file to hash")
    parser.add_argument("--expect", type=expected_digest, help="expected SHA-256 in hex")
    args = parser.parse_args()
    try:
        with open(args.file, "rb") as stream:
            digest = sha256_stream(stream)
    except OSError as exc:
        print(exc, file=sys.stderr)
        return 2
    print(digest)
    if args.expect is not None and digest != args.expect:
        print(f"SHA-256 mismatch: expected {args.expect}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
