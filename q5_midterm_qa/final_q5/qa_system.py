# qa_system.py - COSC 369 Final, Question 5
# A question-and-answer system about professor schedules.
# 1. Learns Prolog facts from two input files: syllabus.txt (the real COSC 369
#    syllabus, unstructured text) and classes.txt (class schedule, midterm format).
# 2. Trains a Naive Bayes classifier on train_questions.txt to recognize
#    the type of a question.
# 3. Answers the new questions in test_questions.txt using Prolog and scores them.
#
# Run:  python3 qa_system.py         (learn, train and test)
#       python3 qa_system.py ask     (learn, train, then type your own questions)
# Needs SWI-Prolog (swipl).

import re
import sys
import math
import subprocess

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]


def q(text):
    return "'" + str(text).strip().replace("'", "\\'") + "'"


def nice_time(t):
    t = t.strip().upper().replace(" ", "")
    hour_min, ampm = t[:-2], t[-2:]
    if ":" not in hour_min:
        hour_min += ":00"
    return hour_min.lstrip("0") + " " + ampm


def minutes(t):
    hour_min, ampm = t.split()
    hour, minute = [int(x) for x in hour_min.split(":")]
    if ampm == "PM" and hour != 12:
        hour += 12
    if ampm == "AM" and hour == 12:
        hour = 0
    return hour * 60 + minute


def find_days(text):
    found = []
    for word in re.findall(r"[A-Za-z]+", text):
        for day in DAYS:
            if word.lower()[:3] == day[:3] and day not in found:
                found.append(day)
    return found


def time_range(text):
    m = re.search(r"(\d{1,2}(?::\d\d)?)\s*([AaPp][Mm])?\s*(?:-|to)\s*(\d{1,2}(?::\d\d)?)\s*([AaPp][Mm])", text)
    if not m:
        return None
    start, start_ampm, end, end_ampm = m.groups()
    if not start_ampm:
        # "10:45-1pm": no AM/PM on the start, so if start hour > end hour it must be AM
        start_hour, end_hour = int(start.split(":")[0]), int(end.split(":")[0])
        start_ampm = "AM" if start_hour > end_hour and end_hour != 12 else end_ampm
    return nice_time(start + start_ampm), nice_time(end + end_ampm)


def learn_facts():
    facts = set()

    # COSC369|Software Engineering I|Dr.Tankeh|-T-R-|09:30AM|10:45AM|CS108
    # days are MTWRF, with "-" for no class that day
    for line in open("classes.txt"):
        parts = line.strip().split("|")
        if len(parts) < 7:
            continue
        code, title, prof, days, start, end, room = parts
        facts.add(f"course({q(code)}, {q(title)}, {q(room)}).")
        facts.add(f"teaches({q(prof.replace(' ', ''))}, {q(code)}).")
        for i, letter in enumerate(days[:5]):
            if letter != "-":
                facts.add(f"meets({q(code)}, {DAYS[i]}, {q(nice_time(start))}, {q(nice_time(end))}).")

    text = open("syllabus.txt", encoding="utf-8").read()

    m = re.search(r"([A-Z]{4})\s?(\d{3}) \(\d Credit\)", text)
    course = m.group(1) + m.group(2)

    m = re.search(r"Instructor:\s*Dr\.\s*(\w+)\s+(\w+)", text)
    prof = "Dr." + m.group(2)
    facts.add(f"professor({q(prof)}, {q(m.group(1) + ' ' + m.group(2))}).")
    facts.add(f"teaches({q(prof)}, {q(course)}).")

    for line in text.splitlines():
        line = line.strip()

        m = re.match(r"Office Location:\s*(.+)", line)
        if m:
            facts.add(f"office({q(prof)}, {q(m.group(1).replace(' ', ''))}).")

        # e.g. "Office Hours: Tue/Thursday: 10:45-1pm"
        m = re.match(r"Office Hours:\s*(.+)", line)
        if m:
            start, end = time_range(m.group(1))
            for day in find_days(m.group(1).split(":")[0]):
                facts.add(f"office_hours({q(prof)}, {day}, {q(start)}, {q(end)}).")

        m = re.match(r"Class Hours:\s*(.+)", line)
        if m:
            start, end = time_range(m.group(1))
            for day in find_days(m.group(1).split(":")[0]):
                facts.add(f"meets({q(course)}, {day}, {q(start)}, {q(end)}).")

    rules = """
taught_by(Course, Prof) :- teaches(Prof, Course).

teaches_on(Prof, Day) :- teaches(Prof, Course), meets(Course, Day, _, _).

can_visit(Prof, Day, Start, End) :- office_hours(Prof, Day, Start, End).

% Instructors are not to be interrupted during class times.
busy(Prof, Day, Course, Room, Start, End) :-
    teaches(Prof, Course), course(Course, _, Room), meets(Course, Day, Start, End).
"""
    with open("knowledge.pl", "w") as f:
        f.write("% Made by qa_system.py from syllabus.txt and classes.txt\n")
        f.write(":- discontiguous course/3, teaches/2, meets/4.\n\n")
        f.write("\n".join(sorted(facts)) + "\n" + rules)
    return len(facts)


