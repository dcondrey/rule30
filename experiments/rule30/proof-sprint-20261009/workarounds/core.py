from __future__ import annotations


def right_step(row: int, drive: int) -> int:
    return ((row << 1) | drive) ^ (row | (row >> 1))


def block(row: int) -> int:
    for drive in (0, 0, 1, 1):
        row = right_step(row, drive)
    return row


def singleton_history(n: int) -> list[int]:
    rows = [1]
    for t in range(n):
        old = rows[-1]
        rows.append((old << 2) ^ ((old << 1) | old))
    return rows


def center(row: int, t: int) -> int:
    return (row >> t) & 1


def singleton_right(row: int, t: int) -> int:
    return row >> (t + 1)


def advance(col: int, width: int, base: int, background: int) -> int:
    mask = (1 << width) - 1
    driver = ((col << 1) | base) | ((col << 2) | (base << 1) | background)
    return (col ^ driver) & mask


def upper_step(mu: int, nu: int, width: int, y: int, z: int) -> tuple[int, int]:
    m = advance(mu, width, 0, y)
    n = advance(nu, width, 1, y)
    return (n, m) if y or z else (m, n)


def failure(mu: int, nu: int, width: int) -> bool:
    if width == 1:
        return mu == 1
    mask = 3 << (width - 2)
    return (mu & mask == 0) == (nu & mask == 0)


def twist(s: tuple[int, int, int, int, int]) -> tuple[int, int, int, int, int]:
    m, n, a, b, lower = s
    return a, b, m, n, lower ^ 2


def raw_successors(s: tuple[int, int, int, int, int], width: int):
    m, n, a, b, lower = s
    rho, flag = lower >> 1, lower & 1
    for ell in (".", "T0", "T1"):
        if flag and ell != "T1":
            continue
        z = int(ell == "T1")
        p, q = upper_step(m, n, width, rho, z)
        u, v = upper_step(a, b, width, 1 - rho, z)
        next_lower = ((rho ^ int(ell != ".")) << 1) | int(ell == "T0")
        yield ell, (p, q, u, v, next_lower)


def failure_successors(s, width):
    for ell, target in raw_successors(s, width):
        if failure(target[0], target[1], width) and failure(target[2], target[3], width):
            yield ell, target


class FailureGraph:
    def __init__(self, width: int):
        self.width = width
        self.cols = [(m, n) for m in range(1 << width) for n in range(1 << width)
                     if failure(m, n, width)]
        self.index = {c: i for i, c in enumerate(self.cols)}
        self.nc = len(self.cols)
        self.size = 4 * self.nc * self.nc

    def state(self, node: int):
        a, lower = divmod(node, 4)
        i, j = divmod(a, self.nc)
        return (*self.cols[i], *self.cols[j], lower)

    def node(self, s):
        m, n, a, b, lower = s
        return (self.index[m, n] * self.nc + self.index[a, b]) * 4 + lower

    def edges(self, node: int):
        for ell, target in failure_successors(self.state(node), self.width):
            yield ell, self.node(target)

    def components(self):
        index, low, comp = [-1] * self.size, [0] * self.size, [-1] * self.size
        active, stack, count, groups = bytearray(self.size), [], 0, []
        for root in range(self.size):
            if index[root] >= 0:
                continue
            index[root] = low[root] = count
            count += 1
            stack.append(root)
            active[root] = 1
            work = [(root, iter(self.edges(root)))]
            while work:
                v, it = work[-1]
                for _, w in it:
                    if index[w] < 0:
                        index[w] = low[w] = count
                        count += 1
                        stack.append(w)
                        active[w] = 1
                        work.append((w, iter(self.edges(w))))
                        break
                    if active[w]:
                        low[v] = min(low[v], index[w])
                else:
                    work.pop()
                    if work:
                        parent = work[-1][0]
                        low[parent] = min(low[parent], low[v])
                    if low[v] == index[v]:
                        members = []
                        while True:
                            w = stack.pop()
                            active[w] = 0
                            comp[w] = len(groups)
                            members.append(w)
                            if w == v:
                                break
                        groups.append(members)
        return comp, groups
