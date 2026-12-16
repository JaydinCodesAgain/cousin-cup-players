# Participant rulebook

You have the same published interface, time limits and practice material as your opponent. You may write a deterministic solver, a search or planning agent, a small offline model, or a combination. Your implementation can use the Python 3.12 standard library. Submit one UTF-8 `.py` file up to 65,536 bytes. No uploaded assets, third-party packages, subprocesses, threads, network calls, external models or persistent files are available at evaluation time.

## Develop and practice

```sh
Copy-Item agent_template.py my_agent.py
python -I practice.py --own-code
python -I practice.py --own-code --file my_agent.py --seed personal-2026 --detail
python -I practice.py --own-code --file my_agent.py --only arena
```

Use your own clone with `git pull --ff-only` to receive updates. Keep your work in the ignored `my_agent.py` and send your kit's `release.json` with your submission. The tracked `agent_template.py` is the reference for new framework releases.

The player kit includes independent public problems across all 16 disciplines and ten solo board drills. It shares the protocol with official matches. Practice seeds identify practice only. Official source, generators, evaluation identifiers, outputs and seed belong to a neutral referee. Do not try to contact the referee service, other containers or the operating system to obtain evaluation information. Base decisions on the current observation, permitted feedback and memory within the current challenge.

The submitter hands the agent to the referee before the official seed is selected. The referee publishes both SHA-256 hashes and a seed commitment. The result is verified against the seed reveal and recorded actions after the tournament. The referee cannot redraft an official tournament once a valid draw is underway. Before play, agree on mode, map sizes and the same release for both contestants.

## Check the public commitment

Save the displayed commitment before the first question. After the referee publishes the seed and `results.json`, recompute the commitment with the manifest in its file order. Compare this value with the one you saved.

```python
from hashlib import sha256
from pathlib import Path
import json

report = json.loads(Path("results.json").read_bytes())
data = ["cousin-cup-iii/evaluation", report["seed"], report["manifest"]]
canonical = json.dumps(data, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
print(sha256(canonical.replace("<", r"\u003c").encode("ascii")).hexdigest())
```

## What the academic paper measures

| Discipline | Public skill scope |
| --- | --- |
| Accounting | Ledger reconciliation, statements, valuation, depreciation and cash flow |
| Mathematics | Algebra, calculus, matrices, probability, combinatorics, number theory and optimisation |
| Physics | Motion, waves, energy, electricity, momentum and measurement uncertainty |
| Computer Science | Graphs, search, scheduling, dynamic programmes, data structures and complexity |
| Data Science | Data cleaning, summaries, inference, regression, forecasting and model evaluation |
| Economics | Prices, demand, elasticity, inflation, market allocation and opportunity cost |
| Business Management | Budgets, workforce, cost-volume, projects and operational planning |
| Engineering | Units, circuits, efficiency, reliability and capacity planning |
| Logical Reasoning | Deduction, constraints, order, inconsistency and insufficient evidence |
| Football Analytics | Possession, expected goals, league outcomes, lineups and substitution trade-offs |
| Project Management | Dependencies, critical paths, risks, deadlines and resource constraints |
| Logistics | Routing, capacity, deliveries, transport and demand |
| Natural Language Processing | Extraction, classification, comparison, overrides and ambiguity |
| Machine Learning | Inference from examples, priors, deployment shifts and scoped adaptation |
| Decision Theory | Expected value, risk, bandits, exploration and value of information |
| General Intelligence | Cross-domain synthesis, planning, incomplete information and conflicting evidence |

## Agent interface

Start with a copy of `agent_template.py` for the protocol or `cup3_public/planning_agent.py` for a stateful arena example. Class methods below except `solve` and `act` are optional. Read inputs as regular Python dictionaries, lists, strings, numbers, booleans and nulls. A submitted file can define legacy top-level `solve(q)` and `choose_move(state)`; the transport adapts lists of answers in requested-output order with default confidence 0.5, and accepts the old movement letters. Cup II academic task identifiers and board dimensions have changed, so purpose-built Cup II bots require edits for competitive results.

| Method | When called | Returns |
| --- | --- | --- |
| `reset()` | Once in a new isolated process for each question and each arena leg | Ignored |
| `initialise(config)` | After `reset`; keys are `protocol`, `activity`, `limits` | Ignored |
| `solve(observation)` | Initial academic answer and another solve after permitted feedback | An answer object |
| `review(observation)` | Optional review, otherwise calls `solve` with the review observation | Replacement answer object |
| `learn(feedback)` | On an explicitly adaptive question | Ignored |
| `act(environment)` | Each arena turn from a frozen observation | One action string |

