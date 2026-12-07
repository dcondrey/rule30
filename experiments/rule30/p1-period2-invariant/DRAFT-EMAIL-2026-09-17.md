# DRAFT, NOT SENT. Needs David's approval. To Jarkko Kari, with a draft paper attached (to be written from docs/rule30/POSITION-PT2-2026-09-16.md and the two RESULTS documents, in the format of the first paper).

Subject: Rule 30: the period-two case

Jarkko,

Thank you for the endorsement. I published that first paper on arXiv.

I have continued working on the period-two case: the conjecture that no finite configuration has a centre column that is exactly 0101... forever. A draft is attached. The short version follows.

Pin the centre. At even times the boundary is 0, and at odd times the wall cell is 1 and masks it, so the left half of any such configuration is Rule 30 on a half-line with a permanent zero wall. Left-permutivity reconstructs that left row from the wall trace rho_k = s(2k,1) of the right half, which is the half-line driven by 0101... through the XOR. So the conjecture is: the wall trace of a finite seed driven by 0101... never equals the demand 1 - s(2k,-1) of a finite seed on the zero-wall half-line.

Proved: eventually periodic traces are safe (Kopra's two-column theorem applied to the pin and its forced neighbour), and 1,905 of the 65,536 right seeds of width 16 have provably eventually periodic traces (1,803 by a reachability certificate, the rest by entering one of eleven certified traps), by near-wall periodic blocks closed under every exterior input, which are blocking words in the sense of Blanchard and Tisseur; there are exactly two minimal ones up to width 17 and period 8. Measured: the trace language has entropy at most 0.124 bits (the SFT of its 4,189 minimal forbidden factors through length 60), the traces are the period-5 word 00001 with chaotic defects 97 percent of the time, and the pin survival of every finite configuration is a zero run in one reconstructed row whose extremes follow the fair-coin law at widths 16 to 24 (maxima 26, 28, 26, 30, 34 against expected 26, 28, 29, 32, 34 over up to eight million distinct traces, never deeper than the coin); at widths 26 and 28 (all 2^W seeds, M = 4096) one cluster of seeds sharing their first 24 cells reaches 44 against expected 36.3 and 39.3 (P about 0.004 and 0.03; 4 of the 16 settings of the four extra cells, a local cluster and not a family), and at width 30 (M = 1024) the maximum 35 is below expectation; distinct traces were not counted above width 26, so those expectations are upper bounds; while the body of the distribution carries the shields.

The draft carries everything, so that nothing has to be redone: the two lemmas with proofs, the shield certificate and the eleven traps, the census of all width-16 right seeds against three nulls with an independent second implementation, the entropy bound with its SFT sequence, the follower-set and pumping measurements against a count-matched random language, the near-wall identities to column -8, the exact small results from four refuted proof attempts on the zero-wall statement (two-to-one preimages, the finite-preimage criterion, the merge automaton with growth 1.6956^L, the conjugacy of the pinned rows with the full shift, the frame that settles by t = 12), the settling data, and the table of the twenty-odd mechanisms that failed with the exact counterexample for each.

Five questions, if you have a minute for any of them.

1. Is the wall trace of a one-sided CA driven by a periodic boundary sequence a studied object, and is there a soficity or entropy criterion for it, as there is for traces of CA on the full shift?
2. Does the rapid-left-expansivity argument of Kopra's Theorem 3.5 have slack for a hypothesis between width 1 and width 2: column 0 periodic and column -1 fixed only at odd times?
3. From a finite forbidden-factor list and an SFT entropy bound, is there any technique that decides positive versus zero entropy for such a trace, or a known obstruction to deciding it from finite data?
4. Do the counts of periodic points of Rule 30 (Table A.1 of Kopra's thesis) or Jen's cylindrical results say anything about period-two columns for spatially periodic initial conditions, the natural class after finite support?
5. If you had one afternoon on this, which invariant or which paper would you reach for first?

As before, I would rather hear where the draft is wrong than where it is right.

One more request. I plan to split off the trace language as a second, shorter paper: the 4,189 minimal forbidden factors, the entropy bound, the shield certificates, and the pumping structure, with soficity and zero entropy stated as open. That paper belongs in cs.FL with cross-lists to math.CO and nlin.CG. Your endorsement covers math.DS, and I have submission access to the cs categories already, so what I lack is math.CO and nlin.CG. If you are able to endorse for either, I would be grateful; if arXiv does not let you endorse those categories, a pointer to someone who can would help just as much.

David
