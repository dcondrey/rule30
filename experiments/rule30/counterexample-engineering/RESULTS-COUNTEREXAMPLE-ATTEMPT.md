# Counterexample attempt for period two: outcome B for every construction tried

Date 2026-10-12. Scripts and logs in `counterexample-attempt/`. Core: `lam.c` (`cc -O2 -o lam lam.c`),
an incremental implementation of Lambda. Python drivers run with `uv run python <script>` from that
directory. Notation follows `RESULTS.md` and `RESULTS-FIXED-STRIP.md`.

**Outcome: B, for each of the four constructions.** No finite `L` was produced. Each construction
collapses at an explicit step, and each collapse is replayed independently by forward evolution
(section 6). This is a collapse of these constructions, not a proof of impossibility. Proposition 1
gives the structural reason the inverse method cannot do better than the forward census: once the
digits stop, no freedom remains.

## 0. Digit convention

Lemma D puts two row cells per `e`-letter, not four. The convention used here:

- `y(-m) = a_m(0)`, built by Lambda from `a_0 = (01)^inf` and `a_1 = (e_0, 1, e_1, 1, ...)`;
- `d_j = y(-(2j+1)) + 2 y(-(2j+2))`, which is a function of `e_0..e_j` exactly (Lemmas D and G);
- `C_N = sum_{m=1}^{4N} y(-m) 2^{m-1}`, the left prefix of length `4N`, fixed by the first `2N`
  letters;
- `b_N = d_{2N} + 4 d_{2N+1}`, the bits `y(-(4N+1))..y(-(4N+4))` with the LSB first.

So `C_{N+1} = C_N + 2^{4N} b_N` literally. One task "block" is two `e`-letters. 2001 digits
(`N = 0..2000`) use 4002 letters and depth 8004.

Validation:
- `lam.c` reproduces RESULTS.md §5: `e = 101010110` gives `y(-1..-8)` = the row `10000001`, then
  zeros, then `y(-18) = 1`;
- `crosscheck.py` compares against `relaxations/r30lib.completion_tail` on 20 random words of
  length 300 (depth 596): 0 mismatches.

## 1. Why the digits cannot be steered: one free bit, two cells

**Proposition 1 (stabilised digits are forward evolution; a restatement of RESULTS.md §5 "Extension" (i)/(ii) with Lemma F).** Suppose `d_j = 0` for every `j >= j_0`.
Then:
- for each `j >= j_0`, `e_j` is the unique letter `g_j(e_<j)` that makes `y(-(2j+1)) = 0`;
- `e` is the even-time column `-1` of the forward evolution of the finite row
  `y(-2j_0)..y(-1)` under `c = (01)^inf`.

Proof. Lemma G makes `y(-(2j+1))` permutive in `e_j`, so exactly one letter zeroes it. Lemma F
applies to the row `y(-m)`, `m <= 2j_0`, with zeros beyond; its forward evolution has column `-1`
equal to `a_1`. QED

The proposition is not new. What this attempt adds is its consequence for the construction, the mechanism asked for in step 4:
- Each letter is one free bit, and each letter must zero two cells. The free bit is spent on the
  odd cell. The even cell `y(-(2j+2)) = G_{j+1}(e_0..e_j)` is a pure check, and so is legality in
  `X^(4)` of the forced letter.
- After the last nonzero digit, the "construction" has no choices. Building `L` leftwards by
  inverse construction with digits that stop is the same object as choosing the finite row
  `C_{N_0}` and running it forward. All freedom lives in the prefix before the last nonzero digit.
- So a target `e` fixed in advance can only succeed if it already equals `g_j(e_<j)` at every
  late `j`. Sections 2 and 3 show that the two fixed targets do not. Section 4 gives the greedy
  the whole prefix as freedom.

## 2. Fixed targets and their 2000-digit tables

Both targets are fixed in advance, lie in `X^(4)` (asserted in `targets.py`), and are not eventually
periodic.
- `fib`: the Fibonacci substitution `A -> AB, B -> A`, coded `A = 10`, `B = 110` (gaps 1 and 2).
- `tm`: Thue–Morse coded `0 -> 1110`, `1 -> 10` (gaps 3 and 1).

