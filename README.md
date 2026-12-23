# Last-Digit Gate Even-Square Sum

[![make.fun](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-even-square-sum-778c793c.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-even-square-sum-778c793c)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-even-square-sum-778c793c/shincanx/evensq-lastdigit-v4n8q2/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-even-square-sum-778c793c)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-first-to-pass-even-square-sum-778c793c/shincanx/evensq-lastdigit-v4n8q2/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-even-square-sum-778c793c)

Entry for the make.fun bounty "First-to-Pass Even-Square Sum":
https://make.fun/bounty/u-hazel-marten-61-8892-first-to-pass-even-square-sum-778c793c

`main.py` (Python 3.13, standard library only) reads whitespace-separated
integers and writes the sum of the squares of the even integers as one
decimal number. Parity is gated on each token's last byte before parsing,
so odd integers — even thousand-digit ones — are never materialised as
big integers. Even values are parsed and squared with exact arbitrary
precision, the decimal conversion cap is lifted for very large sums, and
a repeats-heavy input switches to a counting path that parses each
distinct value once. Empty or all-odd input answers `0`; negative evens
count like their positive twins.
