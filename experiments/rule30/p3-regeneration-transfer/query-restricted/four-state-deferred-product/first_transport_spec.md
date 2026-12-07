CONSUMER — perspective 1: four-state deferred outer-product consumer (first inference pending)

Source: the exact singleton Rule 30 orbit; D(a,m,j) is canonical equation (44). This is a nonlocal growing-block descriptor, not a finite-window factor or spatial blocking.

At dyadic width m define E=D(a,m,j), U=D(a,m,j-m), V=D(a,m,j+m). Retain sigma=(E,Q), Q=U*V, encoded E+2Q in four states. State 3 is DEFERRED: the compressed outer product is one, so U=V=1 and their XOR cancels before either outer child is initialized; the remaining odd center correction is deferred. Store O(log(a+m+|j|+2)) metadata bits plus two state bits. Individual product leaves and boundary words are absent.

FIRST UNCERTAIN CHILD-TRANSPORT INFERENCE, fixed before coding: for fixed dyadic m and source phase a mod (2m), there is a single-valued table G_m(sigma,phase)=U XOR V. The Q=1 rows must return zero. Q=0 rows must be certified on actual singleton contexts; they cannot be filled from synthetic seeds. This is the exact early-outer contribution required by D(a,2m,j)=U+E+V+D(a+m,m,j).

Class under test: ANY four-state recoding that must preserve E and Q and answer this outer-cancellation query from the record, m and the stated phase, without additional child records or an absolute-clock oracle. A witness with five distinct (E,Q,U XOR V) profiles at one m/j/phase kills every four-state recoding in this class. A same-(E,Q) collision directly kills the proposed G_m.

Potential saving: successful G would cancel two growing outer child consumers before their initialization. No initialization or total o(n) theorem is assumed. The necessary first inference is tested before any remaining constructor is coded; if it fails, this file becomes KILL immediately. Merely discovering E/Q by initializing n/2 leaves is forbidden as the acceleration.
