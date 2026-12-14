"""What do the 256 rules do, and is there a game in them?

    python3 experiments.py

Three questions, each answered by counting.
 1. Reading: from one piece of cloth, can the rule be worked out?
 2. Flying: which rules weave cloth a shuttle can steer through?
 3. Sorting: how many rules are blank, striped or busy?
"""
import random

from rule_model import W, WRAP, step, dot_seed, random_seed, sparse_seed, weave


def cases_seen(cloth):
    """Which of the eight cases turn up in the cloth above its last row."""
    seen = set()
    for row in cloth[:-1]:
        for i in range(len(row)):
            seen.add(row[i - 1] * 4 + row[i] * 2 + row[(i + 1) % len(row)])
    return seen


def reading():
    print("1. READING THE CLOTH\n")
    for name, seed in (("one dot", dot_seed()), ("random row", random_seed(random.Random(7)))):
        print(f"   Seed: {name}")
        for rows in (2, 4, 8, 16, 30, 64):
            pieces = {}
            for rule in range(256):
                pieces.setdefault(tuple(map(tuple, weave(seed, rule, rows))), []).append(rule)
            alone = sum(1 for r in pieces.values() if len(r) == 1)
            biggest = max(len(r) for r in pieces.values())
            print(f"     {rows:3} rows: {len(pieces):3} different pieces from 256 rules; "
                  f"{alone:3} rules have a piece to themselves; the commonest piece is shared by {biggest}")
        print()
    seed = dot_seed()
    short = sum(1 for rule in range(256) if len(cases_seen(weave(seed, rule, 30))) < 8)
    print(f"   From one dot, {short} of 256 rules never meet all eight cases in 30 rows,")
    print("   so some of their answers cannot be read off the cloth and do not matter.\n")


MASK = (1 << W) - 1


def fast_step(bits, rule):
    """step() on a whole row held as one number, ends joined. Checked against
    step() before it is used."""
    left = ((bits >> 1) | (bits << (W - 1))) & MASK      # each cell's left neighbour
    right = ((bits << 1) | (bits >> (W - 1))) & MASK
    out = 0
    for case in range(8):
        if (rule >> case) & 1:
            out |= ((left if case & 4 else ~left) & (bits if case & 2 else ~bits)
                    & (right if case & 1 else ~right))
    return out & MASK


def to_bits(row):
    # cell 0 is the highest bit, so a cell's left neighbour is one bit up
    n = 0
    for c in row:
        n = (n << 1) | c
    return n


def spread(reach):
    return (reach | (reach >> 1) | (reach << (W - 1)) | (reach << 1) | (reach >> (W - 1))) & MASK


def stretch(rule, seed, rows):
    """One stretch of the run: `rows` rows from a seed, every shuttle at once.
    Returns (share of the columns above the seed a shuttle can start in and
    come out alive, share of cells empty)."""
    bits = to_bits(seed)
    reach = spread(MASK) & ~bits & MASK        # shuttles arrive over empty cloth
    empty = W - bin(bits).count("1")
    for _ in range(rows - 1):
        bits = fast_step(bits, rule)
        reach = spread(reach) & ~bits & MASK
        empty += W - bin(bits).count("1")
    # walk back: which starting columns had a way through? Count the survivors' share instead
    return bin(reach).count("1") / W, empty / (rows * W)


def safe_starts(rule, seed, rows):
    """Share of the 96 starting columns from which some way through exists."""
    cloth = [to_bits(seed)]
    for _ in range(rows - 1):
        cloth.append(fast_step(cloth[-1], rule))
    alive = ~cloth[-1] & MASK                  # work upward from the last row
    for bits in reversed(cloth[:-1]):
        alive = spread(alive) & ~bits & MASK
    return bin(spread(alive)).count("1") / W   # from the empty row above the seed


def flying():
    rng = random.Random(5)
    for _ in range(50):                        # the quick step agrees with the rule book
        row, rule = random_seed(rng), rng.randrange(256)
        assert fast_step(to_bits(row), rule) == to_bits(step(row, rule))

    print("2. FLYING THROUGH IT\n")
    trials, rows = 200, 64
    print(f"   A stretch is {rows} rows woven from three dots, met from empty cloth.")
    print(f"   {trials} stretches a rule. A shuttle moves at most one cell a row.\n")
    kinds = {"no way through, sometimes or always": [], "nothing to dodge (over 95% empty)": [],
             "safe from every column": [], "a way through, but not from everywhere": []}
    notes = {}
    for rule in range(256):
        worst, total, empty = 1.0, 0.0, 0.0
        for t in range(trials):
            seed = sparse_seed(random.Random(1000 * rule + t), dots=3)
            share = safe_starts(rule, seed, rows)
            worst = min(worst, share)
            total += share
            empty += stretch(rule, seed, rows)[1]
        total /= trials
        empty /= trials
        if worst == 0:
            kind = "no way through, sometimes or always"
        elif empty > 0.95:
            kind = "nothing to dodge (over 95% empty)"
        elif total > 0.999:
            kind = "safe from every column"
        else:
            kind = "a way through, but not from everywhere"
        kinds[kind].append(rule)
        notes[rule] = (empty, total, worst)
    for kind, rules in kinds.items():
        print(f"     {kind:40} {len(rules):3} rules")
    for famous in (30, 90, 110, 184):
        kind = next(k for k, r in kinds.items() if famous in r)
        e, s, w = notes[famous]
        print(f"     Rule {famous}: {kind}. Empty {e:.0%}, safe starts {s:.0%} on average, {w:.0%} at worst.")
    last = "a way through, but not from everywhere"
    print(f"\n   The rules with {last} (cells empty, safe starting columns on average, at worst):")
    for rule in kinds[last]:
        e, s, w = notes[rule]
        print(f"       rule {rule:3}   empty {e:4.0%}   safe starts {s:4.0%}   worst {w:4.0%}")
    print()


def sorting():
    print("3. SORTING THE RULES\n")
    seed = random_seed(random.Random(11))
    kinds = {"goes blank or solid": [], "freezes into stripes": [], "repeats within 16 rows": [],
             "repeats, sliding sideways": [], "keeps changing": []}
    for rule in range(256):
        cloth = weave(seed, rule, 600)
        last = cloth[-1]
        turns = [last[k:] + last[:k] for k in range(1, W)]
        if sum(last) in (0, W) and sum(cloth[-2]) in (0, W):
            kind = "goes blank or solid"
        elif last == cloth[-2]:
            kind = "freezes into stripes"
        elif any(last == cloth[-1 - p] for p in range(2, 17)):
            kind = "repeats within 16 rows"
        elif any(cloth[-1 - p] in turns for p in range(1, 17)):
            kind = "repeats, sliding sideways"
        else:
            kind = "keeps changing"
        kinds[kind].append(rule)
    print("   From a random row, after 600 rows, 96 cells wide with the ends joined:")
    for kind, rules in kinds.items():
        print(f"     {kind:26} {len(rules):3} rules")
    print("\n   Keeps changing: " + " ".join(str(r) for r in kinds["keeps changing"]))


if __name__ == "__main__":
    reading()
    flying()
    sorting()