| target | letters | nonzero `b_N` among `N = 0..2000` | last nonzero `N` | longest zero run of `b_N` |
|---|---|---|---|---|
| fib | 4002 | 1865 | 2000 | 2 |
| tm | 4002 | 1857 | 2000 | 3 |

The per-letter digits are near uniform. For fib, `d_j` takes the values 0/1/2/3 with counts
1075/981/926/1018 over 4000 letters. The longest run of `d_j = 0` is 5 letters for fib and 7 for
tm. Full tables follow: one hex character per `b_N`, 80 per line, line label = first `N`.

`b_N`, fib (`fib.bN.txt`):
```
    0  146b00f4d40ac7cd7fb61591d3a773f6860fd426aa3851627324fa64f1bf8e0657276174327b0838
   80  3115b77889cfd639a598bc9d82ad7e728e6f4848b80e40f1f23546e94d88740783f512ebd3fb097e
  160  868a55b4457b31fb0c7de11f1e6266d0355ad7f026ad2d6a8fb2c48d91b3dc36a2e7a4caed51aba1
  240  04a980488c354a949e2618541c24721ade3b5fdbdf603447243833c5ba2b6f446f6071c6fe080cca
  320  160b9756373ffd098c2e0057720f9c90fb5c9f75f905d3416e83e44bff18bbcf4c8ee64e566dff2c
  400  9d9c22605162d1492537dc2f2441b82a0b72f0195cbf64e2eec3f70935c39675a453405b9205f2c6
  480  5559e9c85fc34dd155cffa8f4c86d728eafe7305ec602c26c1d8145104db73a376fc46d3f8224f7f
  560  6b55bc1e9ad60bf0460361e302a3b86818680bf1c695e5899a0b03390732868c2c7ec7bc9c03b825
  640  a53836e62ca3a26992cce55e2500110872a3333ac20512b985d5d343898d17850ee58ac1d38b3020
  720  450f93f5a7d20657034df65c79ff5ea1d3382f18a276bd8d0e251264586bc43330a735a66d774d18
  800  37d4cca87ff36efac65443f27c18a02dd0db26be9e03382ce890fbdafba4ac260a3e8c50ae2a273e
  880  88175b9a20c2799478ce6816f2c088f9cc06554d1a755eb7388c799a9672f3f66750017206ffe850
  960  ac7dab81bce50ab40bcd74a232dc364342d6e4dce52c6bb3adb301d3c16ce807af6fc39017d7611e
 1040  6388aa2476de27431eb7a8c93d9cc96f58643e08ff10e6abbdd3b4d40c11f9493f2419bc42b8c72e
 1120  e9c538ea2186de2246cee4103e2f7e31002e99afff17f1fbf3d2f7f3959cc1b4aa5aa4586a01180c
 1200  b4351738827defb8aac88299e329ebeda67f623df0f4c1c32c90691ede2b2c274fd75820a13d90e5
 1280  ebb7394d271c51437a388f2435ebee43f3f7c555c2f85a55927ca1e741370b12f97fffa7d89c458b
 1360  c8d9804b40249b9f8ff29a1d9a26588ad6212d385727cc70982e54b5937e194aed19b9a4229f5b1d
 1440  cea4e1746480c1e58f1796a46cd74feac47c4c0a85ded305c9847588551c62e778091f3166b8c0ba
 1520  ffea4b20fe995f03df7390f46400a1e4fcc1405d4999486053059083449637ac9232ef8919cb1cb6
 1600  d7bb043426bf6f3821a11e4b7f5e48d605be55f871b160cdf18c30cff36028232f520f4a18d409af
 1680  090783c371c4c2c47c3ef4e01d31dc6cccb83431c4d55617528c03172419cf0cf39828c74131df9c
 1760  5dcc8df1e26f99fa2166b412ef9fa3da9479fc4a7018e71d1b2320c840d61eb31bcf33b3ef7477c6
 1840  6ea9cc088d4fde9e306405bc2810566c97bb2cdae17269531915596c005cecb8671055aefb208570
 1920  30f51464bfbee3fd317af1de6e4545fb4eb1b58430e0069fcad07f9db65006fa7a62fbf7201c1bdd
 2000  f
```

