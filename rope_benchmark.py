import random
import string
import time
from typing import List, Tuple

from rope import Rope


def random_ascii(length: int) -> str:
    alphabet = string.ascii_letters + string.digits + " "
    return "".join(random.choice(alphabet) for _ in range(length))


def build_rope(text: str, leaf: int) -> Rope:
    return Rope.from_string(text, max_leaf_size=leaf)


def measure_index(r: Rope, trials: int = 1000) -> float:
    n = len(r)
    if n == 0:
        return 0.0
    start = time.perf_counter()
    s = 0
    for _ in range(trials):
        i = random.randrange(n)
        s ^= ord(r.index(i))
    end = time.perf_counter()
    # consume s to avoid optimization
    if s == 42_4242:
        print("magic:", s)
    return (end - start) / trials


def measure_insert_delete(text: str, leaf: int, ops: int = 100) -> Tuple[float, float]:
    r = build_rope(text, leaf)
    n = len(r)
    # inserts
    t0 = time.perf_counter()
    for _ in range(ops):
        pos = random.randrange(len(r) + 1)
        payload = random_ascii(leaf // 2 or 1)
        r = r.insert(pos, payload)
    t1 = time.perf_counter()

    # deletes
    for _ in range(ops):
        if len(r) == 0:
            break
        pos = random.randrange(len(r))
        length = random.randrange(1, min(leaf, len(r) - pos) + 1)
        r = r.delete(pos, length)
    t2 = time.perf_counter()

    return (t1 - t0) / max(ops, 1), (t2 - t1) / max(ops, 1)


def run_suite(sizes: List[int], leaves: List[int]) -> None:
    random.seed(0)
    for n in sizes:
        text = random_ascii(n)
        for leaf in leaves:
            r = build_rope(text, leaf)
            t_build = 0.0  # build is included in from_string
            t_index = measure_index(r, trials=min(5000, max(1000, n)))
            t_ins, t_del = measure_insert_delete(text, leaf, ops=200)
            print(
                f"size={n:>7}, leaf={leaf:>3} | index={t_index*1e6:8.2f} us | "
                f"insert/op={t_ins*1e6:8.2f} us | delete/op={t_del*1e6:8.2f} us"
            )


if __name__ == "__main__":
    run_suite(
        sizes=[10, 1000, 100000],
        leaves=[4, 8, 32, 128],
    )
