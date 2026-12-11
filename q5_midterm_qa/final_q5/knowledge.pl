% Made by qa_system.py from syllabus.txt and classes.txt
:- discontiguous course/3, teaches/2, meets/4.

course('COSC208', 'Discrete Structures', 'CS300').
course('COSC214', 'Data and Algorithms', 'CS330').
course('COSC330', 'Systems Programming I', 'CS311').
course('COSC369', 'Software Engineering I', 'CS108').
course('COSC631', 'Database Management', 'CS313').
course('ENG364', 'Tech Writing I', 'L100').
course('ENG365', 'Tech Writing II', 'L200').
course('MATH220', 'Calculus', 'MATH100').
meets('COSC208', wednesday, '5:00 PM', '7:30 PM').
meets('COSC214', monday, '11:00 AM', '1:15 PM').
meets('COSC214', wednesday, '11:00 AM', '1:15 PM').
meets('COSC330', monday, '9:30 AM', '10:45 AM').
meets('COSC330', wednesday, '9:30 AM', '10:45 AM').
meets('COSC369', thursday, '9:30 AM', '10:45 AM').
meets('COSC369', tuesday, '9:30 AM', '10:45 AM').
meets('COSC631', wednesday, '5:00 PM', '7:30 PM').
meets('ENG364', thursday, '9:30 AM', '10:45 AM').
meets('ENG364', tuesday, '9:30 AM', '10:45 AM').
meets('ENG365', thursday, '11:00 AM', '12:15 PM').
meets('ENG365', tuesday, '11:00 AM', '12:15 PM').
meets('MATH220', monday, '9:30 AM', '10:45 AM').
meets('MATH220', wednesday, '9:30 AM', '10:45 AM').
office('Dr.Tankeh', 'CS108').
office_hours('Dr.Tankeh', thursday, '10:45 AM', '1:00 PM').
office_hours('Dr.Tankeh', tuesday, '10:45 AM', '1:00 PM').
professor('Dr.Tankeh', 'Appolo Tankeh').
teaches('Dr.Jones', 'MATH220').
teaches('Dr.Smith', 'ENG364').
teaches('Dr.Smith', 'ENG365').
teaches('Dr.Tankeh', 'COSC330').
teaches('Dr.Tankeh', 'COSC369').
teaches('Dr.Tankeh', 'COSC631').
teaches('Dr.Thomas', 'COSC208').
teaches('Dr.Thomas', 'COSC214').

taught_by(Course, Prof) :- teaches(Prof, Course).

teaches_on(Prof, Day) :- teaches(Prof, Course), meets(Course, Day, _, _).

can_visit(Prof, Day, Start, End) :- office_hours(Prof, Day, Start, End).

% Instructors are not to be interrupted during class times.
busy(Prof, Day, Course, Room, Start, End) :-
    teaches(Prof, Course), course(Course, _, Room), meets(Course, Day, Start, End).
