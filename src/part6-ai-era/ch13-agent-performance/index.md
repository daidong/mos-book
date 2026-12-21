# Chapter 13: Agent Runtimes — Performance (The Runtime as a Server Workload)

> **Learning objectives**
>
> After completing this chapter and its lab, you will be able to:
>
> - State the agent latency identity
>   $T_{\text{agent}}=\sum T_{\text{LLM}}+\sum T_{\text{tool}}+T_{\text{orch}}$
>   and identify each term in a real trace
> - Instrument an agent with OpenTelemetry `gen_ai.*` spans and
>   read a trace waterfall to find the critical path
> - Recognize the four common slow-trace patterns (prefill
>   explosion, slow-tool tail, sequential dependency, repeated
>   work) and connect each to a classical OS analog
> - Apply three classical levers — concurrency, caching,
>   timeout + fallback — and predict which term in the latency
>   identity each one attacks

Chapter 12 treated the agent runtime as a kernel and asked: *can a
hostile caller misuse it?* This chapter treats the same runtime as
a server and asks: *does it answer the user under the SLO?* Same
code path, two questions. A production runtime has to answer both,
and the observability built for one is the observability needed
for the other — a structured audit record and a structured trace
span differ only in attribute names.

## 13.1 What is the latency identity for an agent task?

The minimal definition of an agent is one sentence: an **agent**
is an **LLM** + a set of **tools** + a **loop**. The loop has a
name — **ReAct** (Yao et al., 2022) — and a fixed shape:

![The ReAct loop. The model emits a thought, picks an action and arguments, the runtime executes the tool, the observation is fed back into the next thought. Repeat until the model returns final_answer.](figures/agent-react-loop.png)
*Figure 13.1: The ReAct loop — reason, act, observe, repeat — until the model returns a final answer.*

A tool is a regular function with a JSON schema. The LLM, given
those schemas plus the conversation, returns either *"call this
tool with these arguments"* (an action) or *"I'm done; here's
the answer"*. The runtime parses the response, dispatches the
tool, appends the result as an observation, and loops.

Nothing about that loop is magical. Frameworks (LangChain,
LangGraph, LlamaIndex, the OpenAI Agents SDK, Anthropic's
`claude-agent-sdk`) add planners, multi-agent orchestration, and
batteries-included tool libraries on top, but they all reduce to
the same three components.

### The agent task is a tree, not a call

*Illustrative example — the times below are invented to show
the shape of a tree, not measured data.* A single user request
expands into a tree of LLM calls and tool calls. A typical
timeline:

```text
user query
 └── agent.task (root)
      ├── llm.call #1 ─── 800 ms
      ├── tool.call #1 ── 200 ms
      ├── llm.call #2 ─── 1200 ms
      ├── tool.call #2 ── 5000 ms   ← slow
      ├── llm.call #3 ─── 600 ms
      └── tool.call #3 ── 100 ms
                 ────────────────
                 total: 7900 ms
```

Chapter 11's measurement targets were individual storage
operations — a write, an `fsync`, a read — on one or a few
machines. This chapter's target is the whole tree. Optimizing
one leaf is necessary, not sufficient: a single slow tool dwarfs
an hour of model-side cleverness.

### The latency identity

For a single agent task:

$$
T_{\text{agent}} = \sum_{i} T_{\text{LLM}, i} + \sum_{j} T_{\text{tool}, j} + T_{\text{orchestration}}
$$

Three terms, three sources of overhead:

- $T_{\text{LLM}, i}$ — each LLM call. Scales with input tokens
  (prefill) plus output tokens (decode); see Chapter 11 of any
  modern LLM-systems text, or the LLM-inference background you
  bring in.
- $T_{\text{tool}, j}$ — each tool execution. Spans four orders of
  magnitude across tool kinds (typical order-of-magnitude
  ranges; hardware, network, and workload dependent): a local
  file read is 1–5 ms; a
  shell command is 10–100 ms; an HTTP API call is 50–500 ms; a
  code-execution sandbox is 500–5000 ms.
- $T_{\text{orchestration}}$ — JSON parse, dispatch, the runtime's
  own Python or Go. Usually small, but it shows up in low-tool
  tasks where the loop overhead is no longer hidden.

This identity is the budget the runtime engineer manages. The
model provider only owns the first term; the runtime engineer
owns the other two and the loop that ties them together.

