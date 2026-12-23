<p align="center">
  <a href="https://sliceapp.dev"><img src="dashboard/public/favicon.png" alt="slice" width="120" /></a>
</p>

<h1 align="center">slice</h1>

<p align="center">A self-hosted LLM gateway that routes, caches, and caps your AI spend, then proves the savings.</p>

<p align="center">
  <a href="https://github.com/jjk30/slice/actions/workflows/ci.yml"><img src="https://github.com/jjk30/slice/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  &nbsp;<a href="https://sliceapp.dev">sliceapp.dev</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12" />
  <img src="https://img.shields.io/badge/FastAPI-gateway-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/LangGraph-router%20%2B%20agent%20loop-1C3C3C?logo=langgraph&logoColor=white" alt="LangGraph" />
  <img src="https://img.shields.io/badge/LangChain-RAG-1C3C3C?logo=langchain&logoColor=white" alt="LangChain" />
  <img src="https://img.shields.io/badge/FAISS-semantic%20search-0467DF?logo=meta&logoColor=white" alt="FAISS" />
  <img src="https://img.shields.io/badge/RAGAS-eval-6E40C9" alt="RAGAS" />
  <img src="https://img.shields.io/badge/NeMo%20Guardrails-safety-76B900?logo=nvidia&logoColor=white" alt="NeMo Guardrails" />
</p>
<p align="center">
  <img src="https://img.shields.io/badge/Anthropic-Claude-D97757?logo=anthropic&logoColor=white" alt="Anthropic" />
  <img src="https://img.shields.io/badge/OpenAI-GPT-412991?logo=openai&logoColor=white" alt="OpenAI" />
  <img src="https://img.shields.io/badge/Google-Gemini-4285F4?logo=googlegemini&logoColor=white" alt="Google Gemini" />
  <img src="https://img.shields.io/badge/NVIDIA%20NIM-open%20models-76B900?logo=nvidia&logoColor=white" alt="NVIDIA NIM" />
  <img src="https://img.shields.io/badge/LoRA%20judge-Qwen2.5--0.5B-FFD21E?logo=huggingface&logoColor=black" alt="LoRA judge" />
</p>
<p align="center">
  <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL 16" />
  <img src="https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white" alt="Redis 7" />
  <img src="https://img.shields.io/badge/Vue%203%20%2B%20Vite-SSE%20dashboard-4FC08D?logo=vuedotjs&logoColor=white" alt="Vue 3 + Vite" />
  <img src="https://img.shields.io/badge/MCP-server-000000?logo=modelcontextprotocol&logoColor=white" alt="MCP server" />
</p>
<p align="center">
  <img src="https://img.shields.io/badge/Docker-arm64-2496ED?logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/Terraform-IaC-844FBA?logo=terraform&logoColor=white" alt="Terraform" />
  <img src="https://img.shields.io/badge/AWS-EC2%20%7C%20ECR%20%7C%20S3%20%7C%20SSM-FF9900?logo=amazonwebservices&logoColor=white" alt="AWS" />
  <img src="https://img.shields.io/badge/Caddy-TLS-1F88C0?logo=caddy&logoColor=white" alt="Caddy" />
  <img src="https://img.shields.io/badge/Kubernetes-kind%20%2B%20HPA-326CE5?logo=kubernetes&logoColor=white" alt="Kubernetes" />
  <img src="https://img.shields.io/badge/Prometheus-Grafana-E6522C?logo=prometheus&logoColor=white" alt="Prometheus and Grafana" />
  <img src="https://img.shields.io/badge/GitHub%20Actions-CI-2088FF?logo=githubactions&logoColor=white" alt="GitHub Actions" />
  <img src="https://img.shields.io/badge/PyPI-slice--gateway-3775A9?logo=pypi&logoColor=white" alt="PyPI" />
</p>

## Why I built this

In 2026 the AI bill came due. One enterprise reportedly ran up about $500M on Claude in a single month with no cap (Axios). Uber's AI budget for the year was reportedly gone by April, with its heaviest Claude Code users costing around $2,000 a month each. Microsoft reportedly pulled Claude Code from a large division after six months because adoption outran the budget.

The tools were good. The brakes were missing: usage-based billing with no ceiling, and no view of where the money went.

I wanted the meter and the valve. A gateway that sits in front of every AI call, sends the easy ones to a cheaper model, answers repeats from cache, and stops spend at a number you chose. And I wanted the savings measured on a real bill, not promised on a slide.

There was a second reason. I was learning agentic AI properly, working through the NVIDIA Agentic AI Professional certification, and I did not want the coursework to end in a notebook. slice is that stack (LangGraph, RAG, evaluation, guardrails, deployment) doing a real job on real traffic.

