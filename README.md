# IEEE-754 Binary64 (FP64) Zero-NOT Boolean Circuits (10-Circuit Pareto Frontier vs Bristol Fashion & ABY)

Ten verified, zero-NOT, zero-dead-gate straight-line Boolean circuits over `{AND, XOR, XNOR}` implementing full **IEEE-754 binary64 (double-precision)** floating-point arithmetic (`fp64_eq`, `fp64_lt`, `fp64_floor`, `fp64_ceil`, `fp64_add`, `fp64_mul`) with exact `roundTiesToEven`, full subnormal support, `+-0`, `+-Inf`, and canonical quiet `NaN` (`0x7FF8000000000000`).

We benchmark directly against BOTH canonical public FP64 Boolean circuit suites: **Bristol Fashion MPC-Circuits** ([nigelsmart.github.io/MPC-Circuits](https://nigelsmart.github.io/MPC-Circuits/)) and **ABY** (`github.com/encryptogroup/ABY/tree/public/bin/circ`, Demmler et al., ACM CCS 2015, counting each `A` and `M` gate as 1 non-linear gate).

## Per-Primitive Pareto Highlights vs Bristol Fashion & ABY

- **`fp64_mul` (IEEE-754 binary64 multiplication):**
  - `fp64_mul_min_and`: **`6,302` AND** (`3.11x` fewer than Bristol Fashion `19,626`; **`1.76x` fewer than ABY `fp_nostatus_mult_64` `11,068` NL**; `2.42x` fewer than `fp_ieee_mult_64` `15,255` NL), **`18,975` total gates**, `AD = 228` (size-focused Pareto point).
  - `fp64_mul_min_ad`: **`8,537` AND**, **`AD = 83`**, **`GD = 151`**, **`22,763` total gates**, `0 NOT` — **strictly dominates BOTH Bristol Fashion `FP-mul.txt` (`19,626`A / `AD=129` / `GD=334` / `44,899`g) AND ABY `fp_nostatus_mult_64.aby` (`11,068` NL / `AD=111` / `GD=227` / `22,898`g) on every metric simultaneously.**
- **`fp64_add` (IEEE-754 binary64 addition):**
  - `fp64_add_min_and`: **`1,809` AND** (`2.98x` fewer than Bristol Fashion `5,385`; **`2.41x` fewer than ABY `fp_nostatus_add_64` `4,363` NL**), **`4,817` gates**, `AD = 179`, `GD = 497`, `0 NOT` (strictly dominates Bristol Fashion `FP-add.txt`).
  - `fp64_add_min_ad`: **`2,233` AND** (**`1.95x` fewer than ABY `fp_nostatus_add_64` `4,363` NL**; `2.41x` fewer than Bristol Fashion `5,385`), **`5,229` gates** (vs ABY `7,207`, BF `15,637`), **`AD = 72`** (matches ABY `fp_nostatus_add_64` `AD = 72` at nearly half the non-linear gates, `1.39x` shallower than ABY `fp_ieee_add_64` `AD = 100`, and `3.26x` shallower than BF `235`), `GD = 130` (vs ABY `124`, BF `800`).
- **`fp64_lt` (IEEE-754 `<` comparison):** **`330` AND**, **`AD = 10`**, **`GD = 22`**, **`654` gates**, `0 NOT` — **strictly dominates BOTH Bristol Fashion `FP-lt.txt` (`381`A / `AD=67` / `GD=261` / `1,536`g) AND ABY `fp_nostatus_cmp_64.aby` (`427` NL / `AD=15` / `GD=30` / `769`g) on every metric simultaneously.**
- **`fp64_eq` (IEEE-754 `==` comparison):** **`198` AND** (`1.59x` fewer than BF `315`), **`391` gates** (`3.11x` fewer than `1,217`), **`AD = 8`** (vs `9`), **`GD = 11`** (vs `26`), `0 NOT` (strictly dominates `FP-eq.txt`).
- **`fp64_floor` & `fp64_ceil` (Pareto trade-off pair):** `min_and` achieves **`567` AND / `1,426–1,427` gates** (`1.15x` fewer ANDs than BF `651`/`650`, at `AD = 79` vs `71`); `min_ad` achieves **`AD = 23` / `GD = 44`** (`3.09x` shallower AD and `6.0x` shallower GD than BF `71`/`264–270`, at `835` AND / `1,718–1,719` gates).

## Complete Comparison Table

All metrics below are computed directly from `circuits/index.json` and the measured upstream Bristol Fashion `.txt` and `encryptogroup/ABY` `.aby` files (`0` NOT gates and `0` dead gates in every circuit):

| Circuit | I/O Bits | `#AND` (vs Bristol Fashion) | `AD` (vs BF) | Total Gates (vs BF) | `GD` (vs BF) | ABY `fp_nostatus_*_64` Baseline |
| --- | :---: | ---: | ---: | ---: | ---: | --- |
| `fp64_eq` | `128 -> 1` | **`198`** (1.59x vs BF `315`) | **`8`** (vs BF `9`) | `391` (vs BF `1,217`) | `11` (vs BF `26`) | — |
| `fp64_lt` | `128 -> 1` | **`330`** (1.15x vs BF `381`) | **`10`** (vs BF `67`) | `654` (vs BF `1,536`) | `22` (vs BF `261`) | `427` NL / `AD=15` (`1.29x` fewer ANDs) |
| `fp64_floor_min_and` | `64 -> 64` | **`567`** (1.15x vs BF `651`) | **`79`** (vs BF `71`) | `1,426` (vs BF `1,613`) | `221` (vs BF `264`) | — |
| `fp64_floor_min_ad` | `64 -> 64` | **`835`** (0.78x vs BF `651`) | **`23`** (vs BF `71`) | `1,718` (vs BF `1,613`) | `44` (vs BF `264`) | — |
| `fp64_ceil_min_and` | `64 -> 64` | **`567`** (1.15x vs BF `650`) | **`79`** (vs BF `71`) | `1,427` (vs BF `1,618`) | `221` (vs BF `270`) | — |
| `fp64_ceil_min_ad` | `64 -> 64` | **`835`** (0.78x vs BF `650`) | **`23`** (vs BF `71`) | `1,719` (vs BF `1,618`) | `44` (vs BF `270`) | — |
| `fp64_add_min_and` | `128 -> 64` | **`1,809`** (2.98x vs BF `5,385`) | **`179`** (vs BF `235`) | `4,817` (vs BF `15,637`) | `497` (vs BF `800`) | `4,363` NL / `AD=72` (`2.41x` fewer ANDs) |
| `fp64_add_min_ad` | `128 -> 64` | **`2,233`** (2.41x vs BF `5,385`) | **`72`** (vs BF `235`) | `5,229` (vs BF `15,637`) | `130` (vs BF `800`) | `4,363` NL / `AD=72` (`1.95x` fewer ANDs) |
| `fp64_mul_min_and` | `128 -> 64` | **`6,302`** (3.11x vs BF `19,626`) | **`228`** (vs BF `129`) | `18,975` (vs BF `44,899`) | `632` (vs BF `334`) | `11,068` NL / `AD=111` (`1.76x` fewer ANDs) |
| `fp64_mul_min_ad` | `128 -> 64` | **`8,537`** (2.30x vs BF `19,626`) | **`83`** (vs BF `129`) | `22,763` (vs BF `44,899`) | `151` (vs BF `334`) | `11,068` NL / `AD=111` (`1.30x` fewer ANDs) |

> **I/O and IEEE-754 convention note:** All 64-bit IEEE-754 binary64 values use standard LSB-first little-endian bit layout (`bit 0..51 = fraction`, `bit 52..62 = biased exponent`, `bit 63 = sign`). Binary circuits concatenate `a[0..63] || b[0..63]`. `fp64_eq` and `fp64_lt` output a single Boolean wire `y0` (Bristol Fashion `FP-eq.txt` / `FP-lt.txt` pad their 1-bit result with 63 constant-0 wires). All NaN outputs emit the canonical quiet NaN `0x7FF8000000000000`.

## Constructions and Attribution

> **Scope and attribution note:** These circuits instantiate established floating-point and binary arithmetic methods—IEEE-754 binary64 `roundTiesToEven`, divide-and-conquer leading-zero counting (`CLZ`), logarithmic barrel shifting with parallel sticky-bit aggregation, recursive Karatsuba multiplication (1962), Wallace carry-save trees (1964), Sklansky parallel-prefix adders (1960), and 3x3-decoded disjoint prefix-XOR fractional masking—as concrete, verified zero-NOT `{AND, XOR, XNOR}` netlists advancing the per-primitive Pareto fronts relative to Bristol Fashion `MPC-Circuits` (Smart et al.) and `encryptogroup/ABY` (Demmler et al., ACM CCS 2015), alongside related secure floating-point work such as Pullonen & Siim (FC 2015).

## Verification

```bash
python3 verify_fp64.py
sha256sum -c SHA256SUMS
```

## References

- IEEE, *IEEE Standard for Floating-Point Arithmetic*, IEEE Std 754-2019.
- N. P. Smart et al., *Bristol Fashion MPC Circuits* (`FP-eq.txt`, `FP-lt.txt`, `FP-floor.txt`, `FP-ceil.txt`, `FP-add.txt`, `FP-mul.txt`), [https://nigelsmart.github.io/MPC-Circuits/](https://nigelsmart.github.io/MPC-Circuits/).
- D. Demmler, G. Dessouky, F. Koushanfar, A.-R. Sadeghi, T. Schneider, and S. Zeitouni, *Automated Synthesis of Optimized Circuits for Secure Computation*, ACM CCS 2015; ABY repository: [https://github.com/encryptogroup/ABY/tree/public/bin/circ](https://github.com/encryptogroup/ABY/tree/public/bin/circ).
- P. Pullonen and S. Siim, *Combining Secret Sharing and Garbled Circuits for Efficient Private IEEE 754 Floating-Point Computations*, FC 2015 (IACR ePrint 2014/990).
- A. Karatsuba, Y. Ofman (1962); C. S. Wallace (1964); J. Sklansky (1960).

## License

MIT License — see [LICENSE](LICENSE).