### Apply it to a worked example

*Illustrative worked example — the times are invented to show
  how to read the identity, not measured data.* "Show me the 3
  largest files in `/tmp`." The agent issues
`run_shell("ls -lS /tmp | head -10")`, sees the output, decides
it needs a cleaner format, issues `run_shell("du -ah /tmp 2>/dev/null | sort -rh | head -3")`, and answers. The trace:

| Term | What | Time (s) | %  |
|---|---|---|---|
| $\sum T_{\text{LLM}}$ | 3 LLM calls | 3.0 | 55% |
| $\sum T_{\text{tool}}$ | 2 shell commands | 2.0 | 36% |
| $T_{\text{orch}}$ | Python loop | 0.5 | 9% |
| **Total** |  | **5.5** | 100% |

LLM calls dominate this task. Swap one shell command for a slow
external API (5 s) and tools flip to 70%+. *The bottleneck
depends on the task; the identity tells you where to look.*

## 13.2 How do I see the critical path through the loop?

Logs answer *what happened*. They do not answer *what caused
what*. To find the slow span in an agent task you need a richer
record.

A **trace** is a tree of **spans**, where each span is one unit of
work:

| Field | Meaning |
|---|---|
| `name` | what this step is, e.g. `tool.call` |
| `start_s`, `end_s` | when it ran (so we know its duration) |
| `parent_id` | which span triggered me |
| `attributes` | typed key–values: model, tokens, args |
| `status` | ok / error / timeout |

The `parent_id` field is the difference between structured
logging and distributed tracing. Once each record carries its
parent's id, a flat stream becomes a causality tree, the tree
renders as a waterfall, and the waterfall makes the critical
path visible. Without it, you are back to grep.

### OpenTelemetry and the `gen_ai.*` conventions

**OpenTelemetry** (OTel) is a CNCF project that gives you two
things: a wire protocol (OTLP) for shipping spans to a backend,
and a set of **semantic conventions** — agreed-on attribute
names. HTTP spans use `http.request.method`; database spans use
`db.system`; LLM and agent spans use the `gen_ai.*` family.

Think of semantic conventions as the syscall ABI of
observability. POSIX standardizes `errno` so any tool can read
any program's errors; OTel standardizes span names so any
backend (Jaeger, Tempo, Honeycomb, Datadog, LangSmith,
Langfuse, Arize Phoenix) can render any program's traces. If
your code emits compliant spans, you can swap backends without
touching the instrumentation.

Three span types cover an agent runtime:

| Span name | Used for |
|---|---|
| `agent.task` (or `invoke_agent`) | one full agent task (root span) |
| `gen_ai.client.request` | one LLM call |
| `tool.call` (or `execute_tool`) | one tool call |

A typical LLM-call span:

```json
{
  "name": "gen_ai.client.request",
  "parent": "<agent.task span_id>",
  "attrs": {
    "gen_ai.system":                 "openai",
    "gen_ai.request.model":          "gpt-4o-mini",
    "gen_ai.usage.input_tokens":     1283,
    "gen_ai.usage.output_tokens":    47,
    "gen_ai.response.finish_reasons": ["tool_calls"]
  },
  "duration_ms": 850
}
```

A tool-call span:

```json
{
  "name": "tool.call",
  "parent": "<gen_ai.client.request span_id>",
  "attrs": {
    "tool.name":      "read_file",
    "tool.args_hash": "a1b2c3d4",
    "tool.status":    "ok"
  },
  "duration_ms": 7
}
```

The attribute names are not your call to make; they are the
standard. Use them verbatim and any OTel-aware backend can
parse your traces. The `tool.args_hash` field is a small choice
with a large payoff: keying tool spans by argument hash makes
repeated work visible (§13.3) and is the natural cache key
(§13.4). It is also the bridge from Chapter 12: the same hash that
identifies a cache hit identifies a redundant security check.

### How real teams ship this

In production you do not hand-write a tracer. You install an
auto-instrumentation library — OpenLLMetry, OpenInference, the
OpenAI Agents SDK's built-in tracing, LangChain's tracing — and
get `gen_ai.*` spans for free, then ship them over OTLP to a
backend. The Chapter 13 lab starter writes a 30-line `Tracer` class
because `Instrumentor().instrument()` is magic until you have
seen what a span actually is. Once you have written one, the
dashboard's UI is just a renderer over data you understand.

