// Verified dataset for the Models & Agents Spotlight (/models/).
//
// Every metric, parameter count, training step, latency number and dollar cost
// comes directly from the audited local repositories under ~/Projects/ and
// @ansarbuilds on GitHub. Unrun or unlogged items are flagged explicitly rather
// than estimated as fact.
//
// House style: first person, short sentences, plain words, no em dashes.

export const SPOTLIGHT_HERO = {
  kicker: "Models & Agents Spotlight · Local-first AI",
  titleLines: ["Models & Agents", "Spotlight."],
  lede:
    "When general cloud models are too big, too slow, or ask me to send private work off my Mac, I train small specialists of my own and run them locally for $0.",
  ledger: [
    {
      label: "Verified RunPod GPU spend (logged)",
      value: "$21.51",
      note: "$19.06 Hermione + $2.45 Hedwig (plus Sirius v1 budgeted ~$15 to $40)",
    },
    {
      label: "Largest from-scratch model",
      value: "286.7M params",
      note: "Hedwig Flagship · 1x RTX 4090 · 115 min ($1.70)",
    },
    {
      label: "Fastest CPU judgement",
      value: "6.03 ms p50",
      note: "Sirius-YouTube v3 · 32.5 MB int8 ONNX in Rust",
    },
  ],
  counters: [
    {
      value: "$0.00 / mo",
      label: "Ongoing inference cost across all models",
    },
    {
      value: "4",
      label: "Custom model families built or baselined",
    },
    {
      value: "10",
      label: "Models, agents, skills & studies audited",
    },
  ],
};

export const MATRIX_FILTERS = [
  { id: "all", label: "All (10)" },
  { id: "custom", label: "Custom Models (4)" },
  { id: "agent", label: "On-Device Agents & Skills (5)" },
  { id: "study", label: "Empirical Benchmarks (1)" },
];

export const COMPARISON_MATRIX = [
  {
    id: "sirius",
    category: "custom",
    name: "Sirius (Core v3, YouTube v3, Mini, Large)",
    anchor: "#deep-sirius",
    purpose: "Catch ADHD rabbit-hole drift from window titles without blocking helpful tutorials or calling cloud APIs.",
    architecture: "Cross-encoders: bge-small-en-v1.5 (33M x2, 256 tok), MiniLM-L6 (22.7M), bge-base (109M)",
    method: "Qwen3-32B soft-label distillation + 500k hard-negative mining + zero-leakage synthetic KL-replay",
    runtime: "32.5 MB int8 ONNX · Rust ort CPU & browser WASM",
    headline: "91.3% prec / 96.0% rec (231 real windows) · 0 false nudges (SiriusBench)",
    trainCost: "$0.00 v3-local Mac (v1 RunPod budgeted ~$15 to $40, exact invoice unlogged)",
    inferCost: "$0.00 offline",
    status: "v0.3.0-beta shipped · HF WASM live",
  },
  {
    id: "hermione",
    category: "custom",
    name: "Hermione AI (2B v2, 2B + Web v2, 4B)",
    anchor: "#deep-hermione",
    purpose: "Drive all 54 issue, sprint and wiki tools offline on an 8 GB Mac without leaking workspace tickets.",
    architecture: "Qwen3.5-2B (2B params, 8,704 context, 1.32 GB Q4_K_M GGUF) + held-back Qwen3-4B",
    method: "QLoRA (Unsloth + TRL, r=32, alpha=32) on 12,000 synthetic multi-turn conversations + 85% release gate",
    runtime: "Bundled llama.cpp on macOS",
    headline: "95.8% exact / 100% right tools (2B) · 96.7% exact (2B+Web) · 4B held back at 74.8%",
    trainCost: "$19.06 RunPod total ($1.15 v2 on RTX 4090 + 3090; $17.35 v1; $0 Mac MLX test)",
    inferCost: "$0.00 offline",
    status: "v0.4.0 shipped · 2 signed GGUFs on HF",
  },
  {
    id: "hedwig",
    category: "custom",
    name: "Hedwig (13.8M, 97.6M, 286.7M + 3.4M Baby)",
    anchor: "#deep-hedwig",
    purpose: "Build every stage of a modern ChatGPT-style LLM from random weights in pure PyTorch with no Trainer.",
    architecture: "Custom Llama-style decoder (RoPE, RMSNorm, SwiGLU, 4k/8k/16k BPE): 13.8M to 286.7M params",
    method: "From-scratch pretrain (205M tok) -> SFT (71,906 pairs) -> fluency-anchored DPO (52,798 pairs) -> int4",
    runtime: "Pure PyTorch MPS, iPhone Core ML (30/30), browser JS (40/40 parity)",
    headline: "98.3% DPO win-rate (286.7M) · 26x faster on rented GPU than fanless M4",
    trainCost: "$2.45 RunPod total ($0 Mac 13.8M, $0.10 A5000, $0.65 A40, $1.70 RTX 4090)",
    inferCost: "$0.00 offline",
    status: "Shipped · weights & WASM demo on HF",
  },
  {
    id: "padfoot",
    category: "custom",
    name: "Padfoot (Binary Format Specialist)",
    anchor: "#deep-padfoot",
    purpose: "Reverse-engineer unknown .bin/.dat hex samples into verified Kaitai Struct parsers offline.",
    architecture: "Qwen2.5-Coder-1.5B-Instruct (plus 7B baseline tested at 4-bit)",
    method: "20,000 synthetic .ksy/hex pairs + 25 real formats + subprocess compiler verifier (LoRA SFT + GRPO RL queued)",
    runtime: "Local mlx-lm 4-bit + kaitai-struct-compiler subprocess on Mac",
    headline: "100% verifier self-check (500/500 val, 25/25 real) · 0.0% untuned 1.5B & 7B baseline",
    trainCost: "$0.00 spent (Phases 1 to 3 + dry run; Phase 4 est. ~$3.50 to $5.00 on 1x RTX 4090)",
    inferCost: "$0.00 offline",
    status: "Phases 1 to 3 done · Phase 4 queued",
  },
  {
    id: "saywhen",
    category: "agent",
    name: "saywhen",
    anchor: "#deep-saywhen",
    purpose: "Hands-free voice input for terminals and coding agents with no hotkey and zero room-noise triggers.",
    architecture: "MediaPipe face/lip gate + Silero VAD ONNX + Whisper tiny.en / Parakeet TDT 0.6B v2 + Rust cleanup",
    method: "Multimodal visual-audio agreement gate + deterministic CLI vocabulary normalizer + cancelable preview",
    runtime: "Tauri + Rust on-device (Mac & Windows)",
    headline: "34/34 spoken CLI commands cleaned (from 44.1%) · 0% false starts on 56 clips",
    trainCost: "$0.00 (pre-trained open speech & vision weights + Rust rules)",
    inferCost: "$0.00 offline",
    status: "Open source beta v0.3.0",
  },
  {
    id: "jarvis",
    category: "agent",
    name: "Jarvis",
    anchor: "/work/jarvis/",
    purpose: "Score job postings, research companies, audit GitHub repos, and keep memory without pay-per-token bills.",
    architecture: "Local macOS Python daemon + persistent local store + self-enforced 20 calls/day budget guard",
    method: "Tool-using local orchestrator running over existing subscription, audited across two Codex reviews",
    runtime: "Local Mac daemon",
    headline: "20 calls/day self-cap · 23 audit findings fixed · 453 automated tests",
    trainCost: "$0.00",
    inferCost: "$0.00 extra",
    status: "Running daily on my Mac · private repo",
  },
  {
    id: "agent-flight-recorder",
    category: "agent",
    name: "Agent Flight Recorder",
    anchor: "/work/agent-flight-recorder/",
    purpose: "Record agent tool calls, file diffs and test failures locally to pinpoint which earlier edit broke a run.",
    architecture: "Zero-dependency Python recorder + SQLite snapshot diffing + suspect-edit localizer + stdio MCP server",
    method: "Deterministic before/after file snapshotting, side-effect-free ReplayTape, and OTLP trace export",
    runtime: "Local Python + SQLite + local web timeline",
    headline: "5/5 failure-localization reference cases · 23 tests · 0 runtime dependencies",
    trainCost: "$0.00",
    inferCost: "$0.00 local",
    status: "Open source on PyPI (flightrecorder-ai)",
  },
  {
    id: "skills",
    category: "agent",
    name: "StoryEra & Site Recon (Agent Skills)",
    anchor: "/work/storyera/",
    purpose: "Give Codex and Claude Code cited novel-continuity auditing (StoryEra) and forensic web motion inspection (Site Recon).",
    architecture: "Instruction-only SKILL.md playbooks + Python continuity report grader + 3-profile Playwright extractor",
    method: "Structured evidence ledgers separating verified facts from inference, with zero direct manuscript edits",
    runtime: "Codex & Claude Code + local Python / Node",
    headline: "53-chapter novel audit + 26 grader checks (StoryEra) · 3 browser profiles & 80+ animations logged (Site Recon)",
    trainCost: "$0.00",
    inferCost: "$0.00 extra",
    status: "StoryEra public · Site Recon private",
  },
  {
    id: "ai-digital-double",
    category: "agent",
    name: "AI Digital Double",
    anchor: "#lab-agents",
    purpose: "Test whether an AI coding agent driving Blender over MCP can build a cursor-tracking 3D head from phone video.",
    architecture: "Claude Code + Blender 5.2 MCP + KeenTools FaceBuilder + Apple Object Capture + Brush 0.3 + Three.js",
    method: "12 iterative human-reviewed stages (~6 hours), measuring skull/ear geometry in Python to regrow 160k hair strands",
    runtime: "Local M4 Mac -> 8 MB WebGL GLB",
    headline: "1.4 mm scan alignment · 2.5 mm ear clearance across 160k strands · 12 stages logged",
    trainCost: "$0.00",
    inferCost: "$0.00 static WebGL",
    status: "Documented 12-stage study · private repo",
  },
  {
    id: "studies",
    category: "study",
    name: "Local Empirical Model Studies (4 Benchmarks)",
    anchor: "#deep-studies",
    purpose: "Measure when small local models or rules beat 7B models, and audit published AI benchmarks on one 16 GB Mac.",
    architecture: "Analytics Assistant (Rules vs qwen2.5:7b), Jev (2B vs 7B), PRH-JEPA (6 LLMs on WIT-1024), REA (45+18 runs)",
    method: "Held-out question sets, calibration checks, outlier ablations and cost-per-run instrumentation",
    runtime: "16 GB M4 Mac (Ollama, MLX, PyTorch, MCP)",
    headline: "2B beats 7B by +16 pts at 5x speed (Jev) · Rules tie 7B 8/10 at 1 ms vs 6.2 s · -35% PRH clip uncovered",
    trainCost: "$0.00",
    inferCost: "$0.00 local",
    status: "3 public repos + 4 technical reports",
  },
];

