#!/usr/bin/env python3
"""2-SAT v3: DPLL-style trial + unit propagation (the reference's own
method: "it gives a variable a value, passes on what follows, and takes
that back and tries the other value if a clause clashes"), with an
iterative-Tarjan SCC fallback if propagation work exceeds a budget.

For 2-CNF, trial propagation is sound: if setting x true propagates to a
clash, x must be false in every solution; if it propagates cleanly, x=true
extends to a full solution. The fallback keeps the worst case linear.
"""
import os


def _tarjan(n, adj):
    N = 2 * n
    index = [-1] * N
    low = [0] * N
    onstack = bytearray(N)
    comp = [-1] * N
    stack = []
    counter = 0
    ncomp = 0
    for root in range(N):
        if index[root] != -1:
            continue
        index[root] = low[root] = counter
        counter += 1
        stack.append(root)
        onstack[root] = 1
        work = [(root, iter(adj[root]))]
        while work:
            v, it = work[-1]
            advanced = False
            for w in it:
                if index[w] == -1:
                    index[w] = low[w] = counter
                    counter += 1
                    stack.append(w)
                    onstack[w] = 1
                    work.append((w, iter(adj[w])))
                    advanced = True
                    break
                elif onstack[w] and index[w] < low[v]:
                    low[v] = index[w]
            if advanced:
                continue
            work.pop()
            if work:
                p = work[-1][0]
                if low[v] < low[p]:
                    low[p] = low[v]
            if low[v] == index[v]:
                while True:
                    w = stack.pop()
                    onstack[w] = 0
                    comp[w] = ncomp
                    if w == v:
                        break
                ncomp += 1
    assign = [0] * n
    for i in range(n):
        t = 2 * i
        f = t + 1
        if comp[t] == comp[f]:
            return None
        assign[i] = 1 if comp[t] < comp[f] else 0
    return assign


def solve_one(n, clauses, budget=400000):
    """Returns assignment list or None. budget caps propagation edge
    visits; over budget -> Tarjan fallback."""
    N = 2 * n
    adj = [[] for _ in range(N)]
    for a, b in clauses:
        la = 2 * (a - 1) if a > 0 else 2 * (-a - 1) + 1
        lb = 2 * (b - 1) if b > 0 else 2 * (-b - 1) + 1
        adj[la ^ 1].append(lb)
        adj[lb ^ 1].append(la)

    val = [0] * (n + 1)  # 1-based vars: 0 unassigned, 1 true, -1 false
    work = [0]  # edge-visit counter in a box

    def propagate(first_var, first_val):
        """Try first_var=first_val, propagate implications. On clash,
        undo everything this call assigned and return False."""
        trail = []
        queue = []
        v = first_var
        val[v] = first_val
        trail.append(v)
        queue.append(2 * (v - 1) if first_val == 1 else 2 * (v - 1) + 1)
        head = 0
        while head < len(queue):
            lit = queue[head]
            head += 1
            for w in adj[lit]:
                work[0] += 1
                if work[0] > budget:
                    return None  # signal: over budget
                j = w // 2 + 1
                want = 1 if (w & 1) == 0 else -1
                cur = val[j]
                if cur == 0:
                    val[j] = want
                    trail.append(j)
                    queue.append(w)
                elif cur != want:
                    for u in trail:
                        val[u] = 0
                    return False
        return True

    for i in range(1, n + 1):
        if val[i] != 0:
            continue
        r = propagate(i, 1)
        if r is None:
            return _tarjan(n, adj)
        if not r:
            r = propagate(i, -1)
            if r is None:
                return _tarjan(n, adj)
            if not r:
                return None
    return [1 if val[i] == 1 else 0 for i in range(1, n + 1)]


def solve_all(nums):
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        clauses = [(nums[pos + 2 * i], nums[pos + 2 * i + 1]) for i in range(m)]
        pos += 2 * m
        out.append(solve_one(n, clauses))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    in_path = os.path.join(in_dir, names[0])
    with open(in_path, "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    results = solve_all(nums)
    out_lines = []
    for ans in results:
        if ans is None:
            out_lines.append("UNSAT")
        else:
            out_lines.append("SAT")
            out_lines.append(" ".join("1" if v else "0" for v in ans))
    out_id = names[0][:-3]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_id + ".out"), "w") as fh:
        fh.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