### Where an LLM call's time goes

![Two regimes inside one LLM call: prefill scales with input token count and dominates when context is long; decode scales with output token count and dominates when the model is asked to write.](figures/agent-latency-anatomy.png)
*Figure 13.2: Inside one LLM call, prefill cost scales with input tokens and decode cost with output tokens; which one dominates depends on the task.*

The fix differs by regime. Prefill-bound? Shorten the prompt or
use a provider-side prompt cache (some providers offer reduced
pricing for repeated prompt prefixes; terms vary by provider). Decode-bound? Shorten the
output, or pick a smaller model for tasks that do not need a
large one.

## 13.3 What does a slow trace usually look like?

The causality tree renders as a 2D picture: time on the x-axis,
depth in the tree on the y-axis (parent above, children
indented), bar width = duration.

![A trace waterfall for an agent task. The widest bar is the dominant span; the longest dependency chain root-to-leaf is the critical path; white space between bars is orchestration overhead; siblings stacked at the same x-offset are running in parallel.](figures/agent-trace-waterfall.png)
*Figure 13.3: A trace waterfall for an agent task: bar width is duration, the longest root-to-leaf chain is the critical path, and gaps between bars are orchestration overhead.*

What to read off the waterfall:

- **Dominant span** — the widest bar; your first suspect.
- **Critical path** — the longest dependency chain from root to
  leaf; this is the wall-clock time.
- **Idle gaps** — white space between bars; orchestration
  overhead.
- **Sibling layout** — staircase (serial) vs overlapping (parallel).

Most slow agent traces fall into one of four shapes, and each
is an old OS problem in new clothes:

| # | Pattern | Visual signature | Classical OS analog |
|---|---|---|---|
| 1 | **Prefill explosion** — giant prompt dwarfs everything | One fat orange bar; rest tiny | Long syscall argument processing |
| 2 | **Slow-tool tail** — one tool dominates | One fat blue bar; rest short | Slow device I/O (Chapter 10's `fsync`) |
| 3 | **Sequential dependency** — staircase of small steps | Staircase, no overlap | Serial syscalls without `io_uring` batching |
| 4 | **Repeated work** — same tool, same args, again | Identical bars at regular intervals | Missing page cache / memoization |

A fifth shape — **stuck loop** — is the agent analog of
livelock: the loop counter climbs but `final_answer` never
fires. The defense is the same as for any livelock: bound the
loop, instrument the bound, alert on saturation.

The pattern-recognition skill is what separates fluent
profilers from people who just stare at numbers. Chapter 13 lab asks you
to produce a trace and name which of these four patterns it
shows.

## 13.4 Three levers: concurrency, caching, bounded waits

After measurement, three optimizations cover most cases. They
are the same three Linux uses for I/O and your browser uses for
HTTP, applied at the agent layer.

### 13.4.1 Concurrency: same-turn parallel tool calls

The ReAct loop is sequential by default. Both OpenAI and
Anthropic now support **parallel function calling**: the LLM
can emit multiple `tool_calls` in *one* turn, and the runtime
can dispatch them concurrently.

```text
T1 ────█───
T2 ────────█──
T3 ──────────────█─       (sequential)

T1 ────█────
T2 ────█──────
T3 ────█────────    (parallel; saved ΣT - max T)
```

The DAG shape determines the win. Three independent reads
followed by three independent classifies is a wide DAG and
folds nicely. A linear chain (`search` → `summarize` → `email`)
does not parallelize at all — the dependency goes through the
LLM.

Amdahl is still the boss. If LLM time is 60% of total and you
parallelize *all* tool time:

$$
\text{Speedup}_{\max} = \frac{1}{(1-p)+p/N} \xrightarrow{N\to\infty} \frac{1}{1-p}
$$

With $p=0.4$ the ceiling is $1.67\times$. You cannot
parallelize the LLM serial chain because the LLM has to see
each turn's observations before deciding the next turn.
Shortening prompts often beats clever scheduling.

A subtlety the lab will surface: parallel function calling also
**folds LLM rounds**. Six turns of one tool call each become
two turns of three tool calls each. The wall-time win comes
from both effects — parallel tool execution *and* fewer LLM
round-trips — and the second usually dominates because the LLM
is the slowest term.

### 13.4.2 Caching at three layers

| Layer | What's cached | Who manages |
|---|---|---|
| **LLM prompt cache** | KV cache for repeated prompt prefixes | Provider (reduced pricing for repeated prefixes; terms vary) |
| **Tool result cache** | `tool_name + args_hash → result` | Your runtime |
| **Embedding cache** | `text_hash → embedding vector` | Your runtime (RAG) |

All three follow the same principle as the OS page cache:
exploit locality of reference. The tool-result cache is the
one directly under your control; the args hash from
§13.2 is the natural key.

Caching is **wrong** when:

- The tool has **side effects** — `write_file`, `send_email`,
  `run_payment`. Caching a write is silently dropping it.
- The result is **time-sensitive** — *now*-shaped data, current
  price, current weather.
- The result depends on **hidden state** — random seed, user
  session, location.
- A **privacy boundary** separates users — different users must
  not share results.

Rule of thumb: cache pure, side-effect-free reads; never cache
writes; mark stochastic tools (`classify_flaky` in Chapter 13 lab)
explicitly cacheable-or-not, never let the runtime guess.

### 13.4.3 Timeout + LLM-mediated fallback: bounded waits

One slow tool kills end-to-end p99. Suppose (as an illustrative
example) four tools all have
p50 = 50 ms; three are well-behaved (p99 = 60 ms); one has a
long tail (p99 = 10 s). Under load the tail of the bad tool
dominates the agent's p99 even though it is rarely slow. Same
shape as Chapter 10: `fsync` rare-but-expensive paths set
storage tail latency.

The defense:

```python
try:
    result = await asyncio.wait_for(tool(**args), timeout=2.0)
except asyncio.TimeoutError:
    result = {"error": "timeout", "elapsed_s": 2.0,
              "hint": "tool may be unavailable; try alternative"}
```

Give every tool a deadline. On timeout, **do not raise** —
return a structured observation and feed it back into the loop.
The LLM can retry with smaller arguments, pick a different
tool, or report a partial answer to the user. **The LLM is
your fallback policy.** The fallback idea itself is not new:
classical systems have used retries, hedged requests, and
degraded responses for decades. What is distinctive here is
*who* writes the fallback at runtime — a language model,
conditioned on the same conversation that produced the failed
call. That makes the policy flexible, but also less predictable
than a hard-coded rule, which is why the caveats below matter.

Two caveats production code has to handle and lab code
should at least name:

1. **Orphan threads.** When `asyncio.wait_for` raises
   `TimeoutError`, the underlying `asyncio.to_thread(...)` is
   cancelled at the asyncio level only — the OS thread keeps
   running until its blocking call returns. The wall-time win is
   real (the next turn proceeds) but resources are not actually
   released. Real systems pair `wait_for` with cooperative
   cancellation and circuit breakers.
2. **Silently wrong fallbacks.** A `"timeout"` observation that
   downstream code treats as authoritative *data* turns a slow
   tool into a wrong answer. The mitigation is to mark fallback
   results explicitly and to refuse to commit decisions that
   depend on a fallback observation.

### Levers vs. terms in the identity

*Illustrative numbers — a lab-style example, not production
measurements. The table shows the shape of the trade-off, not
results to quote.* One table to carry forward. Each lever
attacks a different term in the latency identity:

| Variant | p50 | p99 | What it fixes | Term attacked |
|---|---|---|---|---|
| Baseline | 8.0 s | 22 s | — | — |
| + parallel calls | 5.5 s | 20 s | wide-DAG p50 | $\sum T_{\text{tool}}$, $\sum T_{\text{LLM}}$ (round-folding) |
| + cache only | 6.0 s | 14 s | repeated work | $\sum T_{\text{tool}}$ (and prefill via shorter prompts) |
| + timeout only | 6.0 s | 9 s | tail | $\max T_{\text{tool}}$ |
| All three | 3.2 s | 5.5 s | all of the above | — |

Parallelism drops p50 on wide DAGs. Cache eats repeated work.
Timeout kills the tail. Combine them only after measuring — if
you apply parallelism to a linear-chain task, you spent
engineering on nothing.

## 13.5 How do safety and performance share a runtime?

The two lenses interact in three places worth naming.

**Audit log = trace span, with the right schema.** A `tool.call`
audit record from §12.5 and a `tool.call` OTel span from §13.2
are the same event. If you emit one record carrying both the
security attributes (`decision`, `policy_rule`, `args_canonical`)
and the OTel attributes (`tool.name`, `tool.args_hash`,
`tool.status`, `duration_ms`), you get forensics and performance
from one stream. That is the shape modern runtimes converge on.

**Isolation overhead is part of the latency identity.** §12.8
estimated per-call hardening at a few milliseconds (an estimate,
see §12.8). §13.1 said
tool calls are 1 ms (file read) to 5000 ms (sandbox start). The
ratio matters: a few milliseconds is invisible against an HTTP
tool call and noticeable against a hot in-memory tool. The
pre-forked sandbox pool from §12.8 exists exactly because the
latency identity made the cost visible.

**Cache safety is a security question.** §13.4.2 said do not
cache writes or stochastic tools. A weaker but still-real failure
mode: caching across a privacy boundary. If your cache key is
`tool_name + args_hash` and two users issue the same query, the
second user gets the first user's result. The fix is to fold the
user principal into the cache key — the same principal that
Chapter 12 used to authorize the call in the first place.

A runtime engineer who only thought about safety would build a
fortress that misses every SLO. A runtime engineer who only
thought about performance would ship a fast machine that leaks
secrets. Both halves of this chapter are required.

## Summary

Key takeaways from this chapter:

- An agent task is a tree of LLM calls and tool calls; the SLO
  is on the tree, not on any leaf. The latency identity
  $T_{\text{agent}}=\sum T_{\text{LLM}}+\sum T_{\text{tool}}+T_{\text{orch}}$
  is the budget the runtime engineer manages.
- Spans, not logs, are what make the critical path visible.
  OTel `gen_ai.*` semantic conventions give you a vendor-neutral
  schema; `tool.args_hash` is the cheap-but-load-bearing
  attribute that makes repeated work and cache decisions
  legible.
- Four common slow-trace patterns — prefill explosion,
  slow-tool tail, sequential dependency, repeated work —
  recur often enough to be worth memorizing. Each is an old OS
  problem at a new layer.
- Three classical levers cover most fixes: concurrency for
  wide-DAG p50, caching for repeated work, timeout +
  LLM-mediated fallback for tail. Each attacks a different term
  in the identity, so combine them only after measuring.
- A `tool.call` event is one record with two readers (security
  in Chapter 12 and performance here). Build it once, read it
  both ways. The runtime is the kernel *and* the server. It has
  to be safe and fast or it is neither.

## Further Reading

*Performance lens:*

**Essential (read first):**
- OpenTelemetry. *Semantic Conventions for Generative AI.*
  <https://opentelemetry.io/docs/specs/semconv/gen-ai/>

- Yao, S., et al. (2022). "ReAct: Synergizing Reasoning and
  Acting in Language Models." arXiv:2210.03629.
**Advanced:**

- Schick, T., et al. (2023). "Toolformer: Language Models Can
  Teach Themselves to Use Tools." *NeurIPS.* (The other major
  early-2023 tool-use paper, complementary to ReAct: in-weights
  tool calls vs prompting-time tool calls.)