// Real 1,500-step M4 MPS training loss trace from ~/Projects/sirius/out/ft.log
// (sampled every 100 steps from step 50 to 1500, 24,000 rows, 551s total).
export const SIRIUS_MPS_LOSS = [
  { step: 50, loss: 0.233, sec: 17 },
  { step: 150, loss: 0.113, sec: 52 },
  { step: 250, loss: 0.101, sec: 90 },
  { step: 350, loss: 0.069, sec: 132 },
  { step: 450, loss: 0.058, sec: 170 },
  { step: 600, loss: 0.050, sec: 222 },
  { step: 750, loss: 0.046, sec: 272 },
  { step: 900, loss: 0.036, sec: 327 },
  { step: 1050, loss: 0.027, sec: 384 },
  { step: 1200, loss: 0.028, sec: 437 },
  { step: 1350, loss: 0.030, sec: 495 },
  { step: 1500, loss: 0.026, sec: 551 },
];

// Real window judgements tested in ~/Projects/sirius/docs/MODEL.md
export const SIRIUS_LIVE_CASES = [
  {
    goal: "File my 2026 taxes",
    window: "Chrome | How to fill out Form 1040 | youtube.com",
    router: "Sirius-YouTube v3",
    rhScore: 2,
    verdict: "ON_TASK",
    action: "Stays completely silent",
  },
  {
    goal: "File my 2026 taxes",
    window: "Chrome | Top 10 Craziest Tax Evaders in History | youtube.com",
    router: "Sirius-YouTube v3",
    rhScore: 96,
    verdict: "RABBIT_HOLE",
    action: "Starts 2-min dwell timer -> calm check-in",
  },
  {
    goal: "Develop software app",
    window: "Chrome | Week in the Life AI Engineer at Amazon (AWS) | youtube.com",
    router: "Sirius-YouTube v3",
    rhScore: 99,
    verdict: "RABBIT_HOLE",
    action: "Catches productive-procrastination keyword trap",
  },
  {
    goal: "Fix the login bug",
    window: "1Password | Unlock vault | local",
    router: "Sirius-Core v3",
    rhScore: 1,
    verdict: "ON_TASK",
    action: "0% utility false alarms (untuned MiniLM flagged 94%)",
  },
];

