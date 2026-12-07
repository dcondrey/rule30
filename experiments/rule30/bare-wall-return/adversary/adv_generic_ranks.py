"""Generic candidate ranks on H states (h = 2^ell u, u odd). Each name maps to (function, order)."""
from adv_returns import decompose


def width_u(h):
    return decompose(h)[1].bit_length()


def popcount_h(h):
    return bin(h).count("1")


def lex_ell_u(h):
    return decompose(h)


def one_runs(h):
    return bin(h).count("01") + 1 if h else 0  # "0b1..." starts every run but the first after "0b"


def first11_pos(h):
    v = h & (h >> 1)
    return (v & -v).bit_length() - 1 if v else h.bit_length()


def _prefix_k_zeros(h, k):
    z, out, seen = h >> 1, [], 0  # inner row x_2, x_3, ...
    while seen < k:
        b = z & 1
        out.append(b)
        seen += b == 0
        z >>= 1
    return tuple(out)


def inner_prefix_1zero(h):
    return _prefix_k_zeros(h, 1)


def inner_prefix_2zeros(h):
    return _prefix_k_zeros(h, 2)


def inner_prefix_3zeros(h):
    return _prefix_k_zeros(h, 3)


CANDIDATES = dict(width_u="int", popcount_h="int", lex_ell_u="lex", one_runs="int", first11_pos="int",
                  inner_prefix_1zero="shortlex", inner_prefix_2zeros="shortlex", inner_prefix_3zeros="shortlex")


def _u_prefix(h, k):
    z, out, seen = decompose(h)[1], [], 0  # u = cells after the ell leading zeros
    while seen < k and z:
        b = z & 1
        out.append(b)
        seen += b == 0
        z >>= 1
    return tuple(out)


def u_prefix_1zero(h):
    return _u_prefix(h, 1)


def u_prefix_2zeros(h):
    return _u_prefix(h, 2)


def u_prefix_3zeros(h):
    return _u_prefix(h, 3)


CANDIDATES.update(u_prefix_1zero="shortlex", u_prefix_2zeros="shortlex", u_prefix_3zeros="shortlex")