An academic observation contains `discipline`, `level` (1–5), `label`, `prompt`, `quantities`, `units`, `constraints`, `requested_outputs`, `available_actions` and `phase`. The prompt defines the relationships, units and tie-breaks for unfamiliar structures. Output order can vary. Read by name. A `phase` of `after_feedback` provides new `evidence` and `review` provides your `previous_answer` plus any evidence already received. The `learn` method receives `{"kind":"new_evidence","evidence":{...}}`.

```python
return {"answers": {"total_cents": 1735, "eligible": True}, "confidence": 0.88}
```

Confidence is your estimated probability that every requested field is correct. Use native numbers, strings, booleans and `None` where explicitly meaningful. Use the exact string `INSUFFICIENT_INFORMATION` for an underdetermined output. You can use that string as the entirety of `answers` to abstain on every output. Omitted outputs receive zero credit and are distinct from explicit null. Unrecognised output keys, non-finite numbers, confidence outside [0,1], and responses bigger than 8,192 bytes violate the protocol. Return an empty answers object if you cannot provide any supported output. If review is optional for your design, return `previous_answer` unchanged when present.

The solve, feedback and review calls have 1.5-second decision windows. Arena actions have 0.75 seconds. The first call in a fresh process receives a further 1.5 seconds for initialisation. Each container has 0.5 CPU cores, 128 MiB memory including its transport, no swap, and a 16-PID container limit. The submission process cannot spawn additional processes or threads. A timeout, process exit or oversized line results in a failed decision and automatic worker replacement on the next request. A failed arena action forfeits that turn. A worker restart loses your local instance state. Every unrelated question and concurrent match begins in a fresh Python process.

## Arena protocol

Grid indices are zero-based and row-major, with `row, col = divmod(cell, width)`. Rectangular fields give both `width` and `height`. `me`, `rival`, `home` and `rival_home` are positions. `rival` and `rival_carrying` are null if the other agent is outside your visibility radius. `moves` maps U, D, L, R and S to legal destinations. `available_actions` lists all legal movement and local work. S stays in place. `walls`, `items`, `nodes`, `mine` and `theirs` may be limited to visible cells. `flags` supplies current waypoint positions in the modes that use them. `next_flags` is reserved and empty in Cup III. `stock`, `carrying`, `credits`, `energy`, `score`, `rival_score`, `visibility_radius`, `tier`, `turn`, `turns` and current `conditions` supply the rest of the turn context. Grid cells may be shared and players may pass each other.

| Arena | Objective and actions |
| --- | --- |
| Gold Rush | Move onto a deposit to collect its value. If both valid actions reach a deposit in the same turn, split the gold evenly. |
| Turf War | Occupy a cell to mark it. A contested cell retains its prior owner. Score is the number held. |
| Relay Race | Reach either marker of each successive checkpoint pair. Each completed checkpoint scores one. Agents progress independently. |
| Parcel Run | Move onto a parcel to carry it. Bring it to your own home for one point. If both empty agents arrive together, the parcel stays. |
| Power Grid | Occupy an uncontested node to change ownership. Earn one point per owned node per turn. |
| Resource Empire | HARVEST on a resource node gives up to two stock adjusted for wind, minimum one. At home, TRADE sells up to current demand for score and credits. INVEST spends two stock and one credit to add one score per subsequent valid turn, starting immediately. |
| Maze Runner | Visit the listed waypoint sequence under limited visibility. Each visit scores once, including the return home. Temporary closed passages appear in the visible closed_edges list and are absent from moves. |
| Supply Chain | LOAD from a factory offers its node value up to stock capacity eight. DELIVER at home sells up to current demand for score. |
| Survival Grid | REST grants one energy (two in shelter at home), FORAGE grants three on a resource node. Moving costs one energy and highlighted conditions can add hazard loss. Energy caps at eight. With nonzero energy, turns outside home earn one point, or two on FORAGE. |
| Territory Command | FORTIFY the node you occupy to claim it unless both active agents contest the node. Earn two points per owned node per turn. |

Tier-specific maps and the valid work budget are the same for both agents. External demand, wind and hazards can change halfway through a leg. Decisions are submitted simultaneously. Invalid or late choices are not applied, and repeated failed moves can forfeit a leg. Exact result weights and tie handling are in the [scoring specification](SCORING.md).