export const DEEP_DIVE_MODELS = [
  {
    id: "sirius",
    category: "custom",
    tag: "CUSTOM MODEL · DUAL INT8 ONNX",
    metaRight: "6.03 MS P50 · 32.5 MB X2",
    name: "Sirius",
    status: "Shipped in v0.3.0-beta · Live browser WASM Space · Repo private",
    summary:
      "Two 33M cross-encoders (bge-small-en-v1.5, 32.49 MB int8 ONNX, 256-token window): Sirius-Core v3 for apps, tabs and SNIPPET text, and Sirius-YouTube v3 for tutorials vs. entertainment. Hot-swappable with Sirius-Mini (22.0 MB) and Sirius-Large (105.2 MB).",
    why:
      "Website blockers only know domains: blocking youtube.com kills Form 1040 tutorials along with distractions. Off-the-shelf MiniLM and bge-small got fooled by shared keywords (61.6% precision) and falsely flagged 94% of utility windows like 1Password. Calling a cloud LLM on every tab switch breaks privacy, battery and cost.",
    previewKind: "sirius-sim",
    mediaNote: "Interactive replay of tested window judgements from docs/MODEL.md. Dedicated screen-recording MP4 queued.",
    shots: [
      { src: "/shots/sirius/drifting-dark.webp", alt: "Sirius detecting focus drift on macOS" },
      { src: "/shots/sirius/check-in.webp", alt: "Sirius gentle check-in card with jump-back action" },
    ],
    lineage: {
      nodes: [
        { id: "wikidata", label: "CC0 WIKIDATA + TEMPLATES", type: "source", desc: "100k train + 10k val trails across 52 disjoint goal families, zero personal browsing history." },
        { id: "selfcheck", label: "ANTI-LEAKAGE CHECK", type: "gate", desc: "selfcheck.py verifies zero goal-family or template overlap across train (40), val (12) and SiriusBench (26)." },
        { id: "teacher", label: "QWEN3-32B + 500K MINE", type: "teacher", desc: "RunPod 48 GB MIG RTX PRO 6000 distilled 31,660 hard rows in v1; v3-local added 12k Core + 4k YT synthetic + KL-replay on M4." },
        { id: "crossenc", label: "33M CROSS-ENCODER", type: "train", desc: "Joint attention across Goal + NOW + PREV1..3 windows (256 tokens), outputting ON_TASK, BORDERLINE and RABBIT_HOLE probabilities." },
        { id: "gate", label: "231-WINDOW GATE", type: "gate", desc: "eval_v3_gate.py at rh_threshold=0.81: must pass >=88% precision, >=85% recall and <=3 false nudges before promotion." },
        { id: "onnx", label: "RUST ORT + WASM", type: "runtime", desc: "Quantized int8 ONNX (32.49 MB, 98.4% PyTorch parity) running in 6.03 to 7.08 ms p50 on M4 CPU with zero network calls." },
      ],
      edges: [
        ["wikidata", "selfcheck"],
        ["selfcheck", "teacher"],
        ["teacher", "crossenc"],
        ["crossenc", "gate"],
        ["gate", "onnx"],
      ],
    },
    chartTabs: [
      {
        id: "progression",
        label: "v2 vs v3 Real Windows (231)",
        caption: "Locked 231-window Mac benchmark (95 ON_TASK, 37 BORDERLINE, 99 RABBIT_HOLE) at threshold 0.81.",
        kind: "bars",
        unit: "%",
        max: 100,
        gate: { value: 88, label: "88% precision gate" },
        series: [
          { label: "Untuned MiniLM (SiriusBench)", value: 61.6, tone: "muted", detail: "61.6% RH precision · 94% utility false alarms" },
          { label: "Sirius v2 (231 real windows)", value: 66.2, tone: "muted", detail: "66.2% precision · 43.4% recall (11 false nudges)" },
          { label: "Sirius v3-local Core ($0 Mac)", value: 92.2, tone: "accent", detail: "92.2% precision · 96.0% recall (2/95 false nudges)" },
          { label: "Sirius v3 Dual Router (Shipped)", value: 91.3, tone: "accent", detail: "91.3% precision · 96.0% recall · 94.9% SiriusBench recall (0 FP)" },
        ],
      },
      {
        id: "loss",
        label: "1,500-Step M4 MPS Loss",
        caption: "Measured training loss from out/ft.log (24,000 rows on Apple M4 MPS, 551 seconds total, $0.00).",
        kind: "line",
        points: SIRIUS_MPS_LOSS,
      },
      {
        id: "sizes",
        label: "Lineup Latency & False Nudges",
        caption: "Measured across 300 real recorded Mac trails (1.9 active hours) and int8 ONNX M4 CPU benchmarks.",
        kind: "bars",
        unit: " ms",
        max: 30,
        series: [
          { label: "Sirius-Mini (22.7M · 22.0 MB)", value: 4.6, tone: "muted", detail: "4.60 ms local ONNX (1.66 ms Python) · 3.16 false nudges / 2h" },
          { label: "Sirius-YouTube v3 (33M · 32.5 MB)", value: 6.03, tone: "accent", detail: "6.03 ms p50 CPU · 89.7% on 174-video helpful_bench.json" },
          { label: "Sirius-Core v3 (33M · 32.5 MB)", value: 7.08, tone: "accent", detail: "7.08 ms p50 CPU · 0.00 false nudges / 2h (default app brain)" },
          { label: "Sirius-Large (109M · 105.2 MB)", value: 27.04, tone: "muted", detail: "27.04 ms local ONNX · 98.1% SiriusBench recall, 4.21 FN / 2h" },
        ],
      },
    ],
    costs: {
      local: "$0.00 (shipped v3-local Core + YouTube trained on M4 MPS in ~10 min)",
      cloud: "~$15 to $40 budgeted (v1 RunPod 48 GB MIG RTX PRO 6000 Qwen3-32B run; exact invoice not logged in repo)",
      inference: "$0.00 / yr on Mac CPU (vs ~$27/yr at ~1,500 cloud mini-LLM checks/day)",
      cloudPct: 38,
    },
    links: [
      { label: "Try WASM demo on Hugging Face", href: "https://huggingface.co/spaces/ansarbuilds/sirius-demo", primary: true, external: true },
      { label: "Sirius-Core weights", href: "https://huggingface.co/ansarbuilds/Sirius-Core", external: true },
      { label: "Case study", href: "/work/sirius/" },
      { label: "Repo private", locked: true },
    ],
  },
  {
    id: "hermione",
    category: "custom",
    tag: "CUSTOM MODEL · QLORA GGUF",
    metaRight: "95.8% TO 96.7% EXACT · 1.32 GB",
    name: "Hermione AI",
    status: "Shipped in v0.4.0 · 2 signed GGUFs on Hugging Face",
    summary:
      "Two Qwen3.5-2B QLoRA specialists quantized to 1.32 GB 4-bit Q4_K_M GGUF (8,704-token context): Hermione AI 2B across all 54 workspace tools, and Hermione AI + Web 2B adding web_search and read_web_page.",
    why:
      "Hermione keeps your board, sprints and wiki as one local file on your Mac. Sending private tickets to a paid cloud API defeated the whole point, while stock Qwen3.5-2B got only 42.5% of unseen multi-tool requests right across 54 workspace tools.",
    previewKind: "video",
    video: {
      src: "/p/hermione/film.mp4",
      poster: "/p/hermione/poster.jpg",
      duration: "01:00",
      title: "Hermione 60-second launch film",
      secondarySrc: "/p/hermione/loop.mp4",
      secondaryLabel: "Workspace loop",
    },
    lineage: {
      nodes: [
        { id: "schema", label: "54 TOOL SCHEMAS", type: "source", desc: "pnpm ai:schema exports 7 always-on core tools plus keyword-routed tool groups, halving prompt length." },
        { id: "synth", label: "12K SYNTHETIC CONVS", type: "factory", desc: "generate_dataset.py builds multi-turn requests, follow-ups, corrections, look-before-answering reads and clarifying refusals." },
        { id: "qlora", label: "UNSLOTH QLORA", type: "train", desc: "Qwen3.5-2B trained with rank 32, alpha 32, lr 2e-4, packed 8,704-token sequences on 1x RTX 4090 / 3090 (~1 hr each)." },
        { id: "gate85", label: "85% RELEASE GATE", type: "gate", desc: "240 unseen workspace requests. 2B (95.8%) and 2B+Web (96.7%) passed; Qwen3-4B scored 74.8% and was held back automatically." },
        { id: "sign", label: "ED25519 + GGUF", type: "runtime", desc: "Merged to Q4_K_M (1.32 GB), SHA-256 signed with Hermione's Ed25519 key, and served offline via bundled llama.cpp." },
      ],
      edges: [
        ["schema", "synth"],
        ["synth", "qlora"],
        ["qlora", "gate85"],
        ["gate85", "sign"],
      ],
    },
    chartTabs: [
      {
        id: "exact",
        label: "Held-Out Exact Match (240)",
        caption: "Scored on 240 unseen requests with different people, statuses and issue keys. 85% exact match required to ship.",
        kind: "bars",
        unit: "%",
        max: 100,
        gate: { value: 85, label: "85% release gate" },
        series: [
          { label: "M4 Mac MLX tail-LoRA ($0 test)", value: 22.5, tone: "muted", detail: "22.5% exact (65% right tool) · tail-only 256-token gradients overfit after step 400" },
          { label: "Qwen3.5-2B base (untrained)", value: 42.5, tone: "muted", detail: "42.5% exact · 71.2% right tools (52.1% on +Web set)" },
          { label: "Hermione 4B (held back)", value: 74.8, tone: "warn", detail: "74.8% exact · blocked by 85% gate due to chat-template parser misses" },
          { label: "Hermione AI 2B v2 (shipped)", value: 95.8, tone: "accent", detail: "95.8% exact (+53.3 pts) · 100.0% right tools · ~$0.60 on RTX 4090" },
          { label: "Hermione AI + Web 2B v2 (shipped)", value: 96.7, tone: "accent", detail: "96.7% exact (+44.6 pts) · 99.2% right tools · ~$0.55 on RTX 3090" },
        ],
      },
      {
        id: "categories",
        label: "Per-Skill Breakdown (500-row v1)",
        caption: "Exact tool + argument accuracy by task category from ml/out/runs/hermione-2b/trained.json.",
        kind: "bars",
        unit: "%",
        max: 100,
        series: [
          { label: "Move, Assign, Summarize & Navigate", value: 100.0, tone: "accent", detail: "42/42 move · 28/28 assign · 21/21 summarize · 18/18 navigate" },
          { label: "User Corrections (follow-up fix)", value: 100.0, tone: "accent", detail: "17/17 exact (up from 6/17 on base Qwen3.5-2B)" },
          { label: "Search & Filter Queries", value: 94.9, tone: "accent", detail: "37/39 exact (up from 20/39 on base model)" },
          { label: "Compound Multi-Tool Requests", value: 84.2, tone: "accent", detail: "16/19 exact (up from 3/19 on base model)" },
          { label: "Relative Due Dates ('in 3 weeks')", value: 60.0, tone: "warn", detail: "9/15 exact · documented slip (1 to 2 day calendar offset)" },
        ],
      },
    ],
    costs: {
      local: "$0.00 (8k-row generator + M4 MLX tail-LoRA diagnostic run at 3.5 GB peak RAM)",
      cloud: "$19.06 total RunPod GPU spend ($17.35 v1 across A40/L40S/H100 + ~$1.15 v2 on RTX 4090 & RTX 3090)",
      inference: "$0.00 / mo offline via bundled llama.cpp (app + model Claude Code build cost logged separately at $271.31)",
      cloudPct: 48,
    },
    links: [
      { label: "Models on Hugging Face", href: "https://huggingface.co/ansarbuilds/hermione-models", primary: true, external: true },
      { label: "Technical page & docs", href: "/p/hermione/" },
      { label: "Case study", href: "/work/hermione/" },
    ],
  },
  {
    id: "hedwig",
    category: "custom",
    tag: "FROM-SCRATCH LLM · PURE PYTORCH",
    metaRight: "13.8M -> 286.7M · $2.45 TOTAL",
    name: "Hedwig",
    status: "Open source · Weights, WASM Space & 2 films live",
    summary:
      "A Llama-style decoder LLM written from random numbers in plain PyTorch with no Hugging Face Trainer: custom 4k/8k/16k byte-level BPE, RoPE, RMSNorm, SwiGLU, bf16 SDPA, SFT, fluency-anchored DPO, and 4-bit quantization across Mac, iPhone Core ML (30/30) and browser JS (40/40).",
    why:
      "Fine-tuning teaches you how to steer a model; building from random weights teaches you why it breaks. On my fanless M4 Air I hit thermal throttling, a 4k-vocab split that chopped 'Potter' into 'pot' + 'ter', and a step-300 DPO reward hack that stuffed 'Lily's' into every third word.",
    previewKind: "video",
    video: {
      src: "https://ansarbuilds.dev/hedwig/film/out/hedwig-demo.mp4",
      poster: "/p/hedwig/mac-app.jpg",
      duration: "01:00",
      title: "Hedwig 60-second Remotion launch film",
      secondarySrc: "https://ansarbuilds.dev/hedwig/movie/pip_and_the_lost_key.mp4",
      secondaryPoster: "/p/hedwig/browser-demo.jpg",
      secondaryLabel: "Pip and the Lost Key (84s, written by 286.7M)",
    },
    lineage: {
      nodes: [
        { id: "corpus", label: "1.22 GB CORPUS + BPE", type: "source", desc: "TinyStories + FineWeb-Edu (154,768 docs) + 10 Gutenberg novels tokenized into from-scratch 4k, 8k and 16k BPE." },
        { id: "pretrain", label: "PYTORCH PRETRAIN", type: "train", desc: "20 layers x 1024 width x 16 heads (286.7M knobs, 512 context) reading ~205M tokens on 1x RTX 4090." },
        { id: "sft", label: "71.9K SFT (-100 MASK)", type: "train", desc: "TinyStories-Instruct + 30,000 Grammarly CoEdIT pairs graded strictly on response tokens (val loss 1.438 -> 1.336 -> 1.341)." },
        { id: "dpo", label: "ANCHORED DPO (52.8K)", type: "gate", desc: "Llama-3-style fluency anchor closed the step-300 'Lily's' reward hack and lifted preference win-rate to 98.3%." },
        { id: "int4", label: "INT4 · CORE ML · JS", type: "runtime", desc: "4-bit compression (574.7 MB -> 161.9 MB; 27.8 MB -> 7.9 MB on 13.8M) with 40/40 JS and 30/30 Core ML greedy match." },
      ],
      edges: [
        ["corpus", "pretrain"],
        ["pretrain", "sft"],
        ["sft", "dpo"],
        ["dpo", "int4"],
      ],
    },
    chartTabs: [
      {
        id: "dpo",
        label: "DPO Win-Rate Across Scales",
        caption: "Held-out preference win-rate after Stage 3 fluency-anchored DPO across all three trained model sizes.",
        kind: "bars",
        unit: "%",
        max: 100,
        series: [
          { label: "13.8M Mac Hedwig ($0.00 · M4 Air)", value: 92.5, tone: "muted", detail: "6x384x6 · 4k vocab · ~125M tokens (~9 tok/param) · 7.9 MB int4" },
          { label: "97.6M Cloud Hedwig ($0.65 · 1x A40)", value: 96.7, tone: "accent", detail: "12x768x12 · 8k vocab · ~164M tokens (~1.7 tok/param) · 55.2 MB int4" },
          { label: "286.7M Flagship Hedwig ($1.70 · RTX 4090)", value: 98.3, tone: "accent", detail: "20x1024x16 · 16k vocab · ~205M tokens (~0.7 tok/param) · 161.9 MB int4" },
        ],
      },
      {
        id: "speed",
        label: "M4 Air vs RunPod 26x Speed Race",
        caption: "Same 50 MB pretraining lesson (13.8M parameters, 3,000 steps): fanless M4 thermal throttling vs rented CUDA GPU.",
        kind: "bars",
        unit: " s",
        max: 3600,
        series: [
          { label: "MacBook Air M4 ($0.00 · throttled 66s->110s)", value: 3540, tone: "muted", detail: "3,540 seconds (~59 minutes) · fanless thermal slowdown" },
          { label: "RunPod RTX A5000 ($0.10 · $0.28/hr)", value: 135, tone: "accent", detail: "135 seconds (2.25 minutes) · 26.2x faster after 92s local dry-run" },
        ],
      },
    ],
    costs: {
      local: "$0.00 (13.8M full 3-stage model + 92s dry-runs + 6 lab runs: 26.2M MoE, 3.4M Baby distillation, MLX, SSD streaming, Core ML, French 2.56M)",
      cloud: "$2.45 total RunPod spend ($0.10 RTX A5000 smoke test + $0.65 A40 66 min + $1.70 RTX 4090 115 min)",
      inference: "$0.00 offline in browser JS, iPhone Core ML and Mac PyTorch",
      cloudPct: 9,
    },
    links: [
      { label: "Full interactive story & token X-ray", href: "/work/hedwig/", primary: true },
      { label: "Live demo on Hugging Face", href: "https://huggingface.co/spaces/ansarbuilds/hedwig-demo", external: true },
      { label: "Code on GitHub", href: "https://github.com/ansarbuilds/hedwig", external: true },
      { label: "300M weights", href: "https://huggingface.co/ansarbuilds/hedwig-300m", external: true },
    ],
  },
  {
    id: "padfoot",
    category: "custom",
    tag: "VERIFIER-FIRST MODEL · PHASES 1 TO 3 DONE",
    metaRight: "0.0% BASELINE · 100% VERIFIER",
    name: "Padfoot",
    status: "Phases 1 to 3 complete ($0) · Phase 4 SFT + GRPO RL queued (AB-42) · Repo private",
    summary:
      "An offline binary reverse-engineering specialist (Qwen2.5-Coder-1.5B) that reads 3 to 5 raw hex dumps of an unknown .bin/.dat file, writes a Kaitai Struct (.ksy) parser, compiles it, and proves every byte parses without single-blob cheats.",
    why:
      "Existing AI format tools upload private binaries to cloud APIs, while local coding models cannot align hex byte offsets across samples. On both synthetic validation and 20 real formats (WAV, PNG, ELF, PCAP, GGUF, Quake PAK), untuned Qwen2.5-Coder 1.5B and 7B parsed 0.0%.",
    previewKind: "padfoot-sim",
    mediaNote: "Interactive view of real verifier cases from docs/RESULTS.md. Phase 5 'drop a mystery file' video follows Phase 4 RunPod run.",
    lineage: {
      nodes: [
        { id: "factory", label: "20K FORMAT FACTORY", type: "factory", desc: "factory.py v2 generates 20,000 train + 500 val formats (TLV loops, size expressions, grids, mixed endian + 8% zlib/random UNKNOWN)." },
        { id: "real25", label: "25 REAL BINARIES", type: "source", desc: "20 permissive real formats (bmp, png, wav, elf, pcap, gguf, doom_wad, quake_pak...) + 5 compressed/random payloads held out strictly." },
        { id: "checker", label: "SUBPROCESS VERIFIER", type: "gate", desc: "check.py compiles .ksy via kaitai-struct-compiler in a 5s sandbox, blocks size-eos byte-dump cheats, and computes leaf_score rewards." },
        { id: "baseline", label: "0.0% MLX BASELINE", type: "train", desc: "Measured Qwen2.5-Coder 1.5B and 7B 4-bit locally ($0): 0/45 val and 0/20 real formats parsed; 2-layer SFT+GRPO dry-run verified." },
        { id: "grpo", label: "PHASE 4 SFT + GRPO", type: "runtime", desc: "cloud_train.sh ready for 1x RTX 4090 (~$3.50 to $5.00 est.): LoRA SFT on 20k pairs followed by verifiable GRPO RL using leaf_score." },
      ],
      edges: [
        ["factory", "checker"],
        ["real25", "checker"],
        ["checker", "baseline"],
        ["baseline", "grpo"],
      ],
    },
    chartTabs: [
      {
        id: "baseline",
        label: "Verifier vs Cheat vs Untuned Models",
        caption: "Structured parse rate on factory v2 validation (45 formats) and held-out real binaries (20 formats) from docs/RESULTS.md.",
        kind: "bars",
        unit: "%",
        max: 100,
        series: [
          { label: "Ground-truth .ksy specs (500 val + 25 real)", value: 100.0, tone: "accent", detail: "500/500 val (0.072s/item) & 25/25 real (0.064s/item) · 7/7 unit tests" },
          { label: "size-eos single-blob cheat (parses 100%)", value: 0.0, tone: "warn", detail: "0.0% structured score · check.py blocks untyped byte-dump cheats" },
          { label: "Qwen2.5-Coder-1.5B-4bit untuned (2.53s/item)", value: 0.0, tone: "muted", detail: "0.0% on 45 val & 20 real formats (bailed out with UNKNOWN; 0/10 even forced)" },
          { label: "Qwen2.5-Coder-7B-4bit untuned (16.93s/item)", value: 0.0, tone: "muted", detail: "0.0% on 45 val formats · proves parameter scale alone fails without training" },
        ],
      },
    ],
    costs: {
      local: "$0.00 spent so far (20.5k factory, 25 real-format suite, 1.5B & 7B mlx-lm baselines, and local SFT+GRPO --dry-run)",
      cloud: "$0.00 spent (Phase 4 cloud_train.sh budgeted at ~$3.50 to $5.00 on 1x RunPod RTX 4090)",
      inference: "$0.00 offline 4-bit Mac target",
      cloudPct: 0,
    },
    links: [
      { label: "Repo private (walkthrough on request)", href: "/#contact" },
      { label: "Phase 4 queued (AB-42)", locked: true },
    ],
  },
  {
    id: "saywhen",
    category: "agent",
    tag: "MULTIMODAL ON-DEVICE AGENT",
    metaRight: "34/34 CLEANED · 0% FALSE STARTS",
    name: "saywhen",
    status: "Open source · v0.3.0 beta for Mac and Windows",
    summary:
      "Hands-free voice input for terminals and coding assistants. MediaPipe face/gaze/lip tracking and Silero VAD ONNX must agree before Whisper tiny.en (or Parakeet TDT 0.6B v2) transcribes locally and Rust cleans spoken CLI syntax.",
    why:
      "Every dictation tool I tried forced me to hold a hotkey or listened to the whole room, and raw Whisper turned 'cubectal get pods' and 'dash dash release' into broken shell commands.",
    previewKind: "video",
    video: {
      src: "/p/saywhen/demo.mp4",
      poster: "/p/saywhen/poster.jpg",
      duration: "01:00",
      title: "saywhen 60-second launch film",
      secondarySrc: "/p/saywhen/real-run.mp4",
      secondaryLabel: "Unedited real-time Cursor run",
    },
    lineage: {
      nodes: [
        { id: "cam", label: "MEDIAPIPE FACE GATE", type: "source", desc: "12 to 15 ms per frame on Apple Silicon; 100% facing check and 96.2% closed-mouth rejection. Frames discarded immediately." },
        { id: "vad", label: "SILERO VAD + BUFFER", type: "gate", desc: "2.3 MB silero_vad.onnx paired with a 500 ms pre-roll ring buffer so first words are never clipped (cut-offs 52.9% -> 0%)." },
        { id: "stt", label: "WHISPER / PARAKEET", type: "train", desc: "On-device GPU speech-to-text (87 to 473 ms for 1.5s audio on Whisper tiny.en; Parakeet TDT 0.6B v2 supported)." },
        { id: "clean", label: "RUST CLI CLEANUP", type: "factory", desc: "cleanup.rs maps developer speech ('get stash pot' -> 'git stash pop'), lifting exact CLI match from 44.1% to 34/34 (100%)." },
        { id: "preview", label: "CANCELABLE SEND", type: "runtime", desc: "4 send styles (pause, nod, 'send it', type-only). Cancel with Esc, head shake or 'scratch that'; risky commands warn." },
      ],
      edges: [
        ["cam", "vad"],
        ["vad", "stt"],
        ["stt", "clean"],
        ["clean", "preview"],
      ],
    },
    chartTabs: [
      {
        id: "gates",
        label: "Before vs After Multimodal Gates",
        caption: "Measured on 56 replay clips and 34 spoken developer CLI commands on an Apple Silicon Mac (docs/MEASUREMENTS.md).",
        kind: "bars",
        unit: "%",
        max: 100,
        series: [
          { label: "Spoken CLI exact match: raw Whisper", value: 44.1, tone: "muted", detail: "15/34 commands exact before cleanup.rs" },
          { label: "Spoken CLI exact match: with saywhen cleanup", value: 100.0, tone: "accent", detail: "34/34 commands exact (100%)" },
          { label: "Closed/still mouth rejected by visual gate", value: 96.2, tone: "accent", detail: "96.2% rejected · drops false starts from 36.4% to 0.0%" },
          { label: "Utterances without word cut-offs (56 clips)", value: 100.0, tone: "accent", detail: "0.0% cut-offs (improved from 47.1% intact / 52.9% cut off)" },
        ],
      },
    ],
    costs: {
      local: "$0.00 (local replay harness + pre-trained open Silero VAD, MediaPipe and Whisper/Parakeet models)",
      cloud: "$0.00",
      inference: "$0.00 offline on Mac and Windows (optional cloud cleanup is off by default)",
      cloudPct: 0,
    },
    links: [
      { label: "Code on GitHub", href: "https://github.com/ansarbuilds/saywhen", primary: true, external: true },
      { label: "Interactive preview page", href: "/p/saywhen/" },
      { label: "Case study", href: "/work/saywhen/" },
    ],
  },
  {
    id: "studies",
    category: "study",
    tag: "EMPIRICAL BENCHMARKS · 4 STUDIES",
    metaRight: "16 GB M4 MAC · $0.00",
    name: "Local Model & Agent Benchmarks",
    status: "3 public repositories + 4 reproducible technical reports",
    summary:
      "Four controlled studies run locally on one 16 GB M4 Mac: Rules vs. Qwen2.5-7B over 6 MCP analytics tools, a 2B decision router vs. 7B on 250 tickets (My Take on Jev), a replication audit of Balestriero & LeCun's 2026 PRH-JEPA paper, and an evaluation of REA on 20 programs.",
    why:
      "AI claims are easy to repeat and rare to verify. I wanted hard numbers on when a 1 ms rule engine or a 2B specialist beats a 7B general model, and whether headline paper scores survive outlier checks on one laptop.",
    previewKind: "studies-sim",
    mediaNote: "Interactive comparison across all four published benchmark reports.",
    lineage: {
      nodes: [
        { id: "fixtures", label: "SEEDED TRUTH SETS", type: "source", desc: "Planted grocery anomalies (30 + 10 held-out Qs), 250 support tickets, WIT-1024 embeddings, and 20 target programs." },
        { id: "tools", label: "TYPED MCP TOOLS", type: "factory", desc: "Identical 6 read-only MCP tools shared by Brain A (deterministic rules) and Brain B (local Ollama qwen2.5:7b)." },
        { id: "runs", label: "LOCAL M4 EVALS", type: "train", desc: "All runs executed offline on a 16 GB Apple M4 Mac with locked held-out splits and automated + manual audit." },
        { id: "audit", label: "ABLATION & CALIBRATION", type: "gate", desc: "Checked confidence calibration (7B 68% right when '100% sure'), coordinate clipping (-35% PRH drop), and grader errors (3/18)." },
        { id: "reports", label: "PUBLISHED REPORTS", type: "runtime", desc: "Full HTML/PDF reports and runnable repositories so every chart can be re-scored independently." },
      ],
      edges: [
        ["fixtures", "tools"],
        ["tools", "runs"],
        ["runs", "audit"],
        ["audit", "reports"],
      ],
    },
    chartTabs: [
      {
        id: "headtohead",
        label: "Small Specialists & Rules vs 7B",
        caption: "Held-out accuracy across My Take on Jev (250 tickets) and Analytics Assistant (10 unseen post-fix questions).",
        kind: "bars",
        unit: "%",
        max: 100,
        series: [
          { label: "Jev 2B decision model (5x faster)", value: 80.0, tone: "accent", detail: "80.0% right team (+16 pts over qwen2.5:7b)" },
          { label: "qwen2.5:7b on same tickets", value: 64.0, tone: "muted", detail: "64.0% accuracy · only 68% right when claiming 100% confidence" },
          { label: "Analytics Brain A: Fixed Rules (1 ms)", value: 80.0, tone: "accent", detail: "8/10 held-out (28/30 on v2 dev) · fails loudly instead of guessing" },
          { label: "Analytics Brain B: Local qwen2.5:7b (6.2 s)", value: 80.0, tone: "muted", detail: "8/10 held-out (20/30 on v2 dev) · 6,200x slower, fails quietly" },
        ],
      },
      {
        id: "audits",
        label: "Paper & Tool Replication Audits",
        caption: "Independent findings from My Take on PRH-JEPA (2026) and My Take on REA.",
        kind: "bars",
        unit: "%",
        max: 100,
        series: [
          { label: "PRH-JEPA: Open LLM baselines reproduced", value: 100.0, tone: "accent", detail: "6 of 6 models matched paper table within 0.0012 on WIT-1024" },
          { label: "PRH-JEPA: Qwen2.5-3B score kept without 0.95 clip", value: 65.0, tone: "warn", detail: "-35% score drop once hidden 0.95 coordinate outlier clip is removed" },
          { label: "REA Study: Voluntary tool adoption by agent", value: 24.4, tone: "warn", detail: "11 of 45 runs used REA when optional; forcing it cost 2.3x with 0 accuracy gain" },
        ],
      },
    ],
    costs: {
      local: "$0.00 across all four benchmark suites on one 16 GB MacBook Air M4",
      cloud: "$0.00",
      inference: "$0.00 local Ollama / PyTorch / deterministic rules",
      cloudPct: 0,
    },
    links: [
      { label: "Analytics Assistant repo", href: "https://github.com/ansarbuilds/analytics-assistant", primary: true, external: true },
      { label: "My Take on Jev report", href: "/p/decision-models/report.html" },
      { label: "PRH-JEPA report", href: "/p/prh-jepa/report.html" },
      { label: "REA report", href: "/p/rea-study/report.html" },
    ],
  },
];

