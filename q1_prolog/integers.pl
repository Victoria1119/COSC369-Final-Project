% integers.pl - COSC 369 Final, Question 1 (Prolog)
% Classifies integers as prime, prime power, semiprime, sphenic and square-free
% using facts about their prime factorisation and rules based on two counts:
% how many different primes a number has, and how many primes in total.
%
% Run:  swipl integers.pl
%       ?- show_table.
%       ?- classify(49, Group).
%       ?- members_of(sphenic, Numbers).

% factor(Number, Prime, Times): Prime appears Times times in Number
factor(7, 7, 1).
factor(12, 2, 2).  factor(12, 3, 1).
factor(15, 3, 1).  factor(15, 5, 1).
factor(16, 2, 4).
factor(27, 3, 3).
factor(30, 2, 1).  factor(30, 3, 1).  factor(30, 5, 1).
factor(36, 2, 2).  factor(36, 3, 2).
factor(42, 2, 1).  factor(42, 3, 1).  factor(42, 7, 1).
factor(49, 7, 2).
factor(60, 2, 2).  factor(60, 3, 1).  factor(60, 5, 1).
factor(66, 2, 1).  factor(66, 3, 1).  factor(66, 11, 1).
factor(70, 2, 1).  factor(70, 5, 1).  factor(70, 7, 1).
factor(77, 7, 1).  factor(77, 11, 1).
factor(105, 3, 1). factor(105, 5, 1). factor(105, 7, 1).
factor(121, 11, 2).

test_numbers([7, 12, 15, 16, 27, 30, 36, 42, 49, 60, 66, 70, 77, 105, 121]).

different_primes(N, Count) :-
    findall(P, factor(N, P, _), Primes),
    length(Primes, Count).

% counts repeats: 12 = 2x2x3 gives 3
all_primes(N, Count) :-
    findall(Times, factor(N, _, Times), TimesList),
    sum_list(TimesList, Count).

prime(N) :-
    different_primes(N, 1),
    all_primes(N, 1).

prime_power(N) :-
    different_primes(N, 1).

semiprime(N) :-
    all_primes(N, 2).

sphenic(N) :-
    different_primes(N, 3),
    all_primes(N, 3).

% no prime repeats, so both counts are the same
square_free(N) :-
    different_primes(N, Count),
    all_primes(N, Count).

classify(N, prime)       :- prime(N).
classify(N, prime_power) :- prime_power(N).
classify(N, semiprime)   :- semiprime(N).
classify(N, sphenic)     :- sphenic(N).
classify(N, square_free) :- square_free(N).

all_groups(N, Groups) :-
    findall(G, classify(N, G), Groups).

members_of(Group, Numbers) :-
    test_numbers(All),
    findall(N, (member(N, All), classify(N, Group)), Numbers).

show_table :-
    test_numbers(Numbers),
    forall(member(N, Numbers), show_one(N)).

show_one(N) :-
    all_groups(N, Groups),
    write(N), write('  ->  '), write(Groups), nl.
