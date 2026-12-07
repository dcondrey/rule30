# Third exact origin image, without changing the all-onset objective

The projected points' new27-letter word is a literal singleton ghost.
Test a stronger origin domain rather than treating larger-domain rank
failures as actual-origin obstructions. Define L3=Q0(L2) union Q1(L2)
by the exact one-cell canonical quotient, including empty words.
Construct its complete image NFA by determinizing the input L2 NFA
only along reachable quotient states. A200000-state construction cap
is a practical probe limit: hitting it is incomplete, not emptiness.

The coverage argument is mathematical: the established L2 contains
empty and is Q-closed. Thus L3 is contained in L2, contains empty,
and Q(L3) is contained in Q(L2)=L3 by monotonicity. Induction from
the empty canonical core puts every free-origin core, hence every
actual singleton core, in L3 at every time. More generally the same
argument applies to every fixed iterated image Lm. This does not
identify free histories with the unique actual singleton history.

Classify the complete new counterword and all364 frozen basis words
against the exact NFA. These classifications are finite controls,
not all-word rank descent or all-onset progress. Save the entire NFA,
complete construction flag and classifications. Before adopting any
image/coverage claim require independent reconstruction of every
input epsilon closure, quotient transition and normalized terminal,
with negative controls. Keep all H, full legal v, clock and prefix
defects. No representative or rank class is closed by this probe.
