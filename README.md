# GEO measurement spec

A plain set of rules for measuring how stable AI answers are, so GEO studies and trackers can be compared. With a small reference implementation in Python.

## Why this exists

AI answers change even when nothing changes. Ask ChatGPT the same question today and tomorrow and the brand list will differ. Most GEO reports skip this, so normal drift gets reported as a win or a loss. This spec fixes the baseline first.

## What to capture per answer

1. **Brands named**, in order of first mention
2. **Cited sources**, reduced to the registrable domain (`blog.example.co.uk` becomes `example.co.uk`)
3. The model, the date and the exact prompt

Report brands and sources separately. They behave differently: in the [prompt stability study](https://github.com/vishnu-adithya/geo-prompt-stability-study) the same rewrite moved cited sources 2 to 3 times more than brands.

## The metrics

| Metric | What it answers | Range |
|---|---|---|
| **Jaccard** | How much do two sets of brands (or domains) overlap? | 0 (none) to 1 (same) |
| **RBO@5** | How similar are the top 5 rankings, weighting first place most? | 0 to 1 |
| **Noise floor** | How much does the answer change when only the day changes? | Jaccard, same prompt, different days |
| **Within / between ratio** | Do variants of the same buyer need agree more than different needs do? | ratio |

## The rules

1. **Measure the noise floor first.** Same prompt, same model, at least 7 days. Use all day pairs, and report the adjacent-day value too.
2. **Compare like with like.** Base prompt vs variant on the same model and the same day, then average across days. Never compare two models, or two days, and call it a prompt effect.
3. **An effect counts only below the floor.** Call it real when similarity sits clearly below the noise floor (this spec uses 0.10 or more), marginal when it is just below, and noise otherwise.
4. **Report the spread.** Give the standard deviation across days next to every average.
5. **Say how empty answers count.** Two answers with no brands have no overlap to measure: leave them out, and report how many you left out.
6. **Segment by industry.** Pooled numbers hide market structure. In a consolidated market the same few players appear for every need; in a siloed one, different needs share no brands at all.
7. **Position is not the same signal on every engine.** Some engines give a source position, others only an order of appearance in the text. Do not mix them in one RBO.

## Reference numbers

From the prompt stability study (24,320 answers, 4 models, 32 days):

| Measure | Value |
|---|---|
| Brand noise floor, all day pairs | 0.438 |
| Brand noise floor, adjacent days | 0.478 |
| Source (domain) noise floor | 0.190 |
| Noise floor by model | GPT-5 without search 0.63, Google AI Mode 0.41, Copilot 0.39, ChatGPT with search 0.33 |

## Reference implementation

`metrics.py`: `jaccard`, `rbo`, `noise_floor`, `variant_similarity`, `verdict`, `within_between`. Python 3 standard library only.

```python
from metrics import noise_floor, variant_similarity, verdict

floor = noise_floor({"2026-05-15": {"A", "B", "C"}, "2026-05-16": {"A", "B", "D"}})
sim = variant_similarity(base_by_day, variant_by_day)
print(verdict(sim, floor))   # real, marginal or noise
```

Run the tests: `python3 -m unittest test_metrics`

## Licence

Spec text: CC BY 4.0. Code: MIT.

---

Built by **Vishnu Adithya**, GEO and AI search researcher. More research and case studies: [vishnu-adithya.vercel.app](https://vishnu-adithya.vercel.app)
