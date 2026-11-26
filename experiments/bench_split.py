"""Đo thời gian một lần gọi của ba phép chia trên hoán vị ngẫu nhiên.

    python experiments/bench_split.py

Mỗi M: 4 phương pháp mã hóa (ESP32), instance seed 1000M, 200 hoán vị ngẫu nhiên mỗi
phương pháp. In thời gian trung bình (ms) mỗi lần gọi. Xem notes/Summary.md, mục 3.1a.
"""

import time

import numpy as np

from uavaoi import params as P
from uavaoi.instance import make_instance
from uavaoi.split import SPLITS

MS = (40, 60, 80, 100, 120)
N_PERMS = 200


def main() -> None:
    rng = np.random.default_rng(0)
    print("M    " + "".join(f"{name:>10}" for name in SPLITS) + "   (ms / lần gọi)")
    for M in MS:
        total = dict.fromkeys(SPLITS, 0.0)
        calls = 0
        for method in P.METHODS:
            inst = make_instance(M, P.TAU["ESP32"][method], seed=1000 * M)
            perms = [np.arange(1, M + 1, dtype=np.int64)[rng.permutation(M)]
                     for _ in range(N_PERMS)]
            for name, split in SPLITS.items():
                t0 = time.perf_counter()
                for perm in perms:
                    split(inst, perm)
                total[name] += time.perf_counter() - t0
            calls += N_PERMS
        print(f"{M:<5}" + "".join(f"{total[name] / calls * 1e3:10.2f}" for name in SPLITS))


if __name__ == "__main__":
    main()
