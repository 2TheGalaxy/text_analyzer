"""
pywc - Python Word/Character/Line Counter with Sequence Analysis

This script is an advanced version of the traditional 'wc' utility.
Instead of just counting totals, it allows users to analyze sequences
(n-grams) of words, characters, or lines. Users can rank the most or
least frequent sequences, apply offsets, and reverse the results.

Arguments follow a specific syntax:
--[TYPE][LENGTH][SIDE][COUNT]-[OFFSET][REVERSE]
All parameters except [TYPE] are optional.

If no arguments are provided before a file, the script defaults to
counting total lines, total words, and total characters.
"""

import sys
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


def help():
    """Displays usage instructions and examples."""
    print(
        """
Usage: pywc [-<arg 1> -<arg 2> ...] <file>
    --w / --word : Count words (separated by whitespace)
    --c / --char : Count characters
    --l / --line : Count lines
    
Argument Format:
    --[TYPE][SEQ_LENGTH][SIDE][RANK_COUNT]-[OFFSET][REVERSE]

    [TYPE]       : w, word, c, char, l, line
    [SEQ_LENGTH] : e.g., 2, 3 (default: 1)
    [SIDE]       : t, top, b, bottom
    [RANK_COUNT] : e.g., 20 (default: 10, requires [SIDE])
    -[OFFSET]    : e.g., -10 (default: 0, requires [SIDE])
    [REVERSE]    : r, reverse

Examples:
    $ ./pywc --c --top5-2 file.txt
    $ ./pywc --w2t20-10r text.txt
    $ ./pywc --word2top20-10reverse text.txt
    $ ./pywc --w t1.txt t2.txt --lt t3.txt --c3b10 t4.txt
        """
    )


@dataclass
class Args:
    """Stores the parsed parameters from a single command line argument."""

    data_type: str
    type_count: int = 1
    side: Optional[str] = None
    count: Optional[int] = None
    position: Optional[int] = None
    reverse: bool = False


@dataclass
class FileEntry:
    """Groups a target file with the list of arguments applied to it."""

    file: Path
    args: list[Args] = field(default_factory=list)


@dataclass
class FileData:
    """Stores the processed analytical data for a specific file."""

    file: Path
    data: list = field(default_factory=list)


def parse_arg(arg: str) -> Args | None:
    """
    Parses a string argument using a regular expression to extract
    the requested type, sequence length, ranking side, count, offset, and reverse flag.
    """
    if not arg.startswith("--"):
        return None

    # Regex pattern to extract individual optional blocks from the argument string
    pattern = r"^--(?P<data_type>line|word|char|l|w|c)(?P<type_count>\d+)?(?:(?P<side>top|bottom|t|b)(?P<count>\d+)?(?:-(?P<position>\d+))?)?(?P<reverse>reverse|r)?$"
    match = re.match(pattern, arg)

    if not match:
        return None

    # Normalize data type to full words
    d_type = match.group("data_type")
    if d_type in ("w", "word"):
        data_type = "word"
    elif d_type in ("c", "char"):
        data_type = "char"
    else:
        data_type = "line"

    # Default sequence length is 1 if not provided
    type_count = int(match.group("type_count")) if match.group("type_count") else 1

    # Normalize ranking side and related pagination values
    side_raw = match.group("side")
    side = None
    count = None
    position = None

    if side_raw:
        if side_raw in ("t", "top"):
            side = "top"
        elif side_raw in ("b", "bottom"):
            side = "bottom"

        # Default top/bottom count to 10, default offset to 0
        count = int(match.group("count")) if match.group("count") else 10
        position = int(match.group("position")) if match.group("position") else 0

    reverse = bool(match.group("reverse"))

    return Args(
        data_type=data_type,
        type_count=type_count,
        side=side,
        count=count,
        position=position,
        reverse=reverse,
    )


def get_entries(args: list[str]) -> list[FileEntry] | None:
    """
    Iterates through command line arguments, pairing parameter flags with
    their respective target files. Applies default arguments if none are given.
    """
    parsed: list[FileEntry] = []
    current_args: list[Args] = []

    for arg in args:
        if arg.startswith("--"):
            parsed_arg = parse_arg(arg)
            if parsed_arg is None:
                print(f"Error parsing argument: {arg}")
                return None
            current_args.append(parsed_arg)
        else:
            file_path = Path(arg)
            if not file_path.exists() or not file_path.is_file():
                print(f"File does not exist or is not a file: {arg}")
                return None

            # If no arguments were specified before the file, apply defaults
            if not current_args:
                defaults = [
                    parse_arg("--line"),
                    parse_arg("--word"),
                    parse_arg("--char"),
                ]
                current_args = [arg for arg in defaults if arg is not None]

            parsed.append(FileEntry(file=file_path, args=current_args))
            current_args = []  # Reset the argument buffer for the next file

    # If arguments are left over at the end without a file, flag it as an error
    if current_args:
        print("Error: Arguments provided without a target file at the end.")
        return None

    return parsed


