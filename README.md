# Fastest exact 2-SAT in Python 3.13

Entry for [make.fun](https://make.fun) bounty
**Fastest exact 2-SAT in Python 3.13** (entry fee $0.40, prizes
1st $0.91 / 2nd $0.64 / 3rd $0.45).

## Method

DPLL-style trial + unit propagation over the implication graph (the
reference solver's own method), with an iterative-Tarjan SCC fallback
if propagation work exceeds a budget:

- Each clause (a OR b) becomes two implications (~a -> b, ~b -> a).
- Try a variable true and propagate implications; on a clash, undo and
  try false; a clash both ways means UNSAT. For 2-CNF a clash-free
  propagation extends to a full solution.
- The fallback is the linear Aspvall-Plass-Tarjan SCC algorithm, so the
  worst case stays linear.

Compared locally on the kit's public examples (p1-practice, p2-large),
the propagation solver was ~20% faster than iterative Tarjan alone.

## I/O

Run as `python3 main.py`. Reads the only `*.in` file in
`$MAKEFUN_INPUT_DIR` (default `/input`), writes the answer to
`$MAKEFUN_OUTPUT_DIR/<id>.out` (default `/output`). Per instance:
`SAT` + one line of `n` space-separated 0/1 values, or `UNSAT`.

## References

- https://www.aicassindra.com/blogs/algorithms/two_sat_via_scc.html
- https://www.aicassindra.com/blogs/algorithms/algo_2sat.html
- https://unseel.com/cs/two-sat

## License

MIT. See LICENSE.