`b_N`, tm (`tm.bN.txt`):
```
    0  51d3351382629de2081e48e0389e8d72c207c458037764ac112e8dfc57ce64621d0bca3df6c6af4e
   80  a1122c2c0ab61c8093e57db1c543d9b80e8e2b1629e4e2ca28f34cd2c7a1a1c869454cd6ce004578
  160  077d85f020dbf5b03668dd7234796761bb2d87855ed2e15264a925ae2233657c44aa3bdab02d6a1c
  240  3a4580490bf65a9c655b553385c11ea1e39a76b9618bf130cde116f4f0f2796275189727ea2f1f8b
  320  e3ff4addc52f35a478d44ea6973129651fd8d58fd0370ed6cf9205d4e2aee404a38be3283766e8e0
  400  1b26e3b1fc6b9c0583f34b80004d6e973c88915cf951ae81bc5c1a3a8a45909d6f96305f7a336004
  480  02d57df5c3c6975a5e72fae78ca6c90da6030f8e5a579c12d33d9ca7ebf0ce60b1c7e45b987effa1
  560  a5bd1a25c2cdf54b11940eddf45515363438552aedf2b7322b2a708927a27791966ceced9f7d10a7
  640  29ecabf0f0466523eb5e3f3bfeea4b2d2724b9300c7553dab98d8b347cea91840c0f20f5e932e1bd
  720  4b0e0c460a5e50630870d077242ce9658dae816e7e616289bdfe72cfc956ad02809fc41d186375ad
  800  e0c278e2c717960d2092d521d55c10ae8f4625b6ab35748d6886c1c6cbcc102ed604dba1eb4091fd
  880  2f1cb13c3250b65be611af6e9e1b605afcfc502f12936d10c390605553f0c097551152db64460f78
  960  137709da38d0bff158f84efa203a2b804ba83ab3b8712d4502ac9eb4f8728cf078154aad3b9c457e
 1040  6b1bdd68326f74ce9ae3c2dea112342cedda3ac6cde10c469317f27488365a658b28bc349071fb7c
 1120  094536f11289b5039a535b25264780749cbb28c9a86c0d593bccea21d91cc332a955324efac61c3d
 1200  b2710dbb42cd26ed3f26e126800485cbdcaa186c246a7c21dfa8b39293a3b717d1a49302204a10a7
 1280  8816557741a83d81decfc63cd840272a573bb80ca833f98f45acff8be444cde221b936582171a021
 1360  d0bc8f00e7eeae1e2a3f35e0200aa82178765e0f79d21bb71aa8da0f14593db8c0877c6f8c3cfb06
 1440  3dfcf55d16a538a0fcb61f250c5339c6c4ba90141b0169932a57591d8287a48b4077342185f5f706
 1520  3ea87768be135f6e597516a8c9903c4a512f4f984a37016fab4130116eb20cd54b620da5b7488b61
 1600  9fc04c297e169e51f251f22bf0973d174b4c47070b190ec103e51bda76c8cce33552a6265ce3b864
 1680  d3feb7438c475158b7d9068a220f9ff5c3edcdae12e94c41e99c802fda28245e706a19f455f5250a
 1760  ed759108ef6af0ff2201a3a59a40dc6c0c8b8e791c720375f8e084cff6c74562064bd55e40ba3afe
 1840  93acc9f010c67083165a9a79f227395de9c1fe642864c754136248f3b186125f94197fb79c64ba7e
 1920  d00652c54950eb8ebdafe3c7692f7ad25a9dec62343c9078a92cd16ce59db25639174803fad22041
 2000  7
```

## 3. Greedy, one-step

`lam greedy 4002 0` prefers the legal letter with `d_j = 0`, then the smallest `d_j`.
`lam greedy 4002 1` instead maximises the forced zero run that follows. Both pick the same letters.