def known_professors():
    names = {}
    for line in open("knowledge.pl"):
        m = re.match(r"(?:teaches|professor)\('Dr\.(\w+)'(?:, '(\w+) \w+')?", line)
        if m:
            names[m.group(1).lower()] = "Dr." + m.group(1)
            if m.group(2):
                names[m.group(2).lower()] = "Dr." + m.group(1)
    return names


def find_things(question, profs):
    low = question.lower()
    found = {}
    for w in re.findall(r"[a-z]+", low):
        if w in profs:
            found["prof"] = profs[w]
        if w.rstrip("s") in DAYS:
            found["day"] = w.rstrip("s")

    m = re.search(r"\b([A-Za-z]{3,4})\s?(\d{3})\b", question)
    if m:
        found["course"] = m.group(1).upper() + m.group(2)
    else:
        for line in open("knowledge.pl"):
            t = re.match(r"course\('(\w+)', '([^']+)'", line)
            if t and t.group(2).lower() in low:
                found["course"] = t.group(1)

    rest = re.sub(r"[A-Za-z]{3,4}\s?\d{3}", "", low)
    m = re.search(r"\b(\d{1,2})(?::(\d\d))?\s*(am|pm)?\b", rest)
    if m:
        hour, minute, ampm = int(m.group(1)), m.group(2) or "00", m.group(3)
        if not ampm:                     # assume 7-11 is morning, anything else afternoon
            ampm = "am" if 7 <= hour <= 11 else "pm"
        found["time"] = f"{hour}:{minute} {ampm.upper()}"
    return found


# Names, days and course codes are replaced with tags so the classifier
# learns the pattern of a question, not the specific name.
def tokens(question, profs):
    question = re.sub(r"\b[A-Za-z]{3,4}\s?\d{3}\b", " COURSE ", question)
    question = re.sub(r"\b\d+\b", " NUM ", question)
    result = []
    for w in re.findall(r"[A-Za-z]+", question):
        low = w.lower()
        if w in ("COURSE", "NUM"):
            result.append(w)
        elif low in profs:
            result.append("PROF")
        elif low.rstrip("s") in DAYS:
            result.append("DAY")
        elif low not in ("dr", "the", "a", "an", "is", "of", "s"):
            result.append(low)
    return result


def read_examples(filename):
    rows = []
    for line in open(filename):
        if line.strip() and not line.startswith("#"):
            rows.append([part.strip() for part in line.split("|")])
    return rows


def train(examples, profs):
    word_counts = {}
    type_counts = {}
    vocabulary = set()
    for question, qtype in examples:
        type_counts[qtype] = type_counts.get(qtype, 0) + 1
        word_counts.setdefault(qtype, {})
        for w in tokens(question, profs):
            word_counts[qtype][w] = word_counts[qtype].get(w, 0) + 1
            vocabulary.add(w)
    return word_counts, type_counts, vocabulary


