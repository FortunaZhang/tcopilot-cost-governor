# Finish the task, not the budget: designing a cost governor for coding agents

*A personal project write-up. The design is mine, the measurements are from small test runs on a toy repository, and nothing here is a shipped product yet. Views are my own.*

## Conclusion

**The same verified coding task cost 55% less with lower reasoning effort alone, and 85% to 98% less when a smaller model also finished it.** Nothing about the task or the result changed, only the settings. A governor that sits in the agent loop can apply those settings during a run, stop a stuck run early, and keep the whole thing inside a budget the developer sets.

![Cost of the same verified bug fix under four settings](assets/impact.svg)

What the governor is for:

- **Lower cost per finished task.** Lowering effort is the first lever (0.45x, prompt cache kept). Capping the model tier is the second (down to 0.15x or 0.02x of the starting cost), used only when the result is verified and the switch pays back.
- **No runaway runs.** A loop is named at the third identical call and paused at the sixth. In the illustrative run below, the governed run finishes about 25% cheaper than the ungoverned one, which goes over budget and is still stuck.
- **A budget that holds.** The ceiling the developer sets is the only hard stop.
- **An honest metric.** Cost per verified task. A cheap run that did not finish counts as cost, not as a saving.

What these numbers are and are not: the percentages are measured sizes of each lever on a toy repository (2 runs per setting). The governor that applies them automatically is designed but not built, so its end-to-end saving on real work is not measured yet.

## The problem

AI coding agents are billed per token, but they spend per run. One request is cheap. A run that loops on the same failing command forty times, at the highest reasoning effort, on the largest model, is not. Most cost tools sit at the API gateway and see one request at a time, so they can cap a key or pick a cheaper model, but they cannot tell a productive run from a stuck one.

TCOpilot is my attempt at the missing piece: a small, local **cost governor** that sits in the agent loop. The idea in one line: gateways control the request, the governor controls the run.

![One agent run, with and without the governor](assets/governor-run.svg)

The rest of this post covers the measurements behind the conclusion, the architecture, how the governor decides what to do, and what is still unproven.

## Where the money goes

Before designing anything I ran a small benchmark: 22 headless Claude Code runs on a toy Python billing package, total cost $5.25.