- Shinn, N., et al. (2023). "Reflexion: Language Agents with
  Verbal Reinforcement Learning." *NeurIPS.* (Self-reflection
  loops on top of ReAct.)
- Shen, Y., et al. (2023). "HuggingGPT: Solving AI Tasks with
  ChatGPT and its Friends in Hugging Face." *NeurIPS.*
  (Multi-agent orchestration as task graph.)
- Wu, Q., et al. (2023). "AutoGen: Enabling Next-Gen LLM
  Applications via Multi-Agent Conversation." arXiv:2308.08155.
- OpenAI. *Parallel function calling.*
  <https://platform.openai.com/docs/guides/function-calling>
- Anthropic. *Tool use with Claude.*
  <https://docs.anthropic.com/en/docs/build-with-claude/tool-use>
- Anthropic. *Prompt caching.*
  <https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching>
- Dean, J., & Barroso, L. A. (2013). "The Tail at Scale." *CACM,*
  56(2). (Hedged requests, bounded waits — the older form of
  §13.4.3.)
- OpenLLMetry, OpenInference, Arize Phoenix, Langfuse —
  production OTel auto-instrumentation libraries and trace
  backends. The tracer in Chapter 13 lab is a 30-line model of what
  these provide; once you have written it, the production
  libraries become inspectable rather than magical.
