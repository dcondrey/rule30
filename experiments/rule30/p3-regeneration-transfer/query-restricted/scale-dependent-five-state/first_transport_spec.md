CONSUMER — perspective 2: SCALE-DEPENDENT five-state early-cancellation consumer; first inference pending.

Use canonical D(a,m,j), actual singleton source, dyadic root n. E=D(a,m,0), U=D(a,m,-m), V=D(a,m,m), Q=U*V, R=U XOR V. The intended record stores one of FIVE labels, scale metadata n,a,m,j, and no product leaves or full outer words.

Scale bits fixed before testing:
  nu=((n mod 32)//16).
  chi=((a//(2*m)) XOR (n//(4*m))) AND 1.
  kappa=((a//(2*m)) XOR (a//(4*m)) XOR (n//(4*m))) AND 1.

Encoding: start with s=E+2Q; replace s=1 by fifth state s=4 when chi=1. Fifth state represents the previously unresolved outer XOR zero, not the separate U,V products. States 2/3 certify paired cancellation and R=0. State 1 represents R=1 XOR nu; state 4 represents R=nu; state 0 transports to R=kappa XOR nu. Thus G(n mod32,s,kappa) is:
  G(2)=G(3)=0; G(1)=1 XOR nu; G(4)=nu; G(0)=kappa XOR nu.

FIRST UNCERTAIN CHILD-TRANSPORT INFERENCE: at n=1024,m=16,a=512,j=0, encoding and G must produce R=1 for the actual child contribution U XOR V in the selected parent at clock a+2m=544. Test ONLY this case before testing any other transport or constructing the remaining consumer. Independent reference is original Rule 30 truth-table evolution of the singleton, cross-checked with original Rule 150 truth-table evolution; no production decoder or supplied defect answer is used.

If that first case passes, test the scale-lifted SAME rule at n=1024,m=32,a=512, then the remaining actual temporal children in this dyadic bottleneck. No lookup exception may be added after seeing a witness. Every tested parent has actual selected readout x_0(a+2m).

Cancellation is intended to take place BEFORE creating the two outer child descriptors: compute G from the five-state record and scale arithmetic, pass E XOR G into D(a,2m,0), and request only its actual late child. The compressed record carries the outer XOR through G, never a full product expansion. Source acquisition of E/Q and recursive five-state transport are still unproved; metadata itself is O(log n) bits and its arithmetic/copying is charged. Successful readout alone would not prove fewer than n/2 records or total o(n). No full constructor is coded until this necessary inference survives. A witness immediately changes this output to KILL.

Scope: five-state encoding plus the explicit dyadic scaled-start transport above, not all scale-dependent consumers.