PS I was craving a slice of cake when I thought about this, hence the logo lol.  [sliceapp.dev](https://sliceapp.dev/).

## What slice does

- **Route.** A small classifier judges each prompt easy or hard, and sends easy ones to a cheaper model. Hard prompts stay on the model you asked for.
- **Cache.** Identical prompts are served from Redis at zero provider cost.
- **Cap.** A monthly per-account budget blocks spend past the cap and warns before it.
- **Agent loop.** When a request is routed down, slice tries the cheap model, checks the answer, and escalates up a model ladder only if the answer is not good enough.
- **Evaluate.** A sample of routed-down answers is scored with RAGAS, out of band, so quality is measured, not assumed.
- **Alerts.** Budget warnings, budget blocks, and new high-risk cloud findings fire by email.
- **AWS scanner.** A read-only scan of a connected AWS account for security risks and cost waste, with a daily Cost Explorer pull.
- **Live dashboard.** A Vue single-page app streams spend, routing, cache, and eval numbers over Server-Sent Events.
- **MCP server.** A stdio MCP server exposes spend, rules, recent requests, and eval summaries to an MCP client. Rule writes are proposed by the agent and approved by a person from an email link; the agent cannot apply a change itself.
- **CLI.** A `slice` command logs you in through GitHub and prints the lines that point a tool at the gateway.

## The number

A fixed 50-prompt developer workload was sent twice: once straight to Anthropic, once through slice, with the same baseline model (`claude-sonnet-4-6`) named in both legs.

**Same workload, 45.28% cheaper through slice: $0.258801 direct, $0.141615 through slice.**

- 27 requests were routed down to a cheaper model, saving $0.087675.
- 5 identical prompts were served from cache at $0, saving $0.029511.
- 19 responses came from `claude-sonnet-4-6`, the model the client asked for: 18 hard prompts, plus 1 of the 5 cache hits.

Routing plus cache reconcile exactly to the $0.117186 saved. Reproduce it with [demo/run_demo.py](demo/run_demo.py) over [demo/batch.json](demo/batch.json); the full breakdown is in [demo/results/summary.md](demo/results/summary.md).

## Back of the envelope

Everything in this section starts from the measured run above. Projections are marked as projections.

**Where the 45% comes from.** Routing did the heavy lifting: 27 of 50 prompts (54%) were judged easy and served by a cheaper model, which removed 34 points of the bill. Cache did the rest: 5 of 50 prompts (10%) were repeats and cost nothing, another 11 points. Per request, the direct leg averaged $0.0052 and the slice leg $0.0028.

**What it means for a team (projection).** At the same easy-to-hard mix, a team spending $8,000 a month on AI keeps about $3,600 of it. Your mix will differ. A team that only sends hard prompts saves less; a team running bulk jobs with repeats saves more.

**What the gateway costs to run.** Production is one `t4g.small` instance. At the on-demand rate at the time of writing (about $0.017 an hour) that is about $12 a month for the box, and it runs everything: gateway, Postgres, Redis, Caddy, Prometheus, Grafana, and the static site. At a 45% savings rate the box pays for itself once a team spends about $27 a month on AI. The ECS Fargate stack it replaced (a task behind a load balancer with Multi-AZ RDS) metered roughly $3 to $5 a day sitting idle, which is over $100 a month for a project between demos.

**What a routing decision costs.** Every auto-routed request needs one judge decision. A rented judge (Haiku) is a short call, a few hundred tokens in and a handful out, so a fraction of a cent each, but it scales with traffic and adds a network round trip. The LoRA judge trained in this repo now makes that decision on the box for $0 per call, in 259 to 365 ms on CPU (133 ms was the GPU benchmark on a Colab T4). Haiku is the fallback when the local judge is down or unsure. It trained in 75 seconds on that free T4.

**Why the cache is nearly free.** A hit is one Redis lookup and no provider call. The key hashes the full request body except stream and metadata, so two prompts only collide when they would have produced the same answer anyway.

**Why the agent loop cannot overspend.** Before each escalation it estimates the cost of the next rung as an upper bound, and it stops when that bound would cross the ceiling. The estimate being an upper bound is the whole trick: the ceiling is never crossed, at the price of occasionally stopping one rung early.

## System design

### Request path

```
   client                              slice                              providers
 -----------      +----------------------------------------------+      ------------
  Anthropic       |  auth          budget         cache          |       Anthropic
 /v1/messages     |  slk_live_     guard          Redis          |       (your key)
      or     ----->  fail closed   upper bound    hit -> return  |  --->  OpenAI
  OpenAI          |                                              |       Google Gemini
 /v1/chat/        |  judge -> router  ---->   agent loop         |       NVIDIA NIM
 completions      |  llama.cpp, local, free   try, check,        |
                  |  Haiku is the fallback    escalate ladder    |
                  |  pin > rule > auto                           |
                  +----------------------------------------------+
                        |             |               |
                        v             v               v
                   PostgreSQL       FAISS         RAGAS sample
                   log (fire        judge hint    ~5% of routed
                   and forget)      (auto path)   down answers
                        |
                        v
                   SSE ----> live dashboard        alerts ----> email
```

1. A request enters as Anthropic Messages JSON on `/v1/messages` or OpenAI chat JSON on `/v1/chat/completions`.
2. Auth resolves the slice key to an account and fails closed on any doubt.
3. The budget guard rejects the request with a 429 if the account is over its monthly cap.
4. The cache is checked next, and a hit returns immediately with an `x-slice-cache: hit` header, never touching a provider.
5. The router picks a served model in precedence order pin, then rule, then the judge on the auto path, and the judge is free to route an easy prompt down to a cheaper model.
6. On the auto-routed-down, non-streaming path the agent loop runs, escalating up the model ladder until an answer passes or a cost ceiling is reached.
7. The chosen adapter calls the provider: Anthropic with your `x-api-key`, the others with the server key.
8. After the response is sent, logging, the dashboard SSE publish, RAGAS sampling, and Prometheus recording all happen in the background.

### The three routing layers

Routing precedence is fixed: **pin, then rule, then auto.**

- A **pin** is a per-account instruction to always serve a given model. It wins over everything.
- A **rule** is a team switch rule, for example "route lint fixes to Haiku". Rules are enforced even when auto-routing is off.
- **Auto** is the judge. It reads the prompt, plus a semantic hint from FAISS (the nearest past prompts for that team and what they were routed to), and answers easy or hard. Easy goes down the ladder, hard stays on the requested model.

The judge is a component with a contract, not a specific model. Production runs the LoRA judge from [colab/](colab/): a Qwen2.5-0.5B fine-tune trained on 728 labeled rows of what the live router actually did (90/10 split), scoring 92% on 100 unseen prompts against a 54% majority baseline. In a paired RAGAS comparison against the live router it disagreed on 8 answers, with answer relevancy of 0.89. Haiku is the fallback, and a NIM open model plugs in by config.

### The local judge

The judge is a merged Qwen2.5-0.5B LoRA, converted to GGUF and quantized to Q4_K_M, 379 MB. The weights live in a private versioned S3 bucket and the box fetches them at boot. It is served by a llama.cpp server that runs as a compose service called `judge` next to the gateway, with a 640 MB memory cap, no published ports, and a health check; on the `t4g.small` box (2 arm64 CPUs, 2 GB RAM) it uses about 260 MB. On each auto-routed request the gateway calls the judge first with the exact training system message, `max_tokens` 3, temperature 0, and a 2 second timeout, and accepts only `easy` or `hard`. Anything else, an error, or the container being down falls back to Haiku, then to `hard`. On real routed traffic the local judge answers in 259 to 365 ms warm (about 860 to 970 ms on the first call after a restart), against 672 to 766 ms for the Haiku fallback; the 133 ms figure was the GPU benchmark on a Colab T4. Every routed response carries an `x-slice-judge: <source>:<ms>` header, where source is `local`, `fallback`, or `none`. Clients cannot reach the judge directly: a request for a `slice/` model gets the unknown-model 400.

### The agent loop

Only auto-routed-down, non-streaming requests enter the loop. It tries the cheap model, checks the answer (truncated answers count as failures), and escalates one rung up the cross-provider ladder if the check fails. A dead provider is skipped and the ladder continues. Before each rung it compares an upper-bound cost estimate against the ceiling and stops if the next rung would cross it. NeMo Guardrails wraps the loop with self-check rails on input and output.

### Data and background work

- **PostgreSQL** is the record book: every request with tokens and cost, accounts, hashed keys, rules, eval scores, scanner findings. Logging is fire and forget.
- **Redis** is the fast path: response cache, live monthly spend counters, and per-account rate limits. All of it fails open.
- **FAISS** holds past prompts as vectors, one index per team, built offline by [scripts/](scripts/) and read by the judge on the auto path.
- **RAGAS** scores about 5% of routed-down answers out of band. A RAGAS failure never touches a request.
- **LangSmith** traces agent steps when a key is set and is a no-op otherwise.
- **Prometheus** scrapes `slice_*` counters and histograms from `/metrics`; **Grafana** shows them.
- **SSE** pushes to the dashboard the moment a request finishes. No polling.

### Security model

- **Login** is the GitHub device flow: no password ever typed into a terminal, nothing stored but the GitHub identity.
- **Slice keys** (`slk_live_...`) are stored as SHA-256 hashes, tied to one account, revocable from the dashboard.
- **Provider keys**: Anthropic always uses the caller's own `x-api-key`, forwarded and never stored. OpenAI, Gemini, and NIM use server keys held in AWS Secrets Manager.
- **Fail closed on auth, fail open on availability.** A bad, missing, or revoked key is a 401 and an unreadable key store is a 503. A down Redis is skipped and traffic flows.
- **Writes need auth**, and through MCP they need a person. An MCP write tool only proposes a change; the gateway emails the account owner an approve link and a reject link, and only the approval applies it. Links are one use, expire in ten minutes, and carry a random token stored only as a hash.
- **The AWS scanner** uses a read-only IAM role created by a one-click CloudFormation template in the user's account, and only ever reads.
- **What slice sees.** What your tool sends to the model, the same text the provider gets. Per request it logs model, tokens, cost, status, latency, and team, and caches responses for `CACHE_TTL_SECONDS` (3600 by default). Prompt text is not stored. Only if you self-host and set `RAG_STORE_PROMPTS=true` (off by default, and off on sliceapp.dev) does slice keep the first 4,000 characters of each prompt (`prompt_text`, for the RAG index). Eval rows hold scores, not text. No other prompt or answer text is kept.
- **What slice never touches.** Your repo, your machine, your environment variables. Provider keys are forwarded, never stored. The AWS role makes eleven read calls (`list_buckets`, `get_bucket_acl`, `get_bucket_policy_status`, `get_public_access_block`, `get_bucket_encryption`, `describe_security_groups`, `describe_volumes`, `describe_instances`, `list_users`, `list_attached_user_policies`, `get_cost_and_usage`) and never `get_object` or `list_objects`. It reads settings and the bill, not files or secrets.

### When something breaks

| What breaks | What happens |
|---|---|
| Local judge is down, or slower than `LOCAL_JUDGE_TIMEOUT_SECONDS` (2) | The Haiku judge answers instead. |
| Both judges fail | The verdict is "hard", so the model you asked for answers. No error. |
| Redis is down | Traffic still flows. **Cache:** every request is a miss and nothing is saved. **Rate limit:** not applied. **Budget cap:** not applied, and spend during the outage is never added to the budget counter. Logging in needs Redis, so it answers 503. |
| Routing rules can't load | The last known rules stay in use, and slice tries again every `RULES_REFRESH_SECONDS` (30). If none have loaded since startup, no rules apply. |
| Guardrails, eval scoring, or RAG fail | That step is skipped and the request goes on. |
| Slice key is missing, wrong, or revoked | 401. A revoked key can work for up to `AUTH_KEY_CACHE_SECONDS` (30) more. |
| Key store (Postgres) can't be read | 503. A key used in the last 30 seconds still works. If Postgres was already down when the gateway started, every key gets a 401 until the gateway is restarted. |
| Provider times out | 502. slice waits 10 seconds to connect, then up to 120 seconds with no data. In the agent loop a timeout counts as a failed try, and the next model is tried. A stream that breaks partway just ends early. |
| The gateway itself is down | Your calls fail. |

The hosted service is one box with no failover, so when it is down, calls through it fail until it is back. To go around it, unset `ANTHROPIC_BASE_URL`, `ANTHROPIC_API_KEY`, and `ANTHROPIC_AUTH_TOKEN`, and your tools talk straight to Anthropic again. While Redis is down nothing caps your spend, so keep a spending limit at the provider too.

### Where it runs

```
                   Route 53                    GitHub Actions (CI: pytest, Postgres 16, Redis 7)
                      |                        Docker buildx (linux/arm64) -> ECR
   sliceapp.dev  api.sliceapp.dev  grafana.sliceapp.dev
                      |
        +-------------v----------------------------------+
        |  EC2 t4g.small (arm64), reached over SSM, no SSH |
        |                                                   |
        |  Caddy (TLS, static site, reverse proxy)          |
        |    -> gateway (FastAPI)  -> Postgres  -> Redis    |
        |    -> Grafana            <- Prometheus            |
        +---------------------------------------------------+
                      |
              nightly Postgres backups -> S3
              secrets -> AWS Secrets Manager
```

One box, one `docker compose` file, all of it defined in Terraform under [infra/](infra/). Deploys are deliberate: build the arm64 image, push to ECR, pull on the box over SSM, `docker compose up -d gateway`. CI runs the full test suite on every push but does not deploy; a green suite is a gate, not a trigger.

The same image runs on Kubernetes. [k8s/](k8s/) holds a kind cluster config and kustomize manifests with a horizontal pod autoscaler, and under load it scaled from 2 to 4 replicas. That is the demo path for the orchestrated setup; the single box is the live path, because a `t4g.small` does not need an orchestrator.

## Agents in slice

slice has three small LangGraph graphs. LangGraph runs the steps. The models do the thinking.

| Graph | File | Steps | Job |
|---|---|---|---|
| Router | `app/router.py` | pin, rule, retrieve, judge, decide | Picks the model to serve. |
| Agent loop | `app/agent/loop.py` | try, check, decide, in a circle | Tries the cheap model first and climbs only when the answer fails. |
| AWS scanner | `app/scanner/graph.py` | supervisor, eight workers, collector | Runs the eight AWS checks at the same time: four security checks and four cost-waste checks. |

The scanner is the multi-agent one in the classic sense: a supervisor fans out to eight check workers that run in parallel, and a collector merges the results. If one worker fails, the other seven still finish.

**Which requests enter the loop.** Only easy ones. The judge said easy, the router sent the request down to the cheap model (`ROUTE_EASY_MODEL`), and the request is not streaming. A hard request skips the loop and goes straight to the model the client asked for. Pins, rules, cache hits, and streams skip it too.

**The three steps.**

1. **Try.** Send the prompt to the current model.
2. **Check.** Grade the answer. A provider error, an empty answer, or a cut-off answer fails at once, with no model call. Otherwise one small model (`AGENT_CHECK_MODEL`, Haiku by default) reads the prompt and the answer and replies with one word: pass or fail.
3. **Decide.** On a pass, serve the answer. On a fail, climb one rung. The loop stops when the attempt cap is hit (3 by default), the ladder runs out, or the next rung could cross the cost ceiling. It then serves the best answer it has.

**The ladder.** The ladder is a list of models, cheap to strong, across all four providers. It is set by `AGENT_LADDER`. The default is:

| Rung | Provider | Model |
|---|---|---|
| 1 | NVIDIA NIM | `nvidia/nemotron-3-super-120b-a12b` |
| 2 | OpenAI | `gpt-5.6-terra` |
| 3 | Google | `gemini-3.8-flash` |
| 4 | Anthropic | `claude-sonnet-5` |

Every rung does the same job: answer the prompt. No rung checks another. The model the client asked for is always the last rung, and it is added if it is not on the list. If the cheap model is on the ladder, the loop climbs from the rung above it. If it is not, the loop goes straight to the last rung. All four providers are proven live through the gateway.

**Two judges, two moments.** slice uses an LLM as a judge in two places. The router judge sorts every auto-routed request easy or hard before the loop runs. It is the trained Qwen judge from [colab/](colab/), served locally by llama.cpp on the box for $0 per call in 259 to 365 ms, with Haiku as the fallback. The checker judge sits inside the loop and grades each answer pass or fail. One judges the question, the other judges the answer.

**Why it cannot overspend.** Before each climb the loop estimates the next attempt's cost as an upper bound and stops if that would cross the per-request ceiling ($0.25 by default). The checker's own cost counts toward the ceiling too. A dead provider counts as a fail, so the loop moves on to the next rung. If the check call itself breaks, the answer is accepted, so a broken checker can never block traffic or climb forever. NeMo Guardrails wraps the loop with self-check rails on input and output.

**What gets logged.** Each attempt writes one log line with the rung, the check result, and the spend so far. The request row stores how many attempts it took, and the response carries an `x-slice-agent` header, for example `pass:1` or `esc:2:<model>`.

This is a ladder, not a council. The models are tried in order, one at a time, and the expensive one runs only when the cheap ones fail. A version where all four work on one request together and a coordinator merges the result is a larger build kept for later.

## Tools, and why each one

| Layer | Tool | Why this one |
|---|---|---|
| Gateway | FastAPI, uvicorn, httpx | Async proxy that streams responses and hangs background work off them. Python, so the agent stack lives in the same process. |
| Routing and agent | LangGraph | The pin/rule/auto router and the try/check/escalate loop are each a small state graph. LangGraph runs the steps; the models do the thinking. |
| RAG | FAISS, sentence-transformers | Per-team index of past prompts gives the judge a semantic hint. Free, local, and the right size for this data. |
| Judge | LoRA Qwen2.5-0.5B (Q4, llama.cpp), Haiku, NIM open models | Swappable by config. The Qwen2.5-0.5B LoRA (Q4_K_M, llama.cpp) runs in production, with Haiku as the fallback. |
| Eval | RAGAS, LangChain | Scores a sample of routed-down answers for relevancy, out of band, and benchmarks judges against each other. |
| Safety | NeMo Guardrails | Self-check rails around the agent loop, scoped to what a gateway faces: prompt injection against the routing judge and checker, and leaks of gateway internals. Content moderation stays with the provider. |
| Tracing | LangSmith | Optional LangChain tracing, a no-op when unset. |
| Data | PostgreSQL, Redis | Postgres logs every request and holds accounts and keys; Redis holds cache, budgets, and rate limits. |
| Providers | Anthropic, OpenAI, Google Gemini, NVIDIA NIM | Anthropic is the wire format; the others translate. NIM adds open models with free credits. |
| Dashboard | Vue 3, Vite | Single-page app fed by read endpoints and a live SSE stream. |
| Alerts | Resend | Email alerts through Resend, fire and forget. |
| MCP | mcp (FastMCP) | Stdio server exposing spend, rules, recent requests, and eval over HTTP to the gateway. Writes go through email approval. |
| Fine-tuning | Hugging Face PEFT on a Colab T4 | Own judge trained on own logs, free GPU, honest benchmark. |
| Infra | Terraform, Docker, Caddy, AWS (EC2, ECR, S3, Secrets Manager, Route 53, IAM with OIDC, SSM) | One EC2 box behind Caddy with TLS; the ECS stack kept in Terraform for demos. |
| Monitoring | Prometheus, Grafana | `slice_*` counters and histograms scraped from `/metrics`. |
| Orchestration | Kubernetes (kind, kustomize) | Manifests plus HPA, proven locally under load. |
| Scanner | boto3, CloudFormation | Read-only AWS security and cost-waste checks plus Cost Explorer, through a one-click role. |
| CI | GitHub Actions | Full suite against real Postgres and Redis services on every push. |

## What I tried and set aside

Every one of these worked or was a real option. They were set aside for a reason, and each has a way back.

| Decision | What was tried | Why it was set aside | Way back |
|---|---|---|---|
| ECS Fargate, ALB, Multi-AZ RDS | Deployed and verified on the live domain. | About $3 to $5 a day idle. Wrong price for a project that is demoed, not hammered. | The Terraform is still in [infra/](infra/) in its own state. `terraform apply` brings it up in about 20 minutes for a demo; `terraform destroy` puts the meter back to zero. |
| Node and TypeScript (v1) | Eight verified phases, including cross-provider routing and team rules. | The agentic stack I was learning is Python: LangGraph, LangChain, RAGAS. Rebuilding beat translating. | The v2 gateway kept every v1 lesson: per-request cost as a first-class field, the upper-bound budget estimate, rules above the auto-routing gate. |
| Haiku as the only judge | Ran in production, now the fallback. | Renting a decision that my own logs taught a 0.5B model to make on the box for $0. | The LoRA judge is deployed and serves the auto path; Haiku takes over whenever the local judge is down or unsure. |
| Pinecone, pgvector | Considered for the RAG index. | Paid and oversized for this data (Pinecone); one more thing on the database (pgvector). FAISS matches the course material and is free. | Both are a drop-in behind the same retrieval call. |
| WebSockets for the dashboard | Considered. | The dashboard only listens. SSE is simpler and enough. | Not needed. |
| S3 and CloudFront for the site | Planned. | The box was already running Caddy. Zero extra cost, one place to look. | The static site is one folder; a bucket and a distribution would host it unchanged. |
| Azure AI Foundry for fine-tuning | Considered. | A managed button. A free Colab T4 with PEFT shows the actual work. | Nothing to bring back. |
| TensorRT-LLM for the judge | Explored on Lightning AI, $0 spent. | Version pinning on a T4 (0.15.0 is the last with Turing and Qwen2 support) turned a garnish into a project. The judge ships served by llama.cpp on CPU instead. | The merged judge weights are in S3 and the pin is known. A fresh session away if a GPU serving path is ever wanted. |
| Kubernetes in production | Manifests, kind cluster, HPA verified under load. | The live path is one box. Running an orchestrator for one replica proves nothing. | The manifests deploy the same image; EKS is a cluster away. |
| Firebase Auth | Considered as a hosted login. | slice already has GitHub device-flow login and hashed keys. Two auth systems is one too many. | If Google or email login is ever wanted, it goes in as a layer over the existing accounts. |
| WhatsApp alerts | Code complete over Twilio, one-way and two-way. | Twilio's trial blocks live delivery, and a real sender needs Meta business verification. | Upgrade Twilio, or register a WhatsApp Business sender, and it is live. |
| NeMo Agent Toolkit, Gradio, Grok adapter | Looked at. | NAT is a wrapper for later; Gradio overlaps the Vue dashboard; Grok copies the OpenAI format and is minutes to add when someone needs it. | Parked. |

## Lessons that cost me a night

- **`mcp==2.0.0` was a typosquat.** It pulled fake packages and a renamed `FastMCP`. The real package is `mcp>=1.9,<2` and it exposes `mcp.server.fastmcp.FastMCP`. Verify installs with `pip show`, not with a push that happens to go green.
- **A cache key that hashes three fields is not a cache key.** The first version hashed only model, messages, and max_tokens, so two requests with different system prompts could collide. The key now hashes the full body minus stream and metadata.
- **A config folder that is not in the Dockerfile does not exist in production.** Guardrails ran in tests and silently did nothing on the box until `COPY guardrails/ ./guardrails/` went in. The fix was verified by a log line, not a green suite.
- **Tests must not know what month it is.** A test that hardcoded an August date broke at midnight on September 1. It now anchors to the first of the current month on the same UTC clock the route uses.
- **The budget estimate must be an upper bound.** Learned in v1, kept in v2. An average estimate crosses the ceiling on the request that matters.
- **iCloud "optimize storage" will evict your virtual environment.** Six times. The repo lives outside the synced folders now.

## Quickstart

### Path 1: point an existing tool at the hosted gateway

Install the CLI and log in through the GitHub device flow:

```bash
pip install slice-gateway
slice login
```

Inside a clone of this repo you can run the module form instead: `python -m app.cli login`.

Login mints a slice key (`slk_live_...`) and saves it to `~/.slice/config.json`. Point Claude Code, or any Anthropic client, at slice with three variables:

```bash
export ANTHROPIC_BASE_URL=https://api.sliceapp.dev
export ANTHROPIC_API_KEY=sk-ant-api...     # your own Anthropic key
export ANTHROPIC_AUTH_TOKEN=slk_live_...   # your slice key, from slice login
```

`ANTHROPIC_AUTH_TOKEN` goes out as `Authorization: Bearer`, which is where slice reads its key. `ANTHROPIC_API_KEY` stays your own Anthropic key in `x-api-key`, and slice forwards it upstream. Claude Code will print a notice that env auth takes precedence over your claude.ai login while these are set, which is expected; unset the three variables to go back to normal.

The same two headers as raw curl:

```bash
curl https://api.sliceapp.dev/v1/messages \
  -H "Authorization: Bearer $ANTHROPIC_AUTH_TOKEN" \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-sonnet-5","max_tokens":64,"messages":[{"role":"user","content":"hi"}]}'
```

Run `slice use anthropic` (or `openai`, `curl`, `claude-code`) to print the exact lines for your tool. In a repo clone, `python -m app.cli use ...` works the same way.

### Path 2: self-host

1. **Get what you need.** Docker with Compose, a clone of this repo, your own Anthropic API key, and a GitHub account. Compose runs Postgres and Redis for you.

2. **Create a GitHub OAuth App.** Login uses it, and login is how you get a slice key. In GitHub, go to Settings, Developer settings, OAuth Apps. Set the callback URL to `http://localhost:8080/auth/github/callback` and turn on Device Flow.

3. **Fill in `.env`.**

   ```bash
   cp .env.example .env
   ```

   | Setting | Needed? | What it does |
   |---|---|---|
   | `GITHUB_OAUTH_CLIENT_ID` | Required | Lets `slice login` work. Without it, login answers 503. |
   | `GITHUB_OAUTH_CLIENT_SECRET`, `JWT_SECRET` | For the dashboard | Browser sign-in needs both. `JWT_SECRET` is any long random string, such as the output of `openssl rand -hex 32`. |
   | `AGENT_LADDER` | Change it if you only use Anthropic | The template lists Gemini and OpenAI models. Without their keys those tries fail and use up the three attempts, so set it to `claude-haiku-4-5-20251001,claude-sonnet-5`. |
   | `OPENAI_API_KEY`, `GEMINI_API_KEY`, `NIM_API_KEY` | Optional | Only for the providers you want to use. |
   | `ANTHROPIC_API_KEY` | Optional, not in the template | Guardrails and eval scoring use it. Without it they are skipped. Normal calls use the key each caller sends. |
   | `BUDGET_MONTHLY_USD`, `RATE_LIMIT_PER_MIN`, `CACHE_TTL_SECONDS` | Optional | Default to 25, 60, and 3600. |
   | `RESEND_API_KEY`, `ALERT_EMAIL_TO` | Optional | Email alerts. |

   Leave `DATABASE_URL` and `REDIS_URL` alone. Compose sets them. The local Qwen judge is off by default, and the Haiku judge does the routing.

4. **Start it.**

   ```bash
   docker compose up --build
   ```

   The gateway listens on `http://localhost:8080` and applies its own database migrations on startup.

5. **Make your first slice key.** Install the CLI and log in to your own gateway:

   ```bash
   pip install slice-gateway
   slice login --base-url http://localhost:8080
   ```

   Enter the code on the GitHub page it opens. The key and the gateway address are saved to `~/.slice/config.json`, so later `slice` commands use your gateway. If you were logged in to the hosted service, this replaces that login.

6. **Point your tools at it.** This prints the three variables with your address and slice key filled in. Put your own Anthropic key in `ANTHROPIC_API_KEY`.

   ```bash
   slice use claude-code
   ```

7. **Check it works.** `slice init` should print "Logged in as" and your GitHub name. Then, with the three variables set, send a request:

   ```bash
   curl -i http://localhost:8080/v1/messages \
     -H "Authorization: Bearer $ANTHROPIC_AUTH_TOKEN" \
     -H "x-api-key: $ANTHROPIC_API_KEY" \
     -H "anthropic-version: 2023-06-01" \
     -H "content-type: application/json" \
     -d '{"model":"claude-sonnet-5","max_tokens":64,"messages":[{"role":"user","content":"hi"}]}'
   ```

   You should get a 200. Send it again within the hour and the headers should include `x-slice-cache: hit`. Your dashboard is at `http://localhost:8080/dashboard`.

Anyone with a GitHub account can log in to a gateway they can reach, and their OpenAI, Gemini, and NIM calls use your keys. Keep it on a private network. For a quick local try with no login at all, set `AUTH_ENABLED=false` and leave out the `Authorization` header. Never expose a gateway in that mode.

To run it on Kubernetes instead, a kind cluster and kustomize manifests live under [k8s/](k8s/). Create the cluster and the secrets file:

```bash
make -C k8s kind-up kind-load secrets
```

Fill in `k8s/secrets.env`, then deploy and open the port:

```bash
make -C k8s deploy port-forward
```

## Providers and formats

slice speaks the Anthropic Messages format internally, and every adapter translates to and from it. Two inbound formats are accepted:

- **Anthropic Messages** on `POST /v1/messages`, in and out.
- **OpenAI Chat Completions** on `POST /v1/chat/completions`, translated to Anthropic internally and back to OpenAI shape on the way out.

Requests route to one of four upstreams, picked by the model name: `claude-*` to Anthropic, `gpt-*` and o-series to OpenAI, `gemini-*` to Google Gemini, and any `vendor/model` name to NVIDIA NIM. Anthropic always uses your own `x-api-key`. OpenAI, Gemini, and NVIDIA NIM use the server-configured keys (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `NIM_API_KEY`); a request routed to an unconfigured provider gets a clean 401 and never leaves the machine.

## Project layout

```
app/            FastAPI gateway: router, judge, agent loop, adapters, auth, cache, budgets, eval, guardrails, scanner, alerts, dashboard API, CLI
adapters/       Provider adapters: Anthropic, OpenAI, Google Gemini, NVIDIA NIM (under app/)
mcp_server/     Stdio MCP server exposing gateway reads and email-approved rule writes
dashboard/      Vue 3 + Vite single-page dashboard
demo/           Fixed-batch cost demo: runner, prompts, results
colab/          LoRA judge now in production: training notebook, RAGAS comparison against the live router
guardrails/     NeMo Guardrails config and slice-specific rail prompts
migrations/     SQL migrations applied on startup
k8s/            kind cluster config and kustomize manifests
infra/          Terraform for AWS: ECS stack, the EC2 stack that is live, and cross-account onboarding
scripts/        Offline RAG index builder and judge training data prep
website/        Static marketing page
tests/          Test suite
```

## Tests and CI

Run the suite with pytest:

```bash
python -m pytest -q
```

The suite collects 1052 tests. CI is defined in [.github/workflows/ci.yml](.github/workflows/ci.yml): on every push and pull request it spins up PostgreSQL 16 and Redis 7 as services, installs the requirements, applies the schema and migrations through the app's own startup path, and runs the full suite. On a push to main, after the tests pass, a second job builds the arm64 image and pushes it to ECR through GitHub OIDC, with no stored AWS keys. CI does not deploy. The box pulls the image by hand.

## Live

- API: [api.sliceapp.dev](https://api.sliceapp.dev)
- Dashboard: [sliceapp.dev/dashboard](https://sliceapp.dev/dashboard)
- Dashboards: [grafana.sliceapp.dev](https://grafana.sliceapp.dev)
- Site: [sliceapp.dev](https://sliceapp.dev)
- CLI: [slice-gateway on PyPI](https://pypi.org/project/slice-gateway/)

Two hosts, one container. `api.sliceapp.dev` is for tools: the gateway API that Claude Code, the SDKs, curl and the CLI point at. `sliceapp.dev/dashboard` (and `/settings`) is for people: Caddy proxies those paths, the bundle under `/assets`, and the API prefixes the page calls to the same gateway, and serves the static site for everything else. `PUBLIC_BASE_URL` must be the dashboard host, `https://sliceapp.dev`, because the GitHub sign-in callback and the session cookie belong to the origin the browser is on; the api host redirects `/`, `/dashboard` and `/settings` there.