def get_file_info(entries: list[FileEntry]) -> list[FileData]:
    """
    Reads the files and generates sequences (n-grams) based on the parsed
    arguments, then counts and sorts them as requested.
    """
    result = []
    for entry in entries:
        file_entry = FileData(file=entry.file)

        try:
            with open(entry.file, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception as e:
            print(f"Error reading file {entry.file}: {e}")
            continue

        lines = text.splitlines()
        words = text.split()
        chars = list(text)

        data_types = {
            "line": lines,
            "word": words,
            "char": chars,
        }

        for arg in entry.args:
            source_data = data_types[arg.data_type]
            actual_length = len(source_data)

            actual_type_count = (
                min(arg.type_count, actual_length) if actual_length > 0 else 0
            )

            # Generate n-grams (sequences of characters, words, or lines)
            sequences = []
            if actual_length >= actual_type_count and actual_type_count > 0:
                for i in range(actual_length - actual_type_count + 1):
                    seq_elements = source_data[i : i + actual_type_count]
                    if arg.data_type == "char":
                        seq = "".join(seq_elements)
                    elif arg.data_type == "word":
                        seq = " ".join(seq_elements)
                    else:  # line
                        # Replace newline with a literal "\n" string for safe printing
                        seq = "\\n".join(seq_elements)
                    sequences.append(seq)

            rslt = {
                "data_type": arg.data_type,
                "actual_type_count": actual_type_count,  # Use actual count for printing
                "total": len(sequences),
                "arg": arg,
            }

            if arg.side is not None and len(sequences) > 0:
                counter = Counter(sequences)

                # Sort descending for "top", ascending for "bottom"
                if arg.side == "top":
                    sorted_items = sorted(counter.items(), key=lambda x: (-x[1], x[0]))
                else:
                    sorted_items = sorted(counter.items(), key=lambda x: (x[1], x[0]))

                start = arg.position if arg.position is not None else 0
                count_val = arg.count if arg.count is not None else 10
                finish = start + count_val

                sliced_items = sorted_items[start:finish]

                # Create the ranking structure
                ranked_list = [
                    (start + i + 1, item[0], item[1])
                    for i, item in enumerate(sliced_items)
                ]

                # Apply reverse if requested
                if arg.reverse:
                    ranked_list.reverse()

                rslt["ranked"] = ranked_list

            file_entry.data.append(rslt)

        result.append(file_entry)

    return result


def print_data(data: list[FileData]) -> None:
    """Formats and prints the processed data in a clean, tabular format."""
    for entry in data:
        print(f"\n=== {entry.file.name} ===")
        for dt in entry.data:
            arg = dt["arg"]
            # Use actual_type_count so it doesn't print ridiculously high numbers
            title = f"{dt['actual_type_count']}-{dt['data_type']}(s)"
            print(f"Total {title}: {dt['total']}")

            if "ranked" in dt:
                side_info = f"{arg.side.capitalize()} {arg.count}"
                if arg.position > 0:
                    side_info += f" (offset {arg.position})"
                if arg.reverse:
                    side_info += " [Reversed]"

                print(f"Ranking: {side_info}")

                # TABLE HEADER
                print(f"{'Rank':<6} | {'Occurrences':<11} | Expression")
                print("-" * 50)

                # TABLE BODY
                for rank, seq, count in dt["ranked"]:
                    # Zamieniamy znaki specjalne na ich tekstowe odpowiedniki, by nie psuły tabeli
                    display_seq = (
                        seq.replace("\n", "\\n")
                        .replace("\r", "\\r")
                        .replace("\t", "\\t")
                    )

                    print(f"{rank:<6} | {count:<11} | '{display_seq}'")
        print()


def main():
    """Main execution block."""
    if len(sys.argv) < 2:
        help()
        sys.exit(1)

    file_entries = get_entries(sys.argv[1:])

    if file_entries is None:
        sys.exit(1)

    data = get_file_info(file_entries)
    print_data(data)


if __name__ == "__main__":
    main()
