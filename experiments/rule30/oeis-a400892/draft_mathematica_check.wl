a[n_] := Length@Union@Table[
    Module[{r = IntegerDigits[x, 2, 2 n - 1], w = {}},
        Do[
            If[EvenQ[t], AppendTo[w, r[[1]]]];
            r = Table[BitXor[If[i == 1, Mod[t, 2], r[[i - 1]]], BitOr[r[[i]], r[[i + 1]]]], {i, Length[r] - 1}],
            {t, 0, 2 n - 2}];
        FromDigits[w, 2]],
    {x, 0, 2^(2 n - 1) - 1}];
Print[Array[a, 8]]
