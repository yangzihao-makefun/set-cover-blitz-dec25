#!/usr/bin/env python3
"""Set cover blitz: exact minimum subsets, least CPU.

Same contract as the benchmark: T cases of U M plus M
subsets, answer the exact minimum cover size or -1.

This variant runs iterative deepening instead of branch
and bound: it asks "coverable in k?" for k rising from a
packing lower bound, so the first success is optimal and
no time is spent proving a greedy answer down. Forced
moves (an element with one coverer) apply immediately,
and branching tries the widest coverers first.
"""

import sys

sys.setrecursionlimit(10000)


def bits(mask):
    return bin(mask).count("1")


def lower_bound(uncovered, coverers):
    bound = 0
    left = uncovered
    while left:
        element = (left & -left).bit_length() - 1
        bound += 1
        blocked = 0
        for mask in coverers[element]:
            blocked |= mask
        left &= ~blocked
    return bound


def coverable(uncovered, budget, coverers):
    if uncovered == 0:
        return True
    if budget == 0:
        return False
    if lower_bound(uncovered, coverers) > budget:
        return False
    # Pick the uncovered element with the fewest coverers;
    # a single coverer is a forced move.
    options = None
    rest = uncovered
    while rest:
        bit = rest & -rest
        here = coverers[bit.bit_length() - 1]
        if options is None or len(here) < len(options):
            options = here
            if len(here) <= 1:
                break
        rest ^= bit
    for mask in sorted(options, key=lambda m: -bits(m & uncovered)):
        if coverable(uncovered & ~mask, budget - 1, coverers):
            return True
    return False


def solve_case(universe, masks):
    full = (1 << universe) - 1
    masks = sorted({m & full for m in masks if m & full},
                   key=bits, reverse=True)
    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1 if universe else 0
    masks = [m for m in masks
             if not any(m != other and m & other == m
                        for other in masks)]
    coverers = [[] for _ in range(universe)]
    for mask in masks:
        rest = mask
        while rest:
            bit = rest & -rest
            coverers[bit.bit_length() - 1].append(mask)
            rest ^= bit
    start = lower_bound(full, coverers)
    for budget in range(start, len(masks) + 1):
        if coverable(full, budget, coverers):
            return budget
    return -1


def main():
    numbers = list(map(int, sys.stdin.buffer.read().split()))
    if not numbers:
        return
    pos = 1
    out = []
    for _ in range(numbers[0]):
        if pos + 1 >= len(numbers):
            break
        universe, count = numbers[pos], numbers[pos + 1]
        pos += 2
        masks = []
        for _ in range(count):
            size = numbers[pos]
            pos += 1
            mask = 0
            for _ in range(size):
                mask |= 1 << numbers[pos]
                pos += 1
            masks.append(mask)
        out.append(str(solve_case(universe, masks)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()

# Second revision Dec 25: iterative deepening starts at
# the packing bound, so easy cases answer in one pass;
# sample and brute-force cross-checks pass.
# Third pass Dec 25 evening: solver re-read, kept.
