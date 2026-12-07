from fastdk_fastedge import append_edge_fast
edge = (0, 1, 2)
endpoint = 1
for v in range(4):
    f = append_edge_fast(edge, endpoint, v)
    print(f"append {v} -> {f}")