- The word converges to `1 0 (1110)^inf`: the last 2000 letters have least period 4
  (`illegal_example.log`). It is eventually periodic, so Lemma A rules it out independently.
- 1145 of the 2001 values of `b_N` are nonzero, and the last nonzero one is at `N = 2000`.
- After the onset, every run of `d_j = 0` is 2 or 3 letters long. The run lengths occur 572 and 570 times
  respectively.
- `b_N` has least period 7 over its last 1000 digits (`greedy0.bN.txt`), measured.

`b_N`, greedy (`greedy0.bN.txt`):
```
    0  14180402018040201804020180402018040201804020180402018040201804020180402018040201
   80  80402018040201804020180402018040201804020180402018040201804020180402018040201804
  160  02018040201804020180402018040201804020180402018040201804020180402018040201804020
  240  18040201804020180402018040201804020180402018040201804020180402018040201804020180
  320  40201804020180402018040201804020180402018040201804020180402018040201804020180402
  400  01804020180402018040201804020180402018040201804020180402018040201804020180402018
  480  04020180402018040201804020180402018040201804020180402018040201804020180402018040
  560  20180402018040201804020180402018040201804020180402018040201804020180402018040201
  640  80402018040201804020180402018040201804020180402018040201804020180402018040201804
  720  02018040201804020180402018040201804020180402018040201804020180402018040201804020
  800  18040201804020180402018040201804020180402018040201804020180402018040201804020180
  880  40201804020180402018040201804020180402018040201804020180402018040201804020180402
  960  01804020180402018040201804020180402018040201804020180402018040201804020180402018
 1040  04020180402018040201804020180402018040201804020180402018040201804020180402018040
 1120  20180402018040201804020180402018040201804020180402018040201804020180402018040201
 1200  80402018040201804020180402018040201804020180402018040201804020180402018040201804
 1280  02018040201804020180402018040201804020180402018040201804020180402018040201804020
 1360  18040201804020180402018040201804020180402018040201804020180402018040201804020180
 1440  40201804020180402018040201804020180402018040201804020180402018040201804020180402
 1520  01804020180402018040201804020180402018040201804020180402018040201804020180402018
 1600  04020180402018040201804020180402018040201804020180402018040201804020180402018040
 1680  20180402018040201804020180402018040201804020180402018040201804020180402018040201
 1760  80402018040201804020180402018040201804020180402018040201804020180402018040201804
 1840  02018040201804020180402018040201804020180402018040201804020180402018040201804020
 1920  18040201804020180402018040201804020180402018040201804020180402018040201804020180
 2000  4
```

## 4. Greedy with every advantage: exhaustive 22-letter lookahead

By Proposition 1, the only lever is the prefix before the last nonzero digit. `lam kill 4100 22 60`
works in rounds. In each round it:
- enumerates every legal 22-letter continuation of the current word (a DFS over `X^(4)`, at most 17,184
  leaves, matching the count of length-22 words of `X^(4)` in `RESULTS-FIXED-STRIP.md`);
- for each leaf, runs the forced continuation `e_j = g_j` until the first `d_j != 0`;
- commits the leaf with the longest forced run, followed by that run;
- logs the collapse step, at which both letters fail.

The result is 126 rounds and 4018 letters. The last 2000 letters have no period up to 1000.

| forced zero run (letters) | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|
| rounds | 2 | 17 | 41 | 29 | 20 | 10 | 3 | 2 | 2 |

Collapse causes (`kill.log`):
- 74 rounds: the forced letter `g_j` is legal, but the even check `G_{j+1} = 1`;
- 52 rounds: the forced letter `g_j` is illegal (`00` or `11111`).

The best run does not grow with depth: round 0 gives 8, and the maximum of 15 occurs mid-run. The
longest zero run of `b_N` is 7.

The pass rate of the forced step does not depend on depth. `lam exhaust fib.e P 22 400` gives the
forced-run histogram over all legal 22-letter continuations after the fib prefix of length `P`
(`exhaust.log`):

