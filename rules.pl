% GradPath rules. app.py adds the facts.

% University rules
uni_problem(U, 'Your degree is not in its accepted list') :- uni(U), degree(D), \+ accepts(U, D).
uni_problem(U, 'It does not cover your chosen fields') :- uni(U), \+ (interest(F), teaches(U, F)).
uni_problem(U, 'Your CGPA is below its minimum') :- min_cgpa(U, M), uni(U), cgpa(G), G < M.

% Scholarship rules
sch_problem(S, 'Your CGPA is below its minimum') :- sch(S, _), min_cgpa(S, M), cgpa(G), G < M.
sch_problem(S, 'Your percentage is below its minimum') :- min_percent(S, M), percent(P), P < M.
sch_problem(S, 'You are over the age limit') :- max_age(S, M), M > 0, age(A), A > M.
sch_problem(S, 'It does not give full funding') :- need(full), sch(S, partial).

report :-
    forall(uni(U), (uni_problem(U, _) -> forall(uni_problem(U, R), format("no|~w|~w~n", [U, R]))
                                      ; format("ok|~w|~n", [U]))),
    forall(sch(S, _), (sch_problem(S, _) -> forall(sch_problem(S, R), format("no|~w|~w~n", [S, R]))
                                         ; format("ok|~w|~n", [S]))).
