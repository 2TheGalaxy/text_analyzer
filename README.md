# pywc - Advanced Python Word & Sequence Counter

`pywc` is a powerful command-line utility inspired by the classic Unix `wc` (word count) tool. It goes beyond simple counting by offering **n-gram sequence analysis**, allowing you to find the most (or least) frequent sequences of words, characters, or lines in your files.

## Features

- **Count Everything:** Get total counts for lines, words, and characters.
- **Sequence Analysis (N-grams):** Analyze sequences of any length (e.g., pairs of words, triplets of characters).
- **Ranking System:** Find the top most frequent or bottom least frequent sequences.
- **Pagination & Offsets:** Start your ranking from a specific position (e.g., show top items from 10 to 20).
- **Multiple Files:** Process multiple files in a single command, applying different arguments to each file.
- **Clean Tabular Output:** Results are displayed in a clean, easily readable terminal table.

## Prerequisites

- Python 3.7+ (No external dependencies required, strictly uses standard library).

## Usage

Basic execution requires passing one or more files. By default, if no arguments are provided, `pywc` will print the total line, word, and character counts.

```bash
python pywc.py <file1> <file2>
Argument Syntax
Arguments must precede the file they apply to and follow this specific, flexible structure:

--[TYPE][SEQ_LENGTH][SIDE][RANK_COUNT]-[OFFSET][REVERSE]

[TYPE] (Required): The data type to analyze.

w or word

c or char

l or line

[SEQ_LENGTH] (Optional): Length of the sequence (n-gram). Default is 1.

[SIDE] (Optional): Sort by most or least frequent.

t or top

b or bottom

[RANK_COUNT] (Optional): How many items to display. Default is 10. (Requires SIDE)

-[OFFSET] (Optional): Starting rank position. Default is 0. (Requires SIDE)

[REVERSE] (Optional): Reverse the final ranking output.

r or reverse

Examples
1. Basic Word Count
Count only the total words in file.txt.

Bash
python pywc.py --w file.txt
2. Top 5 Characters
Find the 5 most frequently used characters.

Bash
python pywc.py --c --top5 file.txt
3. Sequence Analysis (2-word phrases)
Find the top 20 most frequent 2-word pairs, starting from the 10th position, and reverse the output order. Both short and long forms work:

Bash
# Short form
python pywc.py --w2t20-10r file.txt

# Long form
python pywc.py --word2top20-10reverse file.txt
4. Complex Multi-File Analysis
Apply different rules to different files in one command:

Bash
python pywc.py --w t1.txt t2.txt --lt t3.txt --c3b10 t4.txt
t1.txt: Counts only words.

t2.txt: No specific args, applies default (lines, words, chars).

t3.txt: Counts lines and shows the top 10 most frequent lines.

t4.txt: Counts 3-character sequences and shows the 10 least frequent (bottom).

Example Output
Plaintext
=== main.py ===
Total 1-char(s): 9746
Ranking: Top 10

Rank   | Occurrences | Expression
--------------------------------------------------
1      | 2817        | ' '
2      | 618         | 'e'
3      | 577         | 't'
4      | 423         | 'a'
5      | 422         | 'r'
License
MIT License
```
