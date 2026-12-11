# run_datalog.py
# COSC 369 Final - Part 2: runs integers.lp and prints the results as tables
#
# Run:   python3 run_datalog.py
#        python3 run_datalog.py sphenic      (only one class)

import sys
import clingo

CLASSES = ["prime", "prime_power", "semiprime", "sphenic", "square_free", "no_class"]

# 1. Load the Datalog program and let clingo derive all the facts
ctl = clingo.Control()
ctl.load("integers.lp")
ctl.ground([("base", [])])

derived = []                                  # list of (class, number)
ctl.solve(on_model=lambda m: derived.extend(
    (atom.name, atom.arguments[0].number) for atom in m.symbols(shown=True)))

# 2. Group the numbers by class
by_class = {c: sorted(n for (name, n) in derived if name == c) for c in CLASSES}
by_number = {}
for name, n in derived:
    by_number.setdefault(n, []).append(name)

# 3. Query: all integers in each class (or just the class asked for)
wanted = sys.argv[1:] or CLASSES
print("=== Integers in each classification (Datalog) ===")
for c in wanted:
    print(f"{c:<12} {by_class.get(c, 'unknown class')}")

# 4. Test table: every integer and its classes
if not sys.argv[1:]:
    print("\n=== Test table ===")
    print(f"{'Number':<8}Classes")
    print("-" * 45)
    for n in sorted(by_number):
        classes = [c for c in CLASSES if c in by_number[n] and c != "no_class"]
        print(f"{n:<8}{', '.join(classes) if classes else '(none)'}")
    multi = [n for n in sorted(by_number) if len(by_number[n]) > 1]
    print("\nIn more than one class:", multi)
