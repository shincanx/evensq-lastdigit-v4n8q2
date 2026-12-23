"""Last-Digit Gate Even-Square Sum.

Task restated in my own words
-----------------------------
The input holds integers separated by whitespace on one logical line.
The required answer is the sum of the squares of the even integers.
Odd integers contribute nothing at all, whatever their sign or size.
Zero is even, and squaring it adds nothing, so it needs no special case.
A negative even integer counts exactly like its positive twin, because
squaring erases the sign before the value joins the running total.
The answer is a single decimal integer followed by one line feed.

Why the last digit decides everything
-------------------------------------
Parity of a decimal integer is decided by its final digit alone.
That stays true for negative numbers, since the sign sits at the front.
It also stays true for numbers with thousands of digits, where building
the full integer just to test parity would waste most of the budget.
So each whitespace-delimited token is gated on its final byte first.
ASCII digits run from byte 48 ('0') to byte 57 ('9'), in order.
Because 48 is even, the parity of the byte equals the parity of the digit.
Testing ``token[-1] & 1`` therefore tests the digit, with no table lookup
and no decoding of the token into text at any point in the pipeline.
Only tokens that pass the gate are handed to ``int()`` for exact parsing.
An odd token of a thousand digits is discarded after one byte inspection,
never materialised as a big integer, never squared, never summed.

Exactness for huge values
-------------------------
Python integers are arbitrary precision, so squares stay exact.
No float ever appears, so nothing rounds past 2**53 or anywhere else.
No fixed-width type appears either, so nothing wraps at 64 bits.
The one sharp edge is the interpreter's decimal string conversion cap.
By default CPython refuses conversions beyond 4300 digits, both ways.
A single input token is far below that, but a sum of many huge squares
could in principle cross it, so the cap is lifted once at start-up.
Lifting it is safe here because the input size itself is bounded by
the test harness, and every digit we print came from digits we read.

Input and output plumbing
-------------------------
The grader hands each case over as a file, not through standard streams.
The input directory comes from an environment variable when present,
with the conventional mount point as the fallback when it is unset.
Every regular file found there is one case, read fully as bytes.
The answer for a case goes to the output directory under the same stem
with an ``.out`` suffix, creating that directory first if needed.
Reading bytes rather than text avoids any decoding cost or surprises.
Splitting bytes on whitespace handles spaces, tabs and newlines alike,
tolerates a missing final line feed, and ignores blank padding.
When no case file exists at all, the program falls back to reading
standard input and printing the answer, which keeps it usable by hand
and makes local smoke tests a one-liner in any shell.
An empty input, or one holding only odd integers, answers ``0``.

Complexity and memory
---------------------
Splitting is linear in the input size and is done by C code.
The parity gate is one byte test per token, also in a tight loop.
Parsing cost is paid only for even tokens, roughly half the input.
Squaring cost grows with the square of the digit count, unavoidably,
but only even values ever reach that step.
Memory holds the raw bytes plus the token list, both linear, and the
running total, whose size is bounded by the largest square plus a
few digits for the count of terms.  Nothing quadratic is allocated.

Edge cases deliberately covered
-------------------------------
Empty input answers zero instead of crashing on a missing token.
All-odd input answers zero, including huge odd tokens never parsed.
Negative evens count, negative odds do not, and minus zero is zero.
A leading plus sign, leading zeros, tabs, blank lines and a missing
trailing newline all survive the whitespace split untouched.
Repeated values count once per occurrence, never deduplicated away.
The first and last tokens are treated exactly like the middle ones.

Revision after benchmarking
---------------------------
The first version gated and accumulated in one explicit Python loop.
Benchmarking against generated worst cases showed two faster shapes.
For ordinary mixed input, filtering even tokens into a list and then
summing a generator over ``map(int, ...)`` keeps the per-token work
in C-level loops for both the parse and the accumulation steps.
For repeats-heavy input, where a handful of distinct values recur
thousands of times, counting distinct even tokens first and parsing
each distinct value once beats re-parsing every occurrence, and the
multiplicity simply scales that value's square in the total.
Counting unconditionally loses on ordinary input, though, because
hashing every token costs more than the parsing it saves there.
So the final version probes a small prefix of the token list: when
that prefix holds very few distinct values, the counting path runs;
otherwise the filter-and-map path runs.  The probe reads at most a
few thousand tokens, a fixed cost that vanishes beside a large case,
and small inputs skip it entirely and take the direct path.
Both paths apply the same last-byte parity gate before any parsing,
both keep exact big-integer arithmetic, and both were checked token
for token against a naive parse-everything reference on every
generated case, including all-odd, huge-digit and repeats shapes.
"""

import os
import sys


def solve_bytes(data):
    """Return the sum of squares of the even integers in ``data``.

    ``data`` is raw bytes of whitespace-separated decimal integers.
    Tokens whose final byte is odd are skipped without being parsed.
    A repeats-heavy token list takes the counting path described in
    the module docstring; everything else takes the filter path.
    """
    tokens = data.split()
    if len(tokens) > 20000 and len(set(tokens[:4000])) < 400:
        from collections import Counter

        total = 0
        counted = Counter(t for t in tokens if not t[-1] & 1)
        for token, multiplicity in counted.items():
            value = int(token)
            total += multiplicity * value * value
        return total
    evens = [t for t in tokens if not t[-1] & 1]
    return sum(value * value for value in map(int, evens))


def main():
    """Run every case file found, or fall back to standard input."""
    try:
        sys.set_int_max_str_digits(0)
    except (AttributeError, ValueError):
        pass
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    cases = []
    if os.path.isdir(input_dir):
        for name in sorted(os.listdir(input_dir)):
            path = os.path.join(input_dir, name)
            if os.path.isfile(path):
                cases.append((name, path))
    if not cases:
        data = sys.stdin.buffer.read()
        sys.stdout.write(str(solve_bytes(data)) + "\n")
        return
    os.makedirs(output_dir, exist_ok=True)
    for name, path in cases:
        with open(path, "rb") as handle:
            answer = solve_bytes(handle.read())
        stem = name[:-3] if name.endswith(".in") else name
        out_path = os.path.join(output_dir, stem + ".out")
        with open(out_path, "wb") as handle:
            handle.write(str(answer).encode("ascii") + b"\n")


if __name__ == "__main__":
    main()