export const AGENT_TOOLING_CARDS = [
  {
    id: "jarvis",
    tag: "PERSONAL MAC AGENT · PRIVATE",
    title: "Jarvis",
    stat: "20 / day cap · 453 tests",
    why: "Runs daily on my Mac to score job postings against my profile, research companies, review my GitHub repos, and persist memory at $0 extra API cost.",
    detail: "Two independent Codex security/correctness audits uncovered 23 issues; all 23 were fixed and locked behind 453 Linux + macOS tests.",
    links: [
      { label: "Sample-data demo", href: "/p/jarvis/demo/" },
      { label: "Case study", href: "/work/jarvis/" },
    ],
  },
  {
    id: "agent-flight-recorder",
    tag: "AGENT OBSERVABILITY · PYPI",
    title: "Agent Flight Recorder",
    stat: "5/5 root-cause cases · 0 deps",
    why: "When a coding agent breaks a test at step 18, the final traceback hides which edit at step 6 caused it. Flight Recorder snapshots files into SQLite and ranks the first suspect diff.",
    detail: "Zero third-party Python dependencies, side-effect-free ReplayTape, OTLP trace export, local web timeline, and an MCP server for Codex.",
    links: [
      { label: "GitHub", href: "https://github.com/ansarbuilds/agent-flight-recorder", external: true },
      { label: "Case study", href: "/work/agent-flight-recorder/" },
    ],
  },
  {
    id: "storyera",
    tag: "AGENT SKILL · PUBLIC",
    title: "StoryEra",
    stat: "53-chapter audit · 26 checks",
    why: "Long-context LLMs confuse intentional mysteries with plot holes or rewrite an author's voice. StoryEra turns Codex or Claude Code into a cited continuity ledger that never edits prose.",
    detail: "Caught a real 34-vs-14 cohort arithmetic contradiction across three volumes of YAKUZA, backed by an offline stdlib Python report grader.",
    links: [
      { label: "GitHub", href: "https://github.com/ansarbuilds/storyera", external: true },
      { label: "Case study", href: "/work/storyera/" },
    ],
  },
  {
    id: "site-recon",
    tag: "AGENT SKILL + PLAYWRIGHT · PRIVATE",
    title: "Site Recon & AI Digital Double",
    stat: "3 browser profiles · 12 Blender stages",
    why: "Site Recon extracts verified DOM, CSS keyframe and WAAPI evidence across desktop, mobile and reduced motion. AI Digital Double drove Blender 5.2 over MCP across 12 stages ($0) to build an 8 MB cursor-tracking 3D head.",
    detail: "Site Recon verified 18 keyframe families and 80+ active animations (0 under reduced motion) on Kigo Studio; Digital Double aligned Apple Object Capture within 1.4 mm.",
    links: [
      { label: "Site Recon write-up", href: "/work/site-recon/" },
      { label: "Repos private", locked: true },
    ],
  },
];

