# COSC 369 Software Engineering I – Final Project

**V. Stiles** · Bowie State University · Fall 2026

This project classifies integers by their prime factorisation using four
different approaches (Questions 1–4), and extends my midterm project into a
question-and-answer system about professor schedules (Question 5).

All four integer implementations use the same 15 test integers so their
results can be compared:
7, 12, 15, 16, 27, 30, 36, 42, 49, 60, 66, 70, 77, 105, 121

## Repository structure

q1_prolog/: Question 1: Prolog classification (`integers.pl`) 
q2_datalog/: Question 2: Datalog classification (`integers.lp`, `run_datalog.py`) 
q3_neo4j/: Question 3: Neo4j graph and Cypher queries (`integers.cypher`) 
q4_popper: Question 4: Popper learning the rules from examples (`popper_integers.py`) 
q5_midterm_qa: Question 5: my midterm project plus the Q&A system in `final_q5/` 


## Expected results (all four integer implementations)

| Classification | Integers |
|---|---|
| Prime | 7 |
| Prime power | 7, 16, 27, 49, 121 |
| Semiprime | 15, 49, 77, 121 |
| Sphenic | 30, 42, 66, 70, 105 |
| Square-free | 7, 15, 30, 42, 66, 70, 77, 105 |
| None of these | 12, 36, 60 |

Integers in more than one class: 7, 15, 30, 42, 49, 66, 70, 77, 105, 121

---

## Question 1 – Prolog

**Requires:** SWI-Prolog (`sudo apt install swi-prolog`)

```
cd q1_prolog
swipl integers.pl
?- show_table.
?- classify(49, Group).
?- members_of(sphenic, Numbers).
?- halt.
```

## Question 2 – Datalog
*I initially planned to use Soufflé, but due to technical issues on my computer, I used Clingo as an alternative while keeping the implementation limited to Datalog-style rules.
**Requires:** Python 3 and clingo, installed in a virtual environment:
```
python3 -m venv ~/dlenv
~/dlenv/bin/pip install clingo
```

**Run:**
```
cd q2_datalog
~/dlenv/bin/python -m clingo integers.lp
~/dlenv/bin/python run_datalog.py
~/dlenv/bin/python run_datalog.py sphenic
```

## Question 3 – Neo4j

**Requires:** a free Neo4j AuraDB instance (https://console.neo4j.io), with nothing to install.
The Cypher script clears existing nodes and relationships before creating the graph. Run this script in a separate or empty Neo4j database to avoid deleting unrelated data.
1. Create a free instance and open the **Query** tool.
2. Run each step of `q3_neo4j/integers.cypher` one at a time:
   - Step 1 creates the Integer and Prime nodes and the `HAS_FACTOR` relationships
   - Step 2 creates the Category nodes
   - Step 3 runs the five classification queries
   - Step 4 shows the results as tables
   - Step 5 shows a graph of five integers (switch the result to the **Graph** view)

## Question 4 – Popper

**Requires:** run on an AWS EC2 Ubuntu 24.04 instance with:
- SWI-Prolog 9.2 or newer:

  sudo add-apt-repository ppa:swi-prolog/stable
  sudo apt install swi-prolog-nox

- `uv` (https://docs.astral.sh/uv/)
- Popper: `git clone https://github.com/logic-and-learning-lab/Popper.git`

**Run** (copy `popper_integers.py` into the Popper folder first):

cd ~/Popper
uv python pin 3.14
python3 popper_integers.py


The script writes Popper's input files (`bk.pl`, `bias.pl`, `exs.pl`) for
prime_power, semiprime and sphenic, runs Popper on each, and tests the learned
rule on 115 integers Popper never saw. Popper's ortools dependency does not
support Python 3.15 yet, so Python 3.14 is pinned.

The learned rules are evaluated on 115 integers that
were not included as labeled training examples.
The Prolog, Datalog, and Neo4j implementations evaluate all five classifications. The Popper implementation learns and evaluates three classifications: prime power, semiprime, and sphenic, as required by Question 4.

## Question 5 – Midterm revisited: professor schedule Q&A system

**Requires:** `gcc`, `make`, Python 3 and SWI-Prolog
pip install python-docx openpyxl

cd q5_midterm_qa
make qa


This builds the midterm C program and static library, runs the schedule
generator, then runs the Q&A system, which learns facts from the syllabus and
class schedule, trains on `train_questions.txt`, and scores itself on
`test_questions.txt` (20/21 correct). To ask your own questions:


cd final_q5
python3 qa_system.py ask


See q5_midterm_qa/README.md for additional details.
