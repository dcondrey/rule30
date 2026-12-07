# Isolated-pulse zero-sample bound

Date: 2026-09-24.

The atlas records `4e17f657da4b8206`, `a09844403c7a21f5`, and
`550e0e90f3b76807` contain the measured law `max_zero_run=p+2` for the
periodic boundary `0^(p-1)1`, with `p>=5` checked only over finite period
ranges. Relevant sources are the
[general-period report](../../../docs/rule30/RESULTS-r1/RESULTS-r1-general-period.md),
[width-saturation report](../../../docs/rule30/RESULTS-p1/RESULTS-p1-modal-pilot-width-saturation.md),
and [rotation report](../../../docs/rule30/RESULTS-p1/RESULTS-p1-clustered-ones-rotation-sawtooth.md).

The proposed proof has two parts, neither requiring a new period sweep:

1. A local boundary word `0010000` cannot have right-neighbor zero at
   all six of its center-zero positions. Its middle neighbor bit is free.
2. At every integer `p>=5`, an explicit finite initial right row attains
   `p+2` consecutive zero samples under the boundary `0^(p-1)1`.
   The construction uses the exact first four cells behind an incoming
   left-moving front, followed by cancellation at the boundary pulse.

The database and full sources were searched for isolated pulses, the
isolated-one family, the `p+2` bound, and its local observation words.
The existing period/width measurements, rotation tables, and light-cone
enumerations are to remain frozen. The new verification is a Lean proof
of the local implication and the front recurrence, followed by written
all-period and sharpness arguments.

The old strip routine advances from an unsampled previous zero phase
before its first sample. The report must distinguish this initialization
from an arbitrary fresh right row at phase zero, and must not silently
interpret a phase-dependent prefix bound as an arbitrary-phase theorem.

This concerns a driven right half-line. It does not impose the center's
own Rule 30 equation. Excluding an all-zero sampled neighbor trace is
not the same as excluding the center period or solving P1.
