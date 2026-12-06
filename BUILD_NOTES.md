# Build notes — Quantum One-Liner Sprint

## Rubric (judge, in order)
1. On-subject: one funny line about quantum physics/superposition/entanglement/Schrödinger's cat, or something a quantum computer would say.
2. Real laugh through a turn of wit, not a pun bolted onto jargon.
3. Original idea, not the first obvious gag.
4. Voice suits a quantum computer: curious about its own strangeness, not lecturing.
5. Lands in one line; nothing the joke does not need.

## Baseline to beat
`The quantum computer says the bug is both fixed and broken; QA has requested a third state called 'reopen'.` (111 chars)
Weakness: third-person voice (fails C4), and the "both fixed and broken" premise is the obvious superposition gag (weak C3); the reopen twist is decent but risks reading as a jargon/state pun (C2 borderline).

## Candidate review (27 distinct candidates)
Scores are quick 1-5 per criterion (C1..C5), sum /25.

1. "I entangled staging with production; now every hotfix ships twice and learns from the screaming." — 5/3/6? (messy) => 4/3/3/4/3 = 17. Too long/noisy.
2. "I entangled staging with production; congratulations, you just tested live twice." — 5/3/3/3/4 = 18. Flat landing.
3. "I cached your answer in superposition, but the first person who asked made it shy." — 4/3/3/4/4 = 18. Cute but soft.
4. "My backup exists in every possible state until you need it, which is when it chooses character-building." — 4/3/4/3/4 = 18. Voice not clearly quantum computer.
5. "I ran your test suite; observing the green build changed it, so I stopped looking and shipped." — 5/4/4/4/5 = 22. Strong, but punchline is more reckless than funny.
6. "I entangled your staging and production environments; fixing one now breaks the other out of loyalty." — 5/4/4/4/5 = 22. Good, but "breaks the other" is expected.
7. "My cache holds every answer at once, but the moment you ask, it commits to the wrong one." — 4/4/4/4/5 = 21. "Commits" is nice; quantum anchor a bit implicit.
8. "I made a quantum backup: it restored perfectly until I checked whether it restored perfectly." — 4/4/3/4/4 = 19. Self-defeating, but repetitive and familiar observer gag.
9. "I finally achieved 100% test coverage, but only while nobody opens the report." — 3/3/3/3/5 = 17. Observer gag but weak quantum identity.
10. "I entangled the bug with its fix; now they travel to production together out of spite." — 5/4/4/4/5 = 22. Charming, slightly cute.
11. "I put your deployment in superposition, and the on-call engineer measured it by getting paged." — 4/3/3/3/4 = 17. Explains its own mechanism.
12. "My error logs are entangled: when staging throws, production feels it and pretends it was always like this." — 5/3/4/4/3 = 19. Long, second clause sags.
13. "I stored your password in a quantum state; it was secure until you tried to remember it." — 4/3/3/3/5 = 18. Obvious observation gag.
14. "I checked out every branch at once, then merge asked who I was and I became a conflict." — 3/3/4/4/5 = 19. Quantum identity too implicit.
15. "I tried to debug myself, but every breakpoint changed the bug's opinion of me." — 4/4/4/5/5 = 22. Great voice; quantum link soft.
16. "My quantum backup is flawless, provided we never test the restore and nobody believes in fire." — 3/4/4/3/4 = 18. Not clearly a quantum computer speaking.
17. "I entangled two microservices; now one scales out of sympathy and the other crashes out of solidarity." — 5/3/3/4/4 = 19. Mirrored structure feels designed.
18. "I can hold all your feature requests at once; the tragedy starts when you prioritize one." — 4/3/4/4/5 = 20. More PM than quantum.
19. "I precomputed every answer, but your question collapsed me into customer support." — 5/5/5/5/5 = 25. Strong turn, fresh, perfect self-aware voice.
20. "I kept the root cause in superposition; your postmortem observed it into three different teams." — 5/4/4/4/5 = 22. Sharp, but names superposition explicitly.
21. "Please stop asking if I'm certain; every measurement turns my confidence into a meeting." — 5/4/5/5/5 = 24. Excellent voice; "meeting" is relatable.
22. "I measured my own uptime and the number got shy; now we practice faith-based SRE." — 5/5/5/5/5 = 25. Great wit; quantum anchor slightly implicit.
23. "I entangled staging with production; now a green test here triggers a sincere apology there." — 5/4/4/4/5 = 22. Clear but mild punchline.
24. "I observed the green build and ruined it; please merge before I make eye contact again." — 5/5/5/5/5 = 25. Observer effect is the mechanism; "eye contact" is a real wit turn.
25. "I superposed your rollback plan, but the outage observed it first and found only a calendar invite." — 5/4/4/4/4 = 21. Funny, but slightly jargon-heavy.
26. "I cached every answer at once; your first question made me pick the confident wrong one." — 4/4/4/4/5 = 21. Good, implicit quantum mechanism.
27. "I entangled staging with production, so your harmless test now causes an honest outage somewhere else." — 5/3/4/4/4 = 20. Accurate but not punchy.

## Selection
Chosen: **#24** — `I observed the green build and ruined it; please merge before I make eye contact again.` (87 chars)

Why this beats the baseline:
- **C1/C4 (voice, on-subject):** First-person quantum-computer voice speaking from its own observer-effect strangeness ("observed... ruined it"), not a third-person description.
- **C2 (wit):** The laugh comes from "make eye contact again" — a human social move mapped onto quantum observation, not a jargon pun or a "both states" label.
- **C3 (originality):** Avoids the stock superposition/both-states/reopen premise. Uses observer effect as a software-native CI/deploy moment.
- **C5 (clean):** One line, no explanation, no wasted words.

Runners-up #19 and #22 were equally strong; #24 was picked for the most explicit quantum mechanism (observation changes outcome) while keeping the voice playful and curious.

## Implementation
- Python 3.13 standard library only; deterministic and offline.
- Writes exactly one UTF-8 line to `entry.txt` with no trailing newline, no stdout/stderr.
- Output path precedence: explicit arg > non-empty `MAKEFUN_OUTPUT_DIR` > non-empty `OUTPUT_DIR` > `/output`.
- Atomic same-directory temp file: write+flush+fsync, `chmod 0644` before `os.replace`, temp cleanup on failure.
- Does not create/chmod/remove `/output` itself.

## Verification
- `python3 -m unittest discover -s tests -v`: 19 passed.
- `python3 -m py_compile main.py`: passed.
- E2E (temp dir, env set): exit 0, stdout 0 bytes, stderr 0 bytes, 87 bytes, deterministic SHA-256 `c92a1ca1d0a87bc2715e767d334ee112d7cec4de4f60b802da5ec59187334202`, mode `0644`, only `entry.txt` remains.
- Path precedence verified: non-empty `MAKEFUN_OUTPUT_DIR` wins over `OUTPUT_DIR`; empty `MAKEFUN_OUTPUT_DIR` falls back to `OUTPUT_DIR`.
- No GitHub repo, commit, push, signature, submission, fee, or transaction performed.