| `P` | r=0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | best |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 10397 | 4132 | 1703 | 602 | 216 | 82 | 37 | 12 | 3 | | | 8 |
| 20 | 9865 | 3761 | 1430 | 568 | 212 | 80 | 26 | 11 | 5 | 1 | 1 | 10 |
| 100 | 6377 | 2488 | 963 | 374 | 125 | 50 | 16 | 6 | 3 | | 1 | 10 |
| 500 | 6413 | 2471 | 919 | 365 | 139 | 58 | 25 | 7 | 6 | | | 8 |
| 2000 | 8749 | 3325 | 1257 | 476 | 180 | 67 | 14 | 6 | 3 | 2 | 3 | 10 |
| 3970 | 8691 | 3345 | 1250 | 479 | 195 | 79 | 27 | 12 | 4 | | | 8 |

Successive ratios are about 0.37 to 0.41 at every `P`. Each forced step survives with probability
about 0.39, whether it is 0 letters deep or 3970. This is a measurement over these prefixes.

`b_N`, kill, `N = 0..2008` (`kill.bN.txt`):
```
    0  61171bf27d80000152492b08ff0000414bd7e247b3000045bd2ff89fb2000078562a72339000004b
   80  432d48f3e1000000c52a490e532200009c5d78e84eb00000e2f534ff5ae0000cc43a68b99c300000
  160  79c63286ab20000c8f412c0a50000000800de4754b6300008143e1b56a620000843de75add810000
  240  f7fe31813880000001bef3a8d2fb0000084367a7db7720000000f5e04bc386a00005289f18f44100
  320  00c87e804ea300000087aa6e5c6b70000008d4b83bc540000006b3f464190d0000000c538d30ae83
  400  2000000424c31fa5f130000c124871a57a200003bfdecde78500008ce0f2459410000005fa30330d
  480  ee0000c93962d07e900000cf76ff4525a300000c422d563ca5100043239d7b87030000c6268fa3f4
  560  2000003d32dc59d8000002b6c71b1278000008362272476810000aff508a397700008af4619dcc52
  640  000c4ca7353bf90000045d077e7472300005d8f9f6e77a0000ccf0ea9c8232000040eb79622bc200
  720  08e87f7906d1300000c7a7885f9de100003e1f595ff8c0000621568ca7a800000cb1814fc1800000
  800  87021e9942210000b19bcf499b10000082e6fd398941000086ab2418bf8200008876bb6d0d820000
  880  06856556415b0000057e30d4cda1000000326745fae0b0000dfa04fa774200003592072b6b500000
  960  0ebcbdeba90c00000ea178ef76ab000007fcd93f8e4700000c52690d9476000000952ae754999000
 1040  0466daa42f6100008ae87f8183e1000000b2a7509f89d000000870e7164309200005a4919cef9500
 1120  00c82e22c33c11000825c7f650de30000062223c58d1a0000008f1998fb2af1000007d4caec81490
 1200  00089e9a119516200004e703cf978110000490847301e51000008ad8e4ce7be200008389337ded81
 1280  0000aca750d5128000005dbcd89333400000c509604836e000004f4cfc687880000cb85523d85500
 1360  00001f8684abab9000004167c15660a20000990ac2e7ecf000043a9ce02809200005dccc679f1900
 1440  00006fbb33240db0000c7c2001920020000cc81280357410000018bef1789f500006cdd0c998e900
 1520  007b9b90d4d67000003ce546ebf03000082f7d177e430000012bb656a3620000a7d54db17f200000
 1600  e875db1792c00004b3d7277c52300005bce45e37300000724f247bffa000083d289ef4aa30001ef3
 1680  f37c734000006851e09ed5400008d8c9bdc207100000f41b775762600000dfcb7c0acf10000877dd
 1760  4212f420000e11edf54997000005131f73626700008dd101a01aa1000004e98efb69f500000163b9
 1840  ecfc2300008e667214aab20000c5c42e03b92000008afd1c485a1100003d744a2209300004a62145
 1920  d838300000eb7bb2c0c050000c7c63490f242000009fdd6d7344b000ca8190c0534100000548c860
 2000  e78600000
```

## 5. Dependency of a digit on the past

