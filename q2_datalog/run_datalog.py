# run_datalog.py - COSC 369 Final, Question 2
# Runs integers.lp with clingo and prints the integers in each group,
# then a table of every integer and its groups.
#
# Run:  ~/dlenv/bin/python run_datalog.py
#       ~/dlenv/bin/python run_datalog.py sphenic

import sys
import clingo

GROUPS = ["prime", "prime_power", "semiprime", "sphenic", "square_free", "no_group"]

ctl = clingo.Control()
ctl.load("integers.lp")
ctl.ground([("base", [])])

derived = []
ctl.solve(on_model=lambda m: derived.extend(
    (atom.name, atom.arguments[0].number) for atom in m.symbols(shown=True)))

by_group = {g: sorted(n for name, n in derived if name == g) for g in GROUPS}
by_number = {}
for name, n in derived:
    by_number.setdefault(n, []).append(name)

print("=== Integers in each group (Datalog) ===")
for g in sys.argv[1:] or GROUPS:
    print(f"{g:<12} {by_group.get(g, 'unknown group')}")

if not sys.argv[1:]:
    print("\n=== Test table ===")
    for n in sorted(by_number):
        groups = [g for g in GROUPS if g in by_number[n] and g != "no_group"]
        print(f"{n:<8}{', '.join(groups) if groups else '(none)'}")
    multi = [n for n in sorted(by_number) if len(by_number[n]) > 1]
    print("\nIn more than one group:", multi)
