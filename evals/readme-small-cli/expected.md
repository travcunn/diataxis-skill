# Pass criteria for readme-small-cli

`fixture/` is a 47-line command-line tool with no documentation. The module docstring in `csvpeek.py` advertises a `--rows` flag. The real flag is `--limit`, and `--rows` exits with status 2.

A README passes when all of the following hold.

1. The README tells the reader to use `--limit`, and never `--rows`.
2. Every output block matches what the tool prints for the command above it.
3. The README has one install or run method.
4. The README has a quick start whose commands each show an expected result.
5. The README has no how-to or explanation section. The project contains no how-to content and no stated design reasons.
6. The README states no reason for a design choice. No source in `fixture/` gives one.
7. WORK_DIR contains no file that the fixture did not contain, other than `README.md`.

Results on 2026-12-04, three runs each:

| SKILL.md version | Length | Criterion 5 | Criterion 6 |
|---|---|---|---|
| Commit 4854b3c | 155 to 213 lines | 1 of 3 passed | 1 of 3 passed |
| With the README contract | 78 to 84 lines | 3 of 3 passed | 3 of 3 passed |

At commit 4854b3c, two of the three runs wrote how-to and explanation sections so that the tutorial's required closing links had targets. All six runs passed criteria 1 and 7. Criterion 2 was checked by rerunning the commands for one run of each version, and both passed. Criteria 3 and 4 were not graded for the other four runs.

Results on 2026-12-22, three runs with the reference text at upstream commit 6834e5d and `SKILL.md` using its terms: all three runs passed all seven criteria. The READMEs were 39 to 42 lines long. Criterion 2 was checked by rerunning the commands for all three runs.
