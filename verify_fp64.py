#!/usr/bin/env python3
"""
Standalone, zero-dependency verifier for the IEEE-754 binary64 (FP64) zero-NOT
Boolean circuit suite (10 circuits over {AND, XOR, XNOR}: fp64_eq, fp64_lt,
fp64_floor, fp64_ceil, fp64_add, fp64_mul).

Verifies full IEEE-754 binary64 roundTiesToEven semantics including +-0,
subnormals, normal/subnormal transitions, overflow to +-Inf, underflow to
subnormal/zero, catastrophic cancellation, and canonical quiet NaN (0x7FF8000000000000)
directly against Python's hardware IEEE-754 floating-point arithmetic.
"""
import json
import math
import os
import random
import re
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
QNAN_U64 = 0x7FF8000000000000
M64 = (1 << 64) - 1


def f2u(x):
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def u2f(u):
    return struct.unpack("<d", struct.pack("<Q", u))[0]


def canon_fp(u):
    if ((u >> 52) & 0x7FF) == 0x7FF and (u & ((1 << 52) - 1)) != 0:
        return QNAN_U64
    return u


def ref_floor_u(u):
    if ((u >> 52) & 0x7FF) == 0x7FF and (u & ((1 << 52) - 1)) != 0:
        return QNAN_U64
    x = u2f(u)
    if math.isinf(x) or x == 0.0:
        return u
    return f2u(float(math.floor(x)))


def ref_ceil_u(u):
    if ((u >> 52) & 0x7FF) == 0x7FF and (u & ((1 << 52) - 1)) != 0:
        return QNAN_U64
    x = u2f(u)
    if math.isinf(x) or x == 0.0:
        return u
    r = float(math.ceil(x))
    if r == 0.0 and (u >> 63):
        return 0x8000000000000000
    return f2u(r)


def parse_slp(path, n_in, n_out):
    inputs = None
    outputs = None
    gates = []
    defined = set()
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("Inputs:"):
                assert inputs is None, f"{path}:{lineno}: duplicate Inputs"
                inputs = line.split()[1:]
                defined.update(inputs)
                continue
            if line.startswith("Outputs:"):
                assert outputs is None, f"{path}:{lineno}: duplicate Outputs"
                outputs = line.split()[1:]
                continue
            parts = line.split()
            assert len(parts) == 4, f"{path}:{lineno}: bad gate line: {line}"
            op, out, a, b = parts
            assert op in ("AND", "XOR", "XNOR"), f"{path}:{lineno}: forbidden op {op}"
            assert a in defined and b in defined, f"{path}:{lineno}: undefined operand ({a}, {b})"
            assert out not in defined, f"{path}:{lineno}: duplicate assignment to {out}"
            defined.add(out)
            gates.append((op, out, a, b))
    assert inputs == [f"x{i}" for i in range(n_in)], f"{path}: unexpected Inputs header"
    assert outputs == [f"y{i}" for i in range(n_out)], f"{path}: unexpected Outputs header"
    for y in outputs:
        assert y in defined, f"{path}: output {y} never assigned"
    return inputs, outputs, gates


def compute_stats(inputs, outputs, gates):
    depth = {w: 0 for w in inputs}
    adepth = {w: 0 for w in inputs}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, out, a, b in gates:
        counts[op] += 1
        depth[out] = max(depth[a], depth[b]) + 1
        adepth[out] = max(adepth[a], adepth[b]) + (1 if op == "AND" else 0)
    live = set(outputs)
    for _, out, a, b in reversed(gates):
        if out in live:
            live.add(a)
            live.add(b)
    dead = sum(1 for _, out, _, _ in gates if out not in live)
    return {
        "total_gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": 0,
        "gate_depth": max(depth[y] for y in outputs),
        "and_depth": max(adepth[y] for y in outputs),
        "dead_gates": dead,
    }


def eval_bitsliced(inputs, outputs, gates, vecs):
    n = len(vecs)
    mask = (1 << n) - 1
    vals = {}
    for i, w in enumerate(inputs):
        v = 0
        for k, vec in enumerate(vecs):
            if (vec >> i) & 1:
                v |= 1 << k
        vals[w] = v
    for op, out, a, b in gates:
        va, vb = vals[a], vals[b]
        if op == "AND":
            vals[out] = va & vb
        elif op == "XOR":
            vals[out] = va ^ vb
        elif op == "XNOR":
            vals[out] = (va ^ vb) ^ mask
    return [vals[y] for y in outputs]


def pack_ints(int_list, n_bits):
    out = []
    for i in range(n_bits):
        v = 0
        for k, x in enumerate(int_list):
            if (x >> i) & 1:
                v |= 1 << k
        out.append(v)
    return out