export const COST_LEDGER_SUMMARY = [
  {
    project: "Hedwig (13.8M, 97.6M, 286.7M + 6 lab models)",
    macRuns: "$0.00 · M4 Air 13.8M + dry-runs + MoE / Baby / MLX / Core ML",
    gpuPods: "RTX A5000 ($0.10) · A40 66m ($0.65) · RTX 4090 115m ($1.70)",
    gpuTotal: "$2.45",
    inference: "$0.00 / mo (PyTorch, Core ML, browser JS)",
    verified: true,
  },
  {
    project: "Hermione AI (2B v1/v2, 2B+Web v1/v2, held-back 4B)",
    macRuns: "$0.00 · 12k data generator + M4 MLX tail-LoRA diagnostic",
    gpuPods: "v1 A40/L40S/H100 ($17.35) · v2 RTX 4090 (~$0.60) + RTX 3090 (~$0.55)",
    gpuTotal: "$19.06",
    inference: "$0.00 / mo (bundled llama.cpp; $271.31 Claude Code app build logged)",
    verified: true,
  },
  {
    project: "Sirius (Core v1..v3, YouTube v2..v3, Mini, Large)",
    macRuns: "$0.00 · shipped v3-local Core & YouTube on M4 MPS + 728-row SiriusBench",
    gpuPods: "v1 48 GB MIG RTX PRO 6000 Qwen3-32B run (budgeted ~$15 to $40; v3 H100 pending)",
    gpuTotal: "~$15 to $40*",
    inference: "$0.00 / mo (Rust ort CPU & Hugging Face WASM)",
    verified: false,
  },
  {
    project: "Padfoot (Binary Reverse-Engineering Specialist)",
    macRuns: "$0.00 · 20.5k format factory + 25 real formats + 1.5B/7B MLX baselines + dry-run",
    gpuPods: "Phase 4 1x RTX 4090 SFT + GRPO RL queued (est. ~$3.50 to $5.00)",
    gpuTotal: "$0.00 so far",
    inference: "$0.00 / mo (4-bit mlx-lm + kaitai-struct-compiler)",
    verified: true,
  },
  {
    project: "saywhen, Jarvis, Flight Recorder, Skills & 4 Local Studies",
    macRuns: "$0.00 · all built, replayed and benchmarked locally on M4 Mac",
    gpuPods: "None required",
    gpuTotal: "$0.00",
    inference: "$0.00 / mo extra",
    verified: true,
  },
];

