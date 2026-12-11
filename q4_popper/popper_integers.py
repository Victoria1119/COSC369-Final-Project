# popper_integers.py - COSC 369 Final, Question 4 (Popper)
# Popper learns the rules for prime_power, semiprime and sphenic from examples.
# For each group, the program writes Popper's three input files
# (bk.pl, bias.pl, exs.pl), runs Popper, and tests the learned rule on
# numbers Popper never saw: the 15 test integers and 201-300.
#
# Run inside the Popper folder:  python3 popper_integers.py

import os
import subprocess

GROUPS = ["prime_power", "semiprime", "sphenic"]
TEST_NUMBERS = [7, 12, 15, 16, 27, 30, 36, 42, 49, 60, 66, 70, 77, 105, 121]
TRAIN_NUMBERS = [n for n in range(2, 201) if n not in TEST_NUMBERS]
UNSEEN_NUMBERS = TEST_NUMBERS + list(range(201, 301))


def prime_factors(n):
    factors = []
    d = 2
    while n > 1:
        while n % d == 0:
            factors.append(d)
            n = n // d
        d = d + 1
    return factors


# The correct answer, used to label the examples and to check Popper's rule
def is_in_group(n, group):
    different = len(set(prime_factors(n)))
    total = len(prime_factors(n))
    if group == "prime_power":
        return different == 1
    if group == "semiprime":
        return total == 2
    if group == "sphenic":
        return different == 3 and total == 3


def write_files(folder, group):
    os.makedirs(folder, exist_ok=True)

    with open(folder + "/bk.pl", "w") as f:
        f.write("one(1).\ntwo(2).\nthree(3).\n")
        for n in range(2, 301):
            f.write(f"different_primes({n}, {len(set(prime_factors(n)))}).\n")
        for n in range(2, 301):
            f.write(f"all_primes({n}, {len(prime_factors(n))}).\n")
        # even/1 is not needed for any group; Popper should learn to ignore it
        for n in range(2, 301):
            if n % 2 == 0:
                f.write(f"even({n}).\n")

    with open(folder + "/bias.pl", "w") as f:
        f.write(f"head_pred({group},1).\n")
        for word, size in [("different_primes", 2), ("all_primes", 2), ("even", 1),
                           ("one", 1), ("two", 1), ("three", 1)]:
            f.write(f"body_pred({word},{size}).\n")
        f.write("max_body(4).\n")

    with open(folder + "/exs.pl", "w") as f:
        for n in TRAIN_NUMBERS:
            if is_in_group(n, group):
                f.write(f"pos({group}({n})).\n")
            else:
                f.write(f"neg({group}({n})).\n")


def run_popper(folder):
    result = subprocess.run(["uv", "run", "popper.py", folder],
                            capture_output=True, text=True)
    lines = (result.stdout + result.stderr).splitlines()
    # The final rule is the first rule after the SOLUTION line, e.g.
    #   0.4s sphenic(V0):- all_primes(V0,V1),three(V1),different_primes(V0,V1).
    for i, line in enumerate(lines):
        if "SOLUTION" in line:
            for after in lines[i + 1:]:
                if ":-" in after:
                    return after.split(maxsplit=1)[1]
    return None


def test_rule(folder, group, rule):
    with open(folder + "/learned.pl", "w") as f:
        f.write(open(folder + "/bk.pl").read())
        f.write(rule + "\n")

    correct = 0
    said_yes = []
    for n in UNSEEN_NUMBERS:
        answer = subprocess.run(["swipl", "-q", "-g", f"{group}({n})", "-t", "halt",
                                 folder + "/learned.pl"], capture_output=True)
        popper_says = (answer.returncode == 0)     # exit code 0 means Prolog said true
        if popper_says and n in TEST_NUMBERS:
            said_yes.append(n)
        if popper_says == is_in_group(n, group):
            correct = correct + 1
        else:
            print(f"    Mistake on {n}")
    print("  Test integers in this group:", said_yes)
    print(f"  Tested on {len(UNSEEN_NUMBERS)} unseen numbers: {correct} correct")


for group in GROUPS:
    folder = "examples/integers_" + group
    print("=" * 60)
    print("Group:", group)

    write_files(folder, group)
    rule = run_popper(folder)
    if rule is None:
        print("  Popper did not find a rule.")
        continue
    print("  Rule learned by Popper:", rule)
    test_rule(folder, group, rule)
