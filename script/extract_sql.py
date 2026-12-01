"""Extract all tables from a MySQL dump (.sql) into individual CSV files."""

import argparse
import csv
import re
from pathlib import Path

ESCAPE_MAP = {
    "0": "\x00",
    "b": "\b",
    "n": "\n",
    "r": "\r",
    "t": "\t",
    "Z": "\x1a",
    "'": "'",
    '"': '"',
    "\\": "\\",
}

INSERT_RE = re.compile(r"^INSERT INTO `([^`]+)` \(([^)]+)\) VALUES (.*);\s*$")
TOKEN_RE = re.compile(r"'((?:[^'\\]|\\.)*)'|([(),])|([^(),'\s]+)")
ESC_RE = re.compile(r"\\(.)", re.DOTALL)


def unescape_mysql(value: str) -> str:
    """Decode MySQL backslash escape sequences inside a string literal."""
    if "\\" not in value:
        return value
    return ESC_RE.sub(lambda m: ESCAPE_MAP.get(m.group(1), m.group(1)), value)


def parse_values(values_str: str, expected_cols: int, table: str, lineno: int) -> list[list[str]]:
    """Parse a MySQL VALUES (...) tuple list into rows of string values."""
    rows: list[list[str]] = []
    in_row = False
    current_row: list[str] = []

    for match in TOKEN_RE.finditer(values_str):
        str_val, punct, bare = match.groups()
        if str_val is not None:
            if not in_row:
                raise ValueError(f"{table}:{lineno}: string literal outside row at {match.start()}")
            current_row.append(unescape_mysql(str_val))
        elif punct is not None:
            if punct == "(":
                if in_row:
                    raise ValueError(f"{table}:{lineno}: nested '(' at {match.start()}")
                in_row = True
                current_row = []
            elif punct == ")":
                if not in_row:
                    raise ValueError(f"{table}:{lineno}: unmatched ')' at {match.start()}")
                if len(current_row) != expected_cols:
                    raise ValueError(
                        f"{table}:{lineno}: expected {expected_cols} columns, "
                        f"got {len(current_row)} at {match.start()}"
                    )
                rows.append(current_row)
                in_row = False
        elif bare is not None:
            if not in_row:
                raise ValueError(f"{table}:{lineno}: bare token {bare!r} outside row at {match.start()}")
            current_row.append("" if bare == "NULL" else bare)

    if in_row:
        raise ValueError(f"{table}:{lineno}: unclosed row at end of line")
    return rows


def extract_sql_to_csv(sql_path: Path, out_dir: Path) -> dict[str, int]:
    """Stream INSERT statements from sql_path and write one CSV per table into out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    writers: dict[str, csv.writer] = {}
    files = {}
    counts: dict[str, int] = {}

    try:
        with sql_path.open("r", encoding="utf-8") as sql_file:
            for lineno, line in enumerate(sql_file, 1):
                if not line.startswith("INSERT INTO "):
                    continue
                match = INSERT_RE.match(line)
                if not match:
                    raise ValueError(f"Line {lineno} failed INSERT pattern: {line[:120]}")

                table = match.group(1)
                cols = [c.strip().strip("`") for c in match.group(2).split(",")]
                values_str = match.group(3)

                if table not in writers:
                    out_path = out_dir / f"{table}.csv"
                    out_file = out_path.open("w", encoding="utf-8", newline="")
                    files[table] = out_file
                    writer = csv.writer(out_file)
                    writer.writerow(cols)
                    writers[table] = writer
                    counts[table] = 0

                rows = parse_values(values_str, len(cols), table, lineno)
                writers[table].writerows(rows)
                counts[table] += len(rows)
    finally:
        for out_file in files.values():
            out_file.close()

    return counts


def main() -> None:
    default_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Extract MySQL dump tables to CSV files.")
    parser.add_argument(
        "sql_file",
        nargs="?",
        type=Path,
        default=default_dir / "olist_db.sql",
        help="Path to the .sql dump file (default: olist_db.sql next to this script)",
    )
    parser.add_argument(
        "-o",
        "--out-dir",
        type=Path,
        default=default_dir,
        help="Output directory for extracted CSV files (default: script directory)",
    )
    args = parser.parse_args()

    counts = extract_sql_to_csv(args.sql_file, args.out_dir)
    for table, count in counts.items():
        size = (args.out_dir / f"{table}.csv").stat().st_size
        print(f"{table}.csv: {count} rows, {size:,} bytes")


if __name__ == "__main__":
    main()
