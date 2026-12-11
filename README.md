# COSC369-Final-Project
Final Project for Software Engineering
# COSC 369 Final – Question 5: Professor Schedule Q&A System

This is the final project's Question 5, built on top of my midterm project.
The midterm C program still generates the teaching and office-hours schedules.
The new question-and-answer system learns facts and rules from the course
syllabus and the class schedule, trains on example questions, and then answers
questions about a professor's schedule in plain English.

## Files (in `final_q5/`)

| File | What it is |
|---|---|
| `qa_system.py` | The question-and-answer program |
| `syllabus.txt` | Input 1: the real COSC 369 syllabus (unstructured text) |
| `classes.txt` | Input 2: the class schedule, in the midterm's format (structured) |
| `train_questions.txt` | Training data set: 55 questions labeled with their question type |
| `test_questions.txt` | Test data set: 21 new questions with their expected answers |
| `knowledge.pl` | *Created when the program runs:* the Prolog facts and rules it learned |
| `q5_output.txt` | *Created by `make qa`:* the full test results |

The two input files are stored locally, so the system runs without an
internet connection and gives the same results every time.

## Requirements

- `gcc` and `make` (for the midterm C program)
- Python 3 (no extra packages needed)
- SWI-Prolog (the `swipl` command)

On Ubuntu:
```
sudo apt install build-essential python3 swi-prolog
```

## How to run

From the midterm project folder:

```
make qa
```

This builds the C program and static library, runs the midterm schedule
program, then runs the Q&A system, which:

1. **Learns facts** from `syllabus.txt` and `classes.txt` and saves them in `knowledge.pl`
2. **Trains** on `train_questions.txt`
3. **Tests** itself on `test_questions.txt` and prints the score

To type your own questions:

```
cd final_q5
python3 qa_system.py ask
```

Type `quit` to stop.

## Example questions

- Who teaches COSC 369?
- When are Dr. Tankeh's office hours?
- Where is Dr. Tankeh's office?
- What days does Dr. Smith teach?
- Who has office hours on Tuesday?
- Can I visit Dr. Tankeh on Thursday?
- Is