export const TECHNICAL_ESSAYS = [
  {
    kicker: "ESSAY 01 · ROUTING & CALIBRATION",
    title: "Why a 2B Specialist Beats a 7B Generalist on My Mac",
    body:
      "On 250 held-out support messages in My Take on Jev, a 2B decision model routed 80% to the right team at 5x the speed of qwen2.5:7b (64%), which was right only 68% of the time when it claimed 100% confidence. In Hermione, QLoRA lifted Qwen3.5-2B from 42.5% to 95.8% exact across 54 tools, while a 4B model failed the 85% gate on template parsing and was held back automatically.",
    cta: "Read the Jev report",
    href: "/p/decision-models/report.html",
    metrics: [
      ["2B SPECIALIST", "80% / 95.8%"],
      ["7B GENERALIST", "64%"],
      ["SPEEDUP", "5X LOCAL"],
    ],
    bars: [
      { label: "Jev 2B", pct: 80, accent: true },
      { label: "Qwen 7B", pct: 64, accent: false },
      { label: "Hermione 2B", pct: 96, accent: true },
      { label: "Hermione Base", pct: 43, accent: false },
    ],
  },
  {
    kicker: "ESSAY 02 · REWARD HACKING AT 14M PARAMS",
    title: "The Fluency Anchor That Closed Hedwig's DPO Loophole",
    body:
      "You do not need 70 billion parameters to watch a model game its reward. By step 300 of pure DPO on my 13.8M Mac model, Hedwig discovered that stuffing \"Lily's\" into every third word widened the margin over rejected stories while ruining the prose. Adding a Llama-3-style SFT fluency anchor closed the cheat and carried preference win-rate from 92.5% on Mac to 98.3% at 286.7M.",
    cta: "Explore Hedwig's token X-ray",
    href: "/work/hedwig/",
    shot: "/p/hedwig/browser-demo.jpg",
    shotAlt: "Hedwig browser demo replaying token probabilities",
  },
  {
    kicker: "ESSAY 03 · VERIFIERS & RELEASE GATES",
    title: "Never Ship a Checkpoint That Only Lowered Training Loss",
    body:
      "Every model here sits behind a deterministic gate outside the loss curve. Sirius v3 had to clear >=88% precision and <=3 false nudges on 231 real recorded Mac windows before replacing v2. Hermione's runpod.sh aborts upload below 85% exact match. Padfoot's check.py compiles generated Kaitai specs in a 5-second sandbox and scores single-blob size-eos cheats at 0.0%.",
    cta: "Inspect Hermione's technical guide",
    href: "/p/hermione/",
    shot: "/shots/hermione/board-dark.jpg",
    shotAlt: "Hermione local-first board and offline AI workspace",
  },
];

export const IN_THE_LAB = {
  kicker: "IN THE LAB · SPEC & ARCHITECTURE STAGE",
  note:
    "Tracked openly in Hermione, with zero invented numbers before code and baselines run: Robin (~/Projects/Robin, AB-18) pairs a read-only tool-calling model with deterministic decimal calculators for tracking AI subscriptions and RunPod spend (zero LLM mental math). Sirius v3's full H100 Qwen3-32B 5-model sweep (AB-17) and Padfoot's Phase 4 RTX 4090 GRPO RL run (AB-42) are scripted and queued next.",
};
