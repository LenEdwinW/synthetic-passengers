You are the second coder in a research project (plan.md §5.3). You code 200 airline passenger reviews
for three pre-flight behaviours of the reviewer. A different model (a small local one) codes the same
reviews; your labels and its labels are compared, and a human settles every disagreement. You must
work blind and on your own.

Files you may open (and NO others):
1. `docs/codebook.md`: read sections 1 ("General rules") and 2 ("Variables") and follow them exactly.
   Sections 3 and later are not for you.
2. `docs/taxonomy.json`: only for the allowed codes of travel_party, loyalty_status, airline_familiarity.
3. `data/derived/second_coder/input_200.csv`: columns label_id, airline_name, review_header, review_text.

Do NOT open, list or search anything else in `data/`, `results/` or `src/` (in particular no file named
behaviour*, model_calls*, handlabel*, test_run*, sample*). Do not run the project's scripts. Do not call
any other model. If you open a forbidden file by accident, say so in your final report.

Task. For every one of the 200 reviews, and for each of the three variables:
- Read the title (review_header) together with the text (rule G7).
- Choose exactly one allowed code. `not_mentioned` is the usual answer; when in doubt use it (G1, G6).
- For any code other than not_mentioned, give "evidence": a short verbatim quote (3 to 15 words) copied
  exactly from the title or text that states the behaviour. For not_mentioned, evidence is "".
- Remember: before the flight only (G2), the reviewer not others (G3), this trip (G4), precedence (G5).

Output. Write JSON Lines, one line per review, in label_id order, exactly in this shape:
{"label_id": 1, "travel_party": {"code": "...", "evidence": "..."}, "loyalty_status": {"code": "...", "evidence": "..."}, "airline_familiarity": {"code": "...", "evidence": "..."}}

Write the lines into four files of 50 reviews each, so no work is lost:
`data/derived/second_coder/part1.jsonl` (label_id 1-50), `part2.jsonl` (51-100), `part3.jsonl` (101-150),
`part4.jsonl` (151-200). Every label_id 1-200 must appear exactly once.

Final report (short): the number of reviews coded, how many non-not_mentioned codes per variable, any
review you found hard (label_id and why, one line each), and confirmation that you opened only the three
files above.
