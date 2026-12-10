# dev-playground

Two standalone Python utilities for checking UTF-8 JSON Lines logs and verifying downloaded files. Both use the Python standard library. Run the commands below from the repository root with Python 3.8 or newer. On Windows, `py` can replace `python`.

## Validate JSON Lines

```sh
python jsonl_check.py events.jsonl
python jsonl_check.py - < events.jsonl
```

With no filename or with `-`, the validator reads standard input. Each line must contain one JSON value. Blank lines, malformed UTF-8 and nonstandard numbers such as `NaN` produce diagnostics on standard error. Each diagnostic gives the source and the one-based record number. The validator continues through the rest of the input and stays silent if every record is valid.

## Compute or verify SHA-256

```sh
python file_digest.py release.zip
python file_digest.py release.zip --expect YOUR_64_CHARACTER_SHA256
```

Replace the placeholder with the hexadecimal digest supplied by the publisher. Uppercase and lowercase hex are accepted. The tool reads the file in 1 MiB chunks and prints the computed digest to standard output, including on a mismatch.

| Exit code | JSON Lines validator | SHA-256 verifier |
| --- | --- | --- |
| 0 | All records valid, including an empty input | Digest computed or verified |
| 1 | One or more invalid records | Digest mismatch |
| 2 | Argument or file error | Argument or file error |

## Run the tests

```sh
python -m unittest discover -s tests -v
```

This runs the examples embedded in both scripts and exercises their command-line interfaces with temporary files and piped input.
