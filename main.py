"""
script that will count the number of words and characters in a file
"""

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional


def help():
    print(
        """
    Usage: pywc [-<arg 1> -<arg 2> ...] <file>
        -w : Count words (separated by whitespace)
        -c : Count characters
        -r : reverse order
        -topXatY | tXaY : list top X elements starting from Y position,
                          if no X provided, list all starting from Y,
                          if no Y provided, start from the beginning
        -topX | -tX : list top X elements (all if no X provided)
        -bottomXatY | bXaY : list bottom X elements starting from Y position,
                             if no X provided, list all starting from Y,
                             if no Y provided, start from the bottom
        -bottomX | bX : list bottom X elements (all if no X provided)
        
        Example:
        
        $./pywc -c -top5at2
        -> suppose we have top [a,b,c,d,e,f,g,h] characters in a file
        -> they have places:    1 2 3 4 5 6 7 8
        -> and top 5 at 2 is:     ^-------^
        Output:
            2: b
            3: c
            4: d
            5: e
            6: f
            
        Other examples:

    """
    )


POSSIBLE_ARGS = {
    "data_type": ["line", "word", "char"],
    "side": ["top", "bottom"],
}

_POSSIBLE_ARGS = {
    k: sorted([v[0] for v in vals], key=len, reverse=True)
    for k, vals in POSSIBLE_ARGS.items()
}

assert all(len(vals) == len(set(vals)) for vals in _POSSIBLE_ARGS.values())


@dataclass
class Args:
    data_type: str
    type_count: int = 1
    side: Optional[str] = None
    count: Optional[int] = None
    position: Optional[int] = None
    reverse: Optional[bool] = None


@dataclass
class FileEntry:
    file: Path = None
    args: list[Args] = []


def parse_arg(arg: str) -> Args | None:
    assert arg.startswith("-")
    curr = arg[1:]
    i = 0
    j = 1
    result = Args("")
    while max(i, j) < len(arg):
        if arg[i:j]


def get_entries(args: list[str]) -> list[FileEntry] | None:
    parsed: list[FileEntry] = []
    i = 0
    j = 0
    while max(i, j) < len(args):
        entry = FileEntry()
        file_found = False
        while not file_found and i < len(args):
            curr_file = args[i]
            if curr_file.startswith("-"):
                i += 1
                continue
            file = Path(".") / curr_file
            entry.file = file
            file_found = True
        if not file_found or not entry.file.exists() or not entry.file.is_file():
            return None
        if j == i:
            default_case = _POSSIBLE_ARGS["data_type"].join("")
            for char in default_case:
                curr_default = parse_arg("-" + char)
                assert curr_default is not None
                entry.args.append(curr_default)
        while j < i:
            curr_arg = parse_arg(args[j])
            if curr_arg is None:
                return None
            entry.args.append(curr_arg)
            j += 1
        parsed.append(entry)


def get_file_info(args):

    pass


def parse_args2(args: list) -> list | None:
    parsed = []
    fn_arg: list[Args] = []
    ok = False
    for item in args:
        if item[0] == "-":
            ok = False
            item = item.strip("-")
            alpha = item
            digit = item
            for j in range(len(item)):
                if item[j].isalpha():
                    digit[j] = " "
                elif item[j].isdigit():
                    alpha[j] = " "
                elif item[j] != "-":
                    return None

            alpha = alpha.strip()
            reverse = False
            if alpha[-1] == "r":
                reverse = True
                alpha == alpha[:-1]

            s_alpha = alpha.split()
            s_digit = digit.split()

            if (
                len(s_alpha) != 2
                or len(s_digit) != 2
                or s_alpha[0] not in "wcl"
                or s_alpha[1] not in "tb"
                or not s_digit[0].isdigit()
                or not s_digit[1].replace("-", "").isdigit()
            ):
                return None

            count = int(s_digit[1].split("-")[0])
            start = int(s_digit[1].split("-")[1] if "-" in s_digit[1] else 0)

            fn_arg += [[s_alpha[0], int(s_digit[0]), s_alpha[1], count, start, reverse]]
            continue

        file = Path(".").joinpath(item)
        if not file.exists() or not file.is_file():
            return None
        parsed += [file, fn_arg if fn_arg else default]
        fn_arg = []
        ok = True

    if not ok:
        return None

    return parsed


def main():
    if len(sys.argv) < 2:
        help()
        sys.exit(1)


if __name__ == "__main__":
    main()
