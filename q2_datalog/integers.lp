% integers.lp - COSC 369 Final, Question 2 (Datalog)
% Classifies the same integers as Question 1. Datalog has no lists or counting,
% so each group is described by comparing factor facts with each other.
%
% Run:  ~/dlenv/bin/python -m clingo integers.lp

% factor(Number, Prime, Times): Prime appears Times times in Number
factor(7,7,1).
factor(12,2,2).  factor(12,3,1).
factor(15,3,1).  factor(15,5,1).
factor(16,2,4).
factor(27,3,3).
factor(30,2,1).  factor(30,3,1).  factor(30,5,1).
factor(36,2,2).  factor(36,3,2).
factor(42,2,1).  factor(42,3,1).  factor(42,7,1).
factor(49,7,2).
factor(60,2,2).  factor(60,3,1).  factor(60,5,1).
factor(66,2,1).  factor(66,3,1).  factor(66,11,1).
factor(70,2,1).  factor(70,5,1).  factor(70,7,1).
factor(77,7,1).  factor(77,11,1).
factor(105,3,1). factor(105,5,1). factor(105,7,1).
factor(121,11,2).

number(N) :- factor(N,_,_).

repeated_prime(N) :- factor(N,_,Times), Times > 1.

% P < Q makes sure the primes are different (and each pair is counted once)
at_least_2_primes(N) :- factor(N,P,_), factor(N,Q,_), P < Q.
at_least_3_primes(N) :- factor(N,P,_), factor(N,Q,_), factor(N,R,_),
                        P < Q, Q < R.
at_least_4_primes(N) :- factor(N,P,_), factor(N,Q,_), factor(N,R,_), factor(N,S,_),
                        P < Q, Q < R, R < S.

square_free(N) :- number(N), not repeated_prime(N).

prime(N) :- factor(N,_,1), not at_least_2_primes(N).

prime_power(N) :- number(N), not at_least_2_primes(N).

% two different primes (15 = 3x5) or one prime squared (49 = 7x7)
semiprime(N) :- at_least_2_primes(N), not at_least_3_primes(N), square_free(N).
semiprime(N) :- factor(N,_,2), not at_least_2_primes(N).

sphenic(N) :- at_least_3_primes(N), not at_least_4_primes(N), square_free(N).

no_group(N) :- number(N), not prime(N), not prime_power(N),
               not semiprime(N), not sphenic(N), not square_free(N).

#show prime/1.
#show prime_power/1.
#show semiprime/1.
#show sphenic/1.
#show square_free/1.
#show no_group/1.