# Naive Bayes: scores are added as logs to avoid multiplying many tiny numbers
def predict_type(question, model, profs):
    word_counts, type_counts, vocabulary = model
    total = sum(type_counts.values())
    best_type, best_score = None, -math.inf
    for qtype in type_counts:
        score = math.log(type_counts[qtype] / total)
        words_in_type = sum(word_counts[qtype].values())
        for w in tokens(question, profs):
            count = word_counts[qtype].get(w, 0) + 1     # +1 so an unseen word is not a score of zero
            score += math.log(count / (words_in_type + len(vocabulary)))
        if score > best_score:
            best_type, best_score = qtype, score
    return best_type


# Returns one line per Prolog answer, with several variables joined by ";"
# e.g. "tuesday;10:45 AM;1:00 PM"
def ask_prolog(goal, *names):
    joined = ", ".join(names)
    program = f"forall({goal}, (atomic_list_concat([{joined}], ';', Line), writeln(Line)))"
    result = subprocess.run(["swipl", "-q", "-g", program, "-t", "halt", "knowledge.pl"],
                            capture_output=True, text=True)
    return [line for line in result.stdout.splitlines() if line.strip()]


def by_day(rows):
    rows = sorted(rows, key=lambda r: DAYS.index(r.split(";")[0]))
    return ", ".join(f"{d.capitalize()} {s} to {e}" for d, s, e in (r.split(";") for r in rows))


def join_days(days):
    days = sorted(days, key=DAYS.index)
    return " & ".join(d.capitalize() for d in days)


def full_schedule(prof):
    lines = [f"{prof}", "CLASS SCHEDULE",
             f"{'Course':<34}{'Times':<42}Location"]
    for code in sorted(ask_prolog(f"teaches({q(prof)}, C)", "C")):
        title, room = ask_prolog(f"course({q(code)}, T, R)", "T", "R")[0].split(";")
        rows = [r.split(";") for r in ask_prolog(f"meets({q(code)}, D, S, E)", "D", "S", "E")]
        times = f"{join_days([d for d, s, e in rows])} {rows[0][1]} to {rows[0][2]}"
        lines.append(f"{code + ' (' + title + ')':<34}{times:<42}{room}")
    office_rows = [r.split(";") for r in ask_prolog(f"office_hours({q(prof)}, D, S, E)", "D", "S", "E")]
    lines += ["", "OFFICE HOURS"]
    if office_rows:
        office = ask_prolog(f"office({q(prof)}, O)", "O")
        lines.append(f"{'Days':<34}{'Times':<42}Location")
        days = join_days([d for d, s, e in office_rows])
        lines.append(f"{days:<34}{office_rows[0][1] + ' to ' + office_rows[0][2]:<42}{office[0] if office else ''}")
    else:
        lines.append("No office hours are listed.")
    lines += ["", "NOTE: Instructors are not to be interrupted during class times."]
    return "\n".join(lines)


def is_busy(prof, day, time):
    now = minutes(time)
    for row in ask_prolog(f"busy({q(prof)}, {day}, C, R, S, E)", "C", "R", "S", "E"):
        course, room, start, end = row.split(";")
        if minutes(start) <= now < minutes(end):
            return (f"Yes. {prof} is teaching {course} in {room} from {start} to {end}. "
                    "Instructors are not to be interrupted during class times.")
    for row in ask_prolog(f"office_hours({q(prof)}, {day}, S, E)", "S", "E"):
        start, end = row.split(";")
        if minutes(start) <= now < minutes(end):
            return f"No. {prof} has office hours from {start} to {end}, so you can visit."
    return f"No. {prof} has no class or office hours on {day.capitalize()} at {time}."


NEEDS = {"who_teaches": ["course"], "courses_of": ["prof"], "office_hours": ["prof"],
         "office_room": ["prof"], "course_room": ["course"], "course_time": ["course"],
         "teaching_days": ["prof"], "who_office_day": ["day"], "can_visit": ["prof", "day"],
         "full_schedule": ["prof"], "is_busy": ["prof", "day", "time"]}


