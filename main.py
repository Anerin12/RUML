import sys
from typing import List

from rope import Rope


def print_rope_state(r: Rope) -> None:
    # Leaves left to right
    leaves: List[str] = r.collect_leaf_strings()
    for i, s in enumerate(leaves, start=1):
        print(f"Leaf {i}: {s}")

    # Internal nodes preorder (depth-first)
    weights: List[int] = r.collect_internal_weights_preorder()
    for i, w in enumerate(weights, start=1):
        print(f"Node {i}: {w}")

    # Full text
    print(r.to_string())


def main() -> None:
    data = sys.stdin.read().splitlines()
    if not data:
        return

    # Input parsing
    initial_text = data[0]

    if len(data) < 2:
        raise SystemExit("Missing second line with insert index and text")
    line2 = data[1]
    if " " in line2:
        idx_str, insert_text = line2.split(" ", 1)
    else:
        idx_str, insert_text = line2, ""
    insert_index = int(idx_str)

    if len(data) < 3:
        raise SystemExit("Missing third line with delete index and length")
    line3 = data[2].strip()
    parts = line3.split()
    if len(parts) != 2:
        raise SystemExit("Third line must contain two integers: index and length")
    delete_index = int(parts[0])
    delete_length = int(parts[1])

    # Build rope with max leaf size = 8
    rope = Rope.from_string(initial_text, max_leaf_size=8)
    print_rope_state(rope)

    # Insert
    rope = rope.insert(insert_index, insert_text)
    print_rope_state(rope)

    # Delete
    rope = rope.delete(delete_index, delete_length)
    print_rope_state(rope)


if __name__ == "__main__":
    main()