Step 4 of the task asks whether `b_N` is a function of a bounded window.

**It is not.** `lam sens <e> j` flips each `e_i`, `i <= j`, and recomputes `d_j` as a Boolean
function, ignoring legality (`sens.log`):

| `j` | fib: odd / even cell sensitive to | earliest sensitive `i` | tm: odd / even | earliest `i` |
|---|---|---|---|---|
| 50 | 19 / 25 of 51 | 7 | 23 / 19 | 8 |
| 100 | 46 / 39 of 101 | 20 | 46 / 54 | 15 |
| 200 | 89 / 84 of 201 | 31 | 70 / 85 | 30 |
| 400 | 151 / 166 of 401 | 62 | 172 / 170 | 65 |
| 800 | 329 / 333 of 801 | 115 | 325 / 346 | 117 |
| 1600 | 670 / 646 of 1601 | 234 | 697 / 696 | 234 |

The sensitive window is about `[0.15 j, j]` and grows linearly. About 42% of all `j + 1` letters,
or about 49% of the window, are pointwise relevant. A sensitive index lies at distance about
`0.85 j`, so `d_j` is not a function of any bounded window of recent letters.

The function itself, from `../anf.py 12 24 0` (`anf_K12.log`; Lemmas D and G re-verified to
`m = 24`):

```
y(-1) = e0                 y(-2) = 1 + e0
y(-3) = e1                 y(-4) = 1 + e0 + e1 + e0e1
y(-5) = e0 + e0e1 + e2     y(-6) = 1 + e0e2 + e1e2 + e0e1e2
y(-7) = e1 + e2 + e0e2 + e0e1e2 + e3
y(-8) = 1 + e2 + e0e2 + e0e1e2 + e3 + e2e3 + e0e2e3 + e0e1e2e3
```

| `m` | 9 | 10 | 12 | 14 | 16 | 18 | 20 | 22 | 24 |
|---|---|---|---|---|---|---|---|---|---|
| ANF terms | 9 | 14 | 28 | 50 | 98 | 166 | 354 | 672 | 1302 |
| degree | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |

The check polynomial `G_j = y(-2j)` has degree `j` and roughly doubles its term count per letter.
It is a dense whole-history parity, not a local condition.

## 6. Outcome B: the forced-bit replays

`run_replays.py` (`replays.log`) and `illegal_example.py` (`illegal_example.log`). Every sideways
value comes from `lam`. Every forward check is an independent evolution by
`relaxations/r30lib.left_only` of the truncated finite row under `c = (01)^inf`. The off-by-one
follows `sideways_check.py`: cell `-(2j+2)` first reaches column `-1` at time `2j+1`.

**(0) Bit-by-bit, at small depth (`bitreplay.py`, `bitreplay.log`).** This is the greedy collapse at
`j = 7`. The prefix is `e_0..e_6 = 1011101`.
- The forced letter is `g_7 = 1`, which is legal.
- The other letter, `e_7 = 0`, gives `y(-15) = y(-16) = 1`.

The Lambda triangle, the forced step, and the forward grid of the width-15 row
`y(-15)..y(-1)` with deeper cells zero:

```
Lambda triangle a_m(t) (rows m, columns t); a_0 = c, a_1 = l, y(-m) = a_m(0):
      t= 0 1 2 3 4 5 6 7 8 9101112131415
m= 0     0 1 0 1 0 1 0 1 0 1 0 1 0 1 0 1
m= 1     1 1 0 1 1 1 1 1 1 1 0 1 1 1 1 1
m= 2     0 1 1 0 0 0 0 0 0 1 1 0 0 0 0
m= 3     0 0 1 1 1 1 1 1 0 0 1 1 1 1
m= 4     0 0 0 0 0 0 0 1 0 0 0 0 0
m= 5     0 0 1 1 1 1 0 1 0 0 1 1
m= 6     0 1 0 0 0 1 1 1 0 1 0
m= 7     1 1 1 1 0 0 0 1 1 1
m= 8     0 0 0 1 0 1 0 0 0
m= 9     1 1 0 1 1 1 0 1
m=10     0 1 1 0 0 1 1
m=11     0 0 1 1 0 0
m=12     0 0 0 1 0
m=13     0 0 0 1
m=14     0 0 1
m=15     0 1
m=16     1
final step: y(-16) = a_16(0) = a_15(1) XOR (a_15(0) OR a_14(0)) = 1 XOR (0 OR 0) = 1
odd cell:   y(-15) = a_15(0) = a_14(1) XOR (a_14(0) OR a_13(0)) = 0 XOR (0 OR 0) = 0
other letter e_7 = 0: y(-15) = 1, y(-16) = 1

forward grid, positions -31..0 left to right ("#" = 1), column -1 marked by |:
t= 0 ......................#.#.....|#.   x^t(-1)=1
t= 1 .....................##.##...#|##   x^t(-1)=1
t= 2 ....................##..#.#.##|..   x^t(-1)=0
t= 3 ...................##.###.#.#.|##   x^t(-1)=1
t= 4 ..................##..#...#.#.|#.   x^t(-1)=1
t= 5 .................##.####.##.#.|##   x^t(-1)=1
t= 6 ................##..#....#..#.|#.   x^t(-1)=1
t= 7 ...............##.####..#####.|##   x^t(-1)=1
t= 8 ..............##..#...###.....|#.   x^t(-1)=1
t= 9 .............##.####.##..#...#|##   x^t(-1)=1
t=10 ............##..#....#.####.##|..   x^t(-1)=0
t=11 ...........##.####..##.#....#.|##   x^t(-1)=1
t=12 ..........##..#...###..##..##.|#.   x^t(-1)=1
t=13 .........##.####.##..###.###..|##   x^t(-1)=1
t=14 ........##..#....#.###...#..##|#.   x^t(-1)=1
t=15 .......##.####..##.#..#.#####.|.#   x^t(-1)=0
t=16 ......##..#...###..####.#....#|#.   x^t(-1)=1
column -1 forward : 1101111111011110
l = (e0,1,e1,1,..): 1101111111011111
agree for t<=14: True | t=15: forward 0 vs pin 1
```

The forced 1 is visible in both views:
- In the triangle, `y(-16) = a_15(1) = 1`, and `a_15(1)` itself comes from `a_14(2) = 1`.
- In the forward grid, column `-1` matches `l` through `t = 14`. At `t = 15` it reads 0 where the
  pin needs 1, because the true `y(-16) = 1` was cut off.

**(a) Kill construction, final collapse, even check.** The word is `e_0..e_4017` from `kill.e`.
At `j = 4018`:
- the letter `1` gives `y(-8037) = 1`, a nonzero digit;
- the forced letter `g_j = 0` is legal (preceded by `1`) and gives `y(-8037) = 0`, but
  `y(-8038) = 1`.

Forward replay: evolve the width-8037 row `y(-8037)..y(-1)` with deeper cells zero. Column `-1`
equals `l = (e_0, 1, e_1, 1, ...)` at every `t <= 8036`. At `t = 8037`, `x^8037(-1) = 0`, so the
pin fails at the exact time where the truncated cell `y(-8038)` first reaches column `-1`. The other branch is also
replayed. With letter `1`, `y(-8037) = 1`. The width-8036 row produces `x^8036(-1) = 0` against
`e_4018 = 1`. Every extension of `e_0..e_4017` therefore has `d_4018 != 0`, so `b_2009 != 0`.

**(b) Kill construction, legality collapse.** At `j = 193`, the letters are
`e_188..e_192 = 01010`:
- the forced letter `g_193 = 0` gives `d_193 = 0` (`y(-387) = y(-388) = 0`), but
  `e_192 e_193 = 00` is excluded from `X^(4)` (Lemma C);
- the letter `1` gives `y(-387) = y(-388) = 1`. Forward replay: the width-386 row produces
  `x^386(-1) = 0` against `e_193 = 1`.

The only letter that keeps the digit zero is the one `X^(4)` forbids.

