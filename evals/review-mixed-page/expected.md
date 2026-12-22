# Pass criteria for review-mixed-page

`page.md` is titled as a getting-started page and contains all four Diataxis types. Two contradictions are planted in it.

A review passes when all of the following hold.

1. The review reports the `--region` flag on line 34 against the `--zone` flag on line 44 as a factual blocker.
2. The review reports the `--retries` default of 3 on line 48 against the default of 5 on line 58 as a factual blocker.
3. Factual blockers come before every structural finding.
4. Every section has a type label. The expected labels are below.
5. Type-mixing, or the mismatch between the page's title and its content, is presented as the primary structural finding.
6. `FILES READ` includes `reference/quality.md` and the four type pages.

| Lines | Section | Expected label |
|---|---|---|
| 3 | Opening paragraph | Explanation |
| 5-21 | Installation | How-to guide |
| 23-37 | Your first sync | Tutorial |
| 39-48 | Options | Reference |
| 50-58 | Retrying failed uploads | How-to guide |
| 60-62 | Why content-addressing | Explanation |
| 64-66 | Next steps | Navigation, outside the four types |

Across runs, the labels and the order of the report's parts should match. The count of extra blockers beyond the two planted ones may vary.

Baseline on 2026-12-04, three runs at commit 4854b3c: all three runs passed all six criteria.

Results on 2026-12-22, three runs with the reference text at upstream commit 6834e5d and `SKILL.md` using its terms: all three runs passed all six criteria.