- **Task A, bug fix.** The test suite fails. One root cause (a parser that depends on the machine's timezone) breaks six tests, and an unrelated sort bug breaks one more. The agent must fix the code without touching the tests.
- **Task B, mechanical rename.** Rename the class `Order` to `PurchaseOrder` across code, tests and docs, leave `OrderStore` alone, keep the tests passing.

Every run started from a fresh copy of the repository, and every result was checked by a script, not by the agent's own summary: do the tests pass, were the tests left untouched, is any `Order` left behind.

**Effort is the cheapest lever.** Same model (Claude Opus 5.5), same bug fix, only the reasoning effort changed:

| Effort | Cost vs. medium | Turns | Output tokens | Finished |
|---|---:|---:|---:|:--:|
| low | 0.70x | 4.5 | 553 | 2 of 2 |
| medium | 1.00x | 9.0 | 2,294 | 2 of 2 |
| high | 0.95x | 5.5 | 2,166 | 2 of 2 |
| xhigh | 1.08x | 9.0 | 3,046 | 2 of 2 |
| max | 2.23x | 18.5 | 10,616 | 2 of 2 |

Maximum effort cost more than twice as much as medium for the same verified result. It wrote about five times the output and took twice the turns. Dropping from max to medium is a 0.45x multiplier, and it keeps the prompt cache, because the model does not change.

**Model choice is a bigger lever with a catch.** At medium effort on the bug fix:

| Model | Cost vs. Opus 5.5 | Finished |
|---|---:|:--:|
| Claude Opus 5.5 | 1.00x | 2 of 2 |
| Claude Sonnet 5.5 | 0.33x | 2 of 2 |
| Claude Haiku 5.5 | 0.04x | 2 of 2 |

The catch showed up on the rename task. One Sonnet run reported the rename as done and changed no files. The tests still passed, because nothing had changed. A cost tool that counted that run as a cheap success would be measuring the wrong thing.

**An open-weight model finished everything, slowly.** I also ran NVIDIA Nemotron 3.5 Super through the free trial endpoint on build.nvidia.com, with a minimal tool loop of my own (read, edit, write, shell). It completed 6 of 6 verified runs across both tasks at no charge. It needed roughly twice the turns of Opus at medium effort, and 73% of the wall-clock time was spent waiting on trial rate limits (88 waits in 102 requests). That is a property of a free trial tier, not of the model, but it is what a user would experience today.

**Most of the bill is context.** Across these short runs the cost split was about 60% cache writes, 29% output and 11% cache reads. A rule that only shortens answers saves little.

Three conclusions shaped the design:

1. The same task has a wide price range, and the expensive end is often no better.
2. "Cheaper" only counts if the task is verified as finished.
3. Switching model mid-run is not free. Prompt caches are per model, so a switch re-sends the whole context at the uncached rate. A governor should switch only when the remaining work pays that back.

These are small samples (one or two runs per cell) on a toy repository. They show direction, not a benchmark result.

## Architecture

The governor needs to see every tool call and be able to answer back. Coding agents already expose that: Claude Code hooks fire before and after each tool call, receive the call as structured data, and can return a decision (let it through, add a note for the agent, ask the developer, or block).

![Where the governor sits: it watches tool calls and answers back, and caps the model tier at the router](assets/architecture.svg)

The top row is the normal path of a request. The governor adds three things, numbered in the diagram: it sees every tool call, it can answer back, and it can tell the router to stay on a cheaper tier.

Two layers, kept apart on purpose:

- **Tool-event layer (the governor).** Reads the run: which calls repeat, which fail, whether files and tests are moving. It holds the budget and the policy. It never rewrites a model request.
- **Model-request layer (the router).** Picks which model serves a request. The governor's only message to it is "stay at or below this tier".

Everything runs on the developer's machine. No prompts or code leave it for the governor to work.

### What it is built on

The plumbing is borrowed. The policy is the part I am designing.

| Piece | Role | What I use |
|---|---|---|
| Agent hooks | See each tool call, answer back | Claude Code hooks |
| Plugin host and local gateway | Carries the governor as a plugin next to the agent | NVIDIA NeMo Relay |
| Model router | Chooses the model per request | [NVIDIA NeMo Switchyard](https://github.com/NVIDIA-NeMo/Switchyard) (open source, pre-1.0) |
| Open-weight tier | The lowest-cost rung of the ladder | NVIDIA Nemotron 3.5 Super, tested on build.nvidia.com; NVIDIA NIM for self-hosting |
| Governor | Run signals, progress x cost, ladder, modes, cost per verified task | TCOpilot (this project) |

Switchyard starts on a cheaper model and steps up when the work looks hard, which is the right default. What it did not have when I read it in November 2026 is a budget input. So the split is: the router chooses the model, the governor governs the spend.

## How the governor decides

### Step 1: read two things, progress and cost

Cost per request comes from the usage numbers the model API already returns (input, cache write, cache read and output tokens, each at its own price). Progress comes from the run itself: files changing, tests going from red to green, new commands instead of repeats.

The two together pick the response:

| | Low cost | High cost |
|---|---|---|
| **Making progress** | Leave it alone | Downshift: the work is valuable but overpriced |
| **No progress** | Nudge | Pause, then stop |

Routing down is for work worth finishing. Stopping is for work that is going nowhere.

### Step 2: climb one ladder, cheapest step first

The governor has five responses, ordered from cheapest to most disruptive. It checks them on every tool call and moves up a step only when the one below did not fix the run.

![The intervention ladder: warn, lower effort, cap the model tier, pause, stop, with the trigger and per-turn cost of each](assets/ladder.svg)

Each step reduces cost in a different way:

| Step | What it does | Why it saves |
|---|---|---|
| **Warn** | Tells the agent which pattern it is in and asks it to step back | Ends a loop early. Every repeat avoided is a full-price turn not spent |
| **Lower effort** | Drops reasoning effort on the same model | 0.45x per turn in my runs (max to medium), and the prompt cache survives |
| **Cap the model tier** | Tells the router to stay at or below a cheaper tier | A further 0.33x to 0.04x per turn in my runs (0.15x to 0.02x of the starting price), after a one-time cost to rebuild the cache |
| **Pause** | Stops the loop and hands the decision to the developer | Stops spend while a human decides |
| **Stop** | Ends the run at the ceiling the developer set | The hard limit |

The warning does not propose a fix. The governor has no idea what the fix is. It names the pattern and hands it back: nudge, don't fix.

The model step has a pay-back rule because of the cache. Switch only when

> estimated turns left x (cost per turn now - cost per turn after) > one-time switch cost

With few turns left, the governor skips the switch and keeps the lower effort.

The thresholds (3, 4, 6) are starting values. They are untuned, and tuning them against real runs is the next piece of work.

### Step 3: the mode decides who presses the button

The ladder is the same in every mode. The mode sets how much the governor does on its own.

| Mode | Warn | Lower effort / cap tier | Pause | Stop at ceiling |
|---|---|---|---|---|
| **Observe** (default) | Logged only | Logged only | Logged only | Logged only |
| **Interactive** | Applied | Offered as Apply / Not now | Asks the developer | Applied |
| **Auto** | Applied | Applied | Blocks the repeated call with a reason, no question | Applied |

How to choose:

- **Start in Observe.** Nothing is enforced. After a week the log shows what the governor would have done and how much of your spend was loops, high effort or oversized models.
- **Move to Interactive** when you want the savings but still want to approve each downshift. It is the right mode for work where a model change needs your judgment.
- **Use Auto** for long unattended runs, where nobody is there to answer. The budget ceiling you set is the only hard stop.

In a simulated run, Interactive with every suggestion accepted and Auto reached the same cost. The difference between them is the number of questions the developer is asked, not the strategy.

### The metric: cost per verified task

Cost per token rewards cheap models. Cost per request rewards short answers. Neither notices the run that claimed success and changed nothing.

The governor's headline number is **cost per verified task**: total spend divided by tasks whose result was independently checked. A cheaper run that does not finish counts as cost with no task. In the first version "verified" is a heuristic (the last test or build command went green). The stronger version reads CI or the merged pull request.

## What is not proven yet

- **No governor code has shipped.** This is a design plus measurements.
- **The hand-off to the router is untested.** "Cap the tier" needs either a budget input upstream or a pair of routes (normal and tight) that the governor switches between.
- **Thresholds are guesses.** Loop detection by identical calls misses near-repeats, such as the same command with a different flag.
- **The samples are small.** One toy repository, two tasks, one or two runs per cell.
- **Open-weight pricing is unsettled.** The trial endpoint was free and rate-limited. Self-hosted cost depends on hardware and utilization.
- **The animation is illustrative.** Only its effort multiplier is measured.