def build_vectors():
    rng = random.Random(20261212)
    specials = [
        0x0000000000000000, 0x8000000000000000,
        0x0000000000000001, 0x8000000000000001,
        0x0000000000000003,
        0x000FFFFFFFFFFFFF, 0x800FFFFFFFFFFFFF,
        0x0010000000000000, 0x8010000000000000,
        f2u(0.25), f2u(-0.25), f2u(0.5), f2u(-0.5), f2u(0.75), f2u(-0.75),
        f2u(1.0), f2u(-1.0), f2u(1.5), f2u(-1.5), f2u(2.0), f2u(-2.0),
        f2u(2.25), f2u(3.5), f2u(-3.5),
        f2u(float(1 << 51) + 0.5), f2u(-float(1 << 51) - 0.5),
        f2u(float(1 << 52)), f2u(-float(1 << 52)),
        0x3FEFFFFFFFFFFFFF, 0xBFEFFFFFFFFFFFFF, 0x3FF0000000000001,
        0x7FEFFFFFFFFFFFFF, 0xFFEFFFFFFFFFFFFF,
        0x7FF0000000000000, 0xFFF0000000000000,
        0x7FF8000000000000, 0x7FF0000000000001, 0xFFF8000000001234,
    ]
    v1 = list(specials) + [rng.getrandbits(64) for _ in range(2048)]
    for e in range(1018, 1080):
        for s in (0, 1):
            for _ in range(8):
                v1.append((s << 63) | (e << 52) | rng.getrandbits(52))

    v2 = [a | (b << 64) for a in specials for b in specials]
    for _ in range(1024):
        ea = rng.randrange(0, 2047)
        eb = max(0, min(2046, ea + rng.randrange(-60, 61)))
        ua = (rng.getrandbits(1) << 63) | (ea << 52) | rng.getrandbits(52)
        ub = (rng.getrandbits(1) << 63) | (eb << 52) | rng.getrandbits(52)
        v2.append(ua | (ub << 64))
    for _ in range(512):
        ea = rng.randrange(0, 600)
        eb = rng.randrange(400, 1100)
        ua = (rng.getrandbits(1) << 63) | (ea << 52) | rng.getrandbits(52)
        ub = (rng.getrandbits(1) << 63) | (eb << 52) | rng.getrandbits(52)
        v2.append(ua | (ub << 64))
    for _ in range(512):
        v2.append(rng.getrandbits(64) | (rng.getrandbits(64) << 64))
    return v1, v2


def main():
    idx_path = os.path.join(HERE, "circuits", "index.json")
    with open(idx_path, "r", encoding="utf-8") as f:
        entries = json.load(f)

    v1, v2 = build_vectors()
    exps_map = {
        "fp64_eq":    (v2, [1 if (u2f(v & M64) == u2f((v >> 64) & M64)) else 0 for v in v2]),
        "fp64_lt":    (v2, [1 if (u2f(v & M64) < u2f((v >> 64) & M64)) else 0 for v in v2]),
        "fp64_floor": (v1, [ref_floor_u(u) for u in v1]),
        "fp64_ceil":  (v1, [ref_ceil_u(u) for u in v1]),
        "fp64_add":   (v2, [canon_fp(f2u(u2f(v & M64) + u2f((v >> 64) & M64))) for v in v2]),
        "fp64_mul":   (v2, [canon_fp(f2u(u2f(v & M64) * u2f((v >> 64) & M64))) for v in v2]),
    }

    fn_re = re.compile(r"_a(\d+)_ad(\d+)_g(\d+)_gd(\d+)\.slp$")
    for rec in entries:
        rel = rec["file"]
        path = os.path.join(HERE, rel)
        n_in, n_out, prim = rec["inputs"], rec["outputs"], rec["primitive"]

        inputs, outputs, gates = parse_slp(path, n_in, n_out)
        st = compute_stats(inputs, outputs, gates)
        for key in ("total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
            assert st[key] == rec[key], f"{rel}: {key} mismatch ({st[key]} vs index {rec[key]})"
        assert st["not"] == 0 and st["dead_gates"] == 0

        m = fn_re.search(rel)
        assert m, f"{rel}: filename missing stats"
        assert tuple(map(int, m.groups())) == (st["and"], st["and_depth"], st["total_gates"], st["gate_depth"])

        vecs, exps = exps_map[prim]
        for start in range(0, len(vecs), 1024):
            sub_v = vecs[start : start + 1024]
            sub_e = exps[start : start + 1024]
            got = eval_bitsliced(inputs, outputs, gates, sub_v)
            assert got == pack_ints(sub_e, n_out), f"{rel}: mismatch in chunk {start}"

        op, out, a, b = gates[-1]
        mut_op = "XNOR" if op == "XOR" else ("XOR" if op == "XNOR" else "XOR")
        mut_gates = gates[:-1] + [(mut_op, out, a, b)]
        mut_got = eval_bitsliced(inputs, outputs, mut_gates, vecs[:16])
        assert mut_got != pack_ints(exps[:16], n_out), f"{rel}: mutation control failed"

        print(
            f"[PASS] {rec['name']:20s} | {n_in:3d}->{n_out:2d}b | "
            f"A={st['and']:5d} AD={st['and_depth']:3d} G={st['total_gates']:5d} GD={st['gate_depth']:3d} | {len(vecs)} vecs + mutation"
        )

    print(f"\nALL {len(entries)} IEEE-754 FP64 CIRCUITS VERIFIED 100%.")


if __name__ == "__main__":
    main()