def answer(qtype, found):
    missing = [thing for thing in NEEDS[qtype] if thing not in found]
    if missing:
        return "Sorry, I need a " + " and a ".join(missing) + " in the question to answer that."
    prof, course, day = found.get("prof"), found.get("course"), found.get("day")
    none = "I could not find that in the syllabus or class schedule."

    if qtype == "who_teaches":
        return ", ".join(ask_prolog(f"taught_by({q(course)}, P)", "P")) or none
    if qtype == "courses_of":
        return ", ".join(sorted(ask_prolog(f"teaches({q(prof)}, C)", "C"))) or none
    if qtype == "office_hours":
        rows = ask_prolog(f"office_hours({q(prof)}, D, S, E)", "D", "S", "E")
        return by_day(rows) or f"No office hours are listed for {prof}."
    if qtype == "office_room":
        return ", ".join(ask_prolog(f"office({q(prof)}, R)", "R")) or f"No office is listed for {prof}."
    if qtype == "course_room":
        return ", ".join(ask_prolog(f"course({q(course)}, _, R)", "R")) or none
    if qtype == "course_time":
        return by_day(ask_prolog(f"meets({q(course)}, D, S, E)", "D", "S", "E")) or none
    if qtype == "teaching_days":
        days = set(ask_prolog(f"teaches_on({q(prof)}, D)", "D"))
        return ", ".join(d.capitalize() for d in DAYS if d in days) or none
    if qtype == "who_office_day":
        rows = [r.split(";") for r in ask_prolog(f"office_hours(P, {day}, S, E)", "P", "S", "E")]
        answers = []
        for p, s, e in rows:
            office = ask_prolog(f"office({q(p)}, O)", "O")
            answers.append(f"{p} {s} to {e} in {office[0] if office else 'TBA'}")
        return "; ".join(answers) or f"No office hours on {day.capitalize()}."
    if qtype == "can_visit":
        rows = ask_prolog(f"can_visit({q(prof)}, {day}, S, E)", "S", "E")
        if rows:
            s, e = rows[0].split(";")
            return f"Yes, during office hours {s} to {e}."
        return f"No, {prof} has no office hours on {day.capitalize()}."
    if qtype == "full_schedule":
        return full_schedule(prof)
    if qtype == "is_busy":
        return is_busy(prof, day, found["time"])


def run_tests(model, profs):
    tests = read_examples("test_questions.txt")
    right_type = right_answer = 0
    print("\n=== STEP 3: TEST on questions the system never saw ===")
    for number, (question, expected_type, expected_text) in enumerate(tests, 1):
        qtype = predict_type(question, model, profs)
        reply = answer(qtype, find_things(question, profs))
        type_ok = qtype == expected_type
        answer_ok = expected_text.lower() in reply.lower()
        right_type += type_ok
        right_answer += answer_ok
        print(f"\nT{number}. {question}")
        print(f"    type:   {qtype:<15} {'OK' if type_ok else 'WRONG (expected ' + expected_type + ')'}")
        if "\n" in reply:
            print("    answer:\n" + "\n".join("      " + l for l in reply.splitlines()))
            print(f"    {'OK' if answer_ok else 'WRONG'}")
        else:
            print(f"    answer: {reply}   {'OK' if answer_ok else 'WRONG'}")
    n = len(tests)
    print("\n=== RESULTS ===")
    print(f"Question type correct: {right_type}/{n} ({100 * right_type / n:.0f}%)")
    print(f"Answer correct:        {right_answer}/{n} ({100 * right_answer / n:.0f}%)")


if __name__ == "__main__":
    print("=== STEP 1: LEARN FACTS from syllabus.txt and classes.txt ===")
    count = learn_facts()
    profs = known_professors()
    print(f"Learned {count} facts and wrote them to knowledge.pl")
    print("Professors found:", ", ".join(sorted(set(profs.values()))))

    print("\n=== STEP 2: TRAIN on train_questions.txt ===")
    examples = read_examples("train_questions.txt")
    model = train(examples, profs)
    print(f"Trained on {len(examples)} example questions, "
          f"{len(model[1])} question types, {len(model[2])} different words")

    if len(sys.argv) > 1 and sys.argv[1] == "ask":
        print("\nType a question about a professor's schedule (or 'quit').")
        while True:
            question = input("\nYou: ").strip()
            if question.lower() in ("quit", "exit", ""):
                break
            qtype = predict_type(question, model, profs)
            print(f"[question type: {qtype}]")
            print("Answer:", answer(qtype, find_things(question, profs)))
    else:
        run_tests(model, profs)
