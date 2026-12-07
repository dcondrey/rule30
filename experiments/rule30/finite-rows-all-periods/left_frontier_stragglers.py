"""Run the (word, depth) jobs missing from left_frontier_p8_d12.jsonl."""
import json
from multiprocessing import Pool

from left_frontier_census import job

JOBS = [((0, 1), 19), ((1, 0), 19), ((1, 1, 0, 1), 17), ((1, 1, 0, 1), 19),
        ((1, 1, 1, 0), 17), ((1, 1, 1, 0), 19)]

if __name__ == "__main__":
    with Pool(6) as pool:
        for rec in pool.imap_unordered(job, JOBS):
            print(json.dumps(rec), flush=True)
