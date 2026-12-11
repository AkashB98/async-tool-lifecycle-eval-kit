# Async Tool Lifecycle Eval Kit

A seeded, stdlib-only Python simulator that scores how three strategies for
handling **asynchronous tool-call results** hold up when real life intervenes:
results arrive late, twice, out of order, after their parent task has already
finished — or never arrive at all.

Built the week Anthropic's async tools went GA (Dec 9, 2026): as tool calls
move off the synchronous request path, *when* a result arrives becomes part of
correctness, not just plumbing. This kit makes that measurable.

## What it proves

- **Ordering is correctness.** In the `out-of-order-dependent` scenario the
  same two results give 220 applied in arrival order vs. the correct 240 in
  declared order — a dependent multiply-after-add genuinely changes the answer.
- **Waiting is safest, deadlines are pragmatic, first-result is a trap.**
  Headline matrix (8 scenarios, exact-match correctness):

  | Strategy | Correct |
  |---|---|
  | wait-all | 7 / 8 |
  | deadline + fallback | 6 / 8 |
  | deadline + fallback + always_ask | 5 / 8 |
  | first-result | 0 / 8 |

- **Human approval has a correctness cost.** `always_ask` is *not* a separate
  policy module here — it is modelled only as +5 ticks of human-approval
  latency inside the same matrix, and that latency alone flips
  `approval-latency-edge` from correct to a missed deadline.
- **Duplicates must be idempotent.** A duplicated result is deduplicated by
  call id and counted exactly once; that behaviour is pinned by a named eval
  (`pin::duplicate-counted-once`), as is orphan handling
  (`pin::orphan-discarded-and-logged`): a result whose parent task already
  finished is discarded and logged, never applied.

## The five anomalies

| Anomaly | Scenario(s) |
|---|---|
| Late result | `late-result` (arrives tick 25, deadline 10) |
| Duplicate result | `duplicate-result`, `duplicate-and-out-of-order` |
| Out-of-order results | `out-of-order-dependent`, `duplicate-and-out-of-order` |
| Orphaned result | `orphaned-result` (parent `legacy-task` already finished; +999 result discarded & logged) |
| Never-arriving result | `never-arriving-result` (wait-all times out unanswered; deadline answers with a fallback — and is still wrong) |

Plus `clean-in-order` (baseline) and `approval-latency-edge` (on-time at
tick 8 vs. a 10-tick deadline — until approval latency pushes it past).

## Run it

```bash
python3 -m async_tool_lifecycle demo    # print the correctness matrix
python3 -m async_tool_lifecycle check   # run golden evals -> eval_report.json
python3 -m unittest discover -s tests -v   # or: pytest -q
```

No dependencies, no network, no API keys. All data is synthetic and
deterministic (seed 42); `eval_report.json` is byte-stable across runs.

## Honest limits

- Tasks are tiny integer accumulators (`add` / `mul` over a start value) —
  enough to make ordering and duplication *matter*, not a model of real
  tool payloads, schemas, or partial results.
- Time is discrete ticks with hand-set arrival times, not measured latency
  distributions; the deadline (10), wait cap (50), and approval latency (5)
  are chosen constants, not calibrated values.
- Fallbacks are identity operations (`add 0` / `mul 1`): safe, but they
  silently produce a wrong answer when the missing result was load-bearing —
  the matrix scores that as wrong, which is the point.
- Deliberately out of scope: trace ingestion/replay, a run state machine or
  event store, retries, and real provider SDKs.

## POC framing

This is a proof of concept for an evaluation idea — *score async result
handling on task correctness, per anomaly* — not a production library. The
natural next steps would be: richer payloads with schema validation on
arrival, latency sampled from a distribution instead of fixed ticks, and a
strategy that reorders *and* falls back per-call rather than per-task. The
value today is the harness shape: scenarios, strategies, and golden evals
that pin the dangerous behaviours (double-counting, applying orphans) so a
refactor can't quietly reintroduce them.

## License

MIT — see `LICENSE`.
