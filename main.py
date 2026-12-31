
# Task 2: Data File Parser Package and CLI

import csv
import re
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent
EXPORT_DIR = BASE_DIR / "exports"

GOOD_FILE = BASE_DIR / "good_lines.csv"
BROKEN_FILE = BASE_DIR / "broken_lines.csv"


def check_checksum(line):
    """Check the KL3 checksum using XOR."""
    body, checksum = line.rsplit("|", 1)

    result = 0
    for character in body:
        result ^= ord(character)

    expected = f"{result:02X}"
    return checksum.upper() == expected


def valid_quantity(value):
    """Check whether quantity is a valid decimal number."""
    return bool(re.fullmatch(r"\d+(?:[.,]\d+)?", value))


def main():
    good_lines = []
    broken_lines = []

    files = sorted(EXPORT_DIR.glob("*.kl3"))

    if not files:
        print("No KL3 files found in exports folder.")
        return

    print("Task 2: Data File Parser Package and CLI")
    print("----------------------------------------")

    total_lines = 0

    # Read all 32 export files using one loop
    for file_path in files:

        file_line_count = 0

        with file_path.open("r", encoding="utf-8-sig") as file:
            for line_number, line in enumerate(file, start=1):

                raw_line = line.strip()

                if not raw_line:
                    continue

                file_line_count += 1
                total_lines += 1

                # Ignore header lines and non-record lines
                if raw_line.startswith("#"):
                    continue

                if not raw_line.startswith("R|"):
                    continue

                fields = raw_line.split("|")
                reason = ""

                # Rule 1: Exactly 9 fields
                if len(fields) != 9:
                    reason = "malformed"

                # Rule 2: Correct checksum
                elif not check_checksum(raw_line):
                    reason = "bad_checksum"

                # Rule 3: Quantity must be numeric
                elif not valid_quantity(fields[4]):
                    reason = "invalid_quantity"

                if reason:
                    broken_lines.append([
                        file_path.name,
                        line_number,
                        raw_line,
                        reason
                    ])
                else:
                    good_lines.append([
                        file_path.name,
                        line_number,
                        raw_line
                    ])

        print(f"{file_path.name}: {file_line_count} lines")

    # Save accepted lines
    with GOOD_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["file_name", "line_number", "raw_line"])
        writer.writerows(good_lines)

    # Save broken lines with reasons
    with BROKEN_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "file_name",
            "line_number",
            "raw_line",
            "reason"
        ])
        writer.writerows(broken_lines)

    print("\nProcessing completed!")
    print(f"Files read: {len(files)}")
    print(f"Total non-empty lines: {total_lines}")
    print(f"Good lines: {len(good_lines)}")
    print(f"Broken lines: {len(broken_lines)}")
    print("Created good_lines.csv")
    print("Created broken_lines.csv")


if __name__ == "__main__":
    main()