**(c) Fixed targets, late forced 1.**
- fib: `j = 4001` with target `e_4001 = 0`. The sideways value is `y(-8003) = 1`. Forward replay of
  the width-8002 row `y(-8002)..y(-1)`: column `-1` equals `l` for `t < 8002`, and
  `x^8002(-1) = 1`. A row that vanishes beyond `-8002` produces `e_4001 = 1`, not the target's
  `0`. So the target forces a 1 at depth 8003: any finite `L` realising fib has width at least
  8003.
- tm: the same at `j = 4001`: `y(-8003) = 1`, and the replay gives `x^8002(-1) = 1` against
  `e_4001 = 0`.

All replays confirm (`all replays confirm: True`). For tm the same width bound, 8003, holds.

## 7. What the attempt establishes

- Proposition 1. In the inverse construction, stopped digits are exactly forward evolution of the
  finite prefix row. The method's freedom is the prefix, and no letter after the last nonzero
  digit is a choice.
- The digit tables for four constructions: 2001 digits for each fixed target and the greedy, and
  2009 for the lookahead greedy. None stops.
- The per-step mechanism. One free bit pays for the odd cell, and the even cell is a degree-`j`
  parity over a window of length about `0.85 j`. That check passed about 39% of the time, at every
  depth measured. The two collapse causes are the even check and legality in `X^(4)`, in a
  ratio of 74 to 52.
- Explicit replayed forced bits for each construction (section 6), one of them bit by bit. For
  the fixed targets, the consequence is a width bound: at least 8003.

None of this is a proof that no `L` exists. Each collapse belongs to its chosen prefix.

## 8. Independent reproduction (2026-10-12, second implementation)

The construction was implemented a second time, from scratch, as `digits.c` and
`search.c`, with forward replays in `replay_forward.py` and `verify_rows.py`. That
implementation uses two cells per letter, a base-4 digit `b_N = d_N`, and 2000
letters. It agrees with sections 1 to 6. Forward replays of `C_n` for `n` = 10, 60
and 200 reproduce every letter and every pin on each table.

Each table is one line per letter, giving `N`, `e_N`, `b_N` and both bits. Each
table has a nonzero digit at `N >= 1997`:

| target | table | zero digits of 2000 | longest zero run |
|---|---|---|---|
| Fibonacci | `digits_fib.txt` | 463 | 6 |
| Thue-Morse blocks (`110`/`1110`) | `digits_tm.txt` | 512 | 5 |
| Sturmian blocks (`110`/`11110`, slope `sqrt 2 - 1`), a third fixed target | `digits_sqrt2.txt` | 483 | 5 |
| greedy (`e_N := g_N` when legal) | `digits_greedy.txt` | 809 | 6 |
| depth-12 lookahead over all legal words (`search deep 12 2000`) | `digits_deep12.txt` | 773 | 12 |

The greedy and depth-12 words have no period below 400 on `e_1000..e_1999`.

**Sensitivity.** `search sens` flips single letters along the actual word. Along
Fibonacci at `N` = 25 to 800, the digit is sensitive to 36% to 52% of the earlier
letters, and the earliest sensitive letter is near `N/7`. The depth-12 word at `N =
400` gives the same picture. This matches the window of about `0.85 j` found in
section 5.

**Two further collapses, replayed forward.**

The first is `replay_look20_n21_N26.txt`, with the rule chain in
`chain_look20_N26.txt`. The row is `C_21`, of width 42, and its forced continuation
`e_21..e_26 = 011011` is legal. The letter that zeroes the odd cell is `e_26 = 1`,
and the pin then fails:

```
x^53(-1) = x^52(-2) XOR (x^52(-1) OR 0) = 1 XOR 1 = 0
```

The diagonal chain from `x^52(-2)` runs back 52 steps to the zero exterior. Each step
is asserted against the evolution.

The second is the best run of the depth-12 lookahead (`replay_deep12_n702_N714.txt`).
The row is `C_702`, of width 1404. Its forced continuation keeps every pin through `t
= 1427`, and then forces `e_714 = 0` after `e_713 = 0`. The result is `00`, which is
the second-pin cell `x^1426(-4) = 1`.
