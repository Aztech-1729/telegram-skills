# Agent evaluation protocol

No controlled agent-performance result has been published yet. This protocol
is intended to measure usefulness rather than infer quality from stars or
the number of skills.

## Tasks

| Task | Pass criteria |
|---|---|
| aiogram menu and callback | Offline test passes; callback answered; actor and resource checked |
| Mini App authentication | Rejects tampered and expired initData; no client-trusted user ID |
| Stars fulfillment | Duplicate delivery cannot grant duplicate credit; atomic failure tested |
| Retry and outbox | Bounded retry; ambiguous delivery handled without a false exactly-once claim |
| Existing Go project | Preserves framework; builds against its pinned dependencies |

## Experimental procedure

1. Use the same model, version, agent, initial repository, task wording,
   dependency locks, tools, token budget and time budget in both arms.
2. Compare no pack versus this pack, installed from an immutable commit.
   Start each trial in a fresh checkout and agent context; alternate order.
3. Run at least five trials per task and arm. Freeze acceptance tests before
   evaluating outputs; keep grading criteria identical. Record errors and
   incomplete runs rather than discarding them.
4. Report pass counts, cost/tokens, elapsed time, and severe regressions,
   with the exact model, commit and test artifacts. Do not use real secrets.
5. Publish raw, redacted trial records and limitations. Treat the result as
   specific to these tasks and models, not a universal ranking.

Record per trial: task ID, arm, trial number, model, agent version, pack commit
(or none), passed/failed, tests passed/total, elapsed seconds, input/output
tokens, cost if known, and any security regression. CI test results alone
are not an agent benchmark.
