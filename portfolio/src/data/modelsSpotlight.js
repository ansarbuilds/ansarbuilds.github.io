// Verified dataset for the Models Spotlight (/models/) — Hermione AI & Hedwig.
//
// Every metric, parameter count, latency figure and dollar cost comes directly
// from ~/Projects/Hermione and ansarbuilds/hedwig.
// House style: first person, short sentences, plain words, no em dashes.

export const UNIFIED_FILM = {
  src: "/p/models/film.mp4",
  poster: "/p/models/poster.jpg",
  duration: "01:00",
  title: "Hermione AI & Hedwig: two local models, $21.51 trained, $0 offline",
};

export const UNIFIED_SPOTLIGHT = {
  badge: "Two local models · $21.51 trained · $0 offline",
  title: "Hermione AI & Hedwig",
  line: "Two small language models I trained on rented GPUs and run offline on my Mac.",
  copy: [
    "Hermione AI is a 2B QLoRA specialist (1.32 GB GGUF) that drives 54 workspace tools offline at 95.8% to 96.7% exact match, up from 42.5% base. A larger 4B run scored 74.8% and was held back automatically by the 85% release gate.",
    "Hedwig is a 286.7M language model built from random weights in pure PyTorch, climbing from a $0 13.8M MacBook Air run to 98.3% DPO win-rate and 40/40 browser JS parity for $2.45 on RunPod.",
  ],
  stats: [
    ["$21.51", "total verified RunPod GPU spend"],
    ["96.7% / 98.3%", "exact match & DPO win-rate"],
    ["$0 / mo", "ongoing local inference"],
  ],
  links: [
    { label: "Explore the full Models Spotlight", href: "/models/", primary: true },
    { label: "Try Hedwig live", href: "https://huggingface.co/spaces/ansarbuilds/hedwig-demo" },
    { label: "Hermione models on HF", href: "https://huggingface.co/ansarbuilds/hermione-models" },
  ],
};

export const SPOTLIGHT_HERO = {
  kicker: "Models Spotlight · Hermione AI & Hedwig",
  titleLines: ["Two Models,", "Built to Run Local."],
  lede:
    "Hermione AI is a 2B QLoRA tool-calling specialist for my local-first workspace. Hedwig is a 286.7M language model built from random weights in pure PyTorch. Both trained on rented RunPod GPUs for $21.51 total and run offline for $0.",
  ledger: [
    {
      label: "Total verified RunPod GPU spend",
      value: "$21.51",
      note: "$19.06 Hermione AI + $2.45 Hedwig",
    },
    {
      label: "Largest from-scratch model",
      value: "286.7M params",
      note: "Hedwig Flagship · 1x RTX 4090 · 115 min ($1.70)",
    },
    {
      label: "Highest tool-call exact match",
      value: "96.7%",
      note: "Hermione AI + Web 2B v2 · 100% right tools on 2B v2",
    },
  ],
  counters: [
    {
      value: "$0.00 / mo",
      label: "Ongoing local inference cost",
    },
    {
      value: "2",
      label: "Custom model families shipped",
    },
    {
      value: "1.32 GB",
      label: "Hermione 4-bit GGUF on an 8 GB Mac",
    },
  ],
};

export const MATRIX_FILTERS = [
  { id: "all", label: "All checkpoints (5)" },
  { id: "hermione", label: "Hermione AI (2)" },
  { id: "hedwig", label: "Hedwig (3)" },
];

export const COMPARISON_MATRIX = [
  {
    id: "hermione-2b",
    family: "hermione",
    name: "Hermione AI 2B v2",
    anchor: "#deep-hermione",
    purpose: "Drive all 54 issue, sprint and wiki tools offline on an 8 GB Mac without sending private tickets to a server.",
    architecture: "Qwen3.5-2B · 2B params · 8,704 context · 1.32 GB Q4_K_M GGUF",
    method: "QLoRA (Unsloth + TRL, r=32, alpha=32) on 12,000 synthetic workspace conversations + 85% release gate",
    runtime: "Bundled llama.cpp on macOS (Ed25519 signed)",
    headline: "95.8% exact match / 100% right tools (up from 42.5% base)",
    trainCost: "~$0.60 v2 on 1x RTX 4090 ($19.06 total Hermione GPU spend)",
    inferCost: "$0.00 offline",
    status: "Shipped in v0.4.0 · Hugging Face",
  },
  {
    id: "hermione-2b-web",
    family: "hermione",
    name: "Hermione AI + Web 2B v2",
    anchor: "#deep-hermione",
    purpose: "Same 54 local workspace tools plus web_search and read_web_page with source citations, never sending workspace text.",
    architecture: "Qwen3.5-2B · 2B params · 8,704 context · 1.32 GB Q4_K_M GGUF",
    method: "QLoRA (Unsloth + TRL) on 12,000 synthetic workspace + web-research conversations + 85% gate",
    runtime: "Bundled llama.cpp on macOS (Ed25519 signed)",
    headline: "96.7% exact match / 99.2% right tools (up from 52.1% base)",
    trainCost: "~$0.55 v2 on 1x RTX 3090 (included in $19.06 Hermione total)",
    inferCost: "$0.00 offline",
    status: "Shipped in v0.4.0 · Hugging Face",
  },
  {
    id: "hedwig-14m",
    family: "hedwig",
    name: "Hedwig 13.8M (Mac)",
    anchor: "#deep-hedwig",
    purpose: "Prove all three ChatGPT stages (pretrain, SFT, DPO) from random weights on a 16 GB MacBook Air M4 for $0.",
    architecture: "Custom Llama-style decoder · 6x384x6 · 4k BPE · 256 context · 7.9 MB int4",
    method: "From-scratch PyTorch pretrain (~125M tokens) -> SFT -> fluency-anchored DPO -> 4-bit",
    runtime: "Pure PyTorch MPS, iPhone Core ML (30/30), browser JS (40/40)",
    headline: "92.5% DPO win-rate · 1.438 SFT val loss · 7.9 MB compressed",
    trainCost: "$0.00 on MacBook Air M4",
    inferCost: "$0.00 offline",
    status: "Open source · browser live",
  },
  {
    id: "hedwig-98m",
    family: "hedwig",
    name: "Hedwig 97.6M (Cloud A40)",
    anchor: "#deep-hedwig",
    purpose: "Scale past the Mac's thermal and 4k vocabulary wall (fixing 'Harry Potter' tokenization and adding CoEdIT grammar edits).",
    architecture: "Custom Llama-style decoder · 12x768x12 · 8k BPE · 256 context · 55.2 MB int4",
    method: "From-scratch pretrain (~164M tokens) -> 30,930 SFT pairs -> 22,236 anchored DPO pairs",
    runtime: "PyTorch / Mac app / Hugging Face weights",
    headline: "96.7% DPO win-rate · 1.336 SFT val loss · fixed grammar edits",
    trainCost: "$0.65 on 1x RunPod A40 (66 min)",
    inferCost: "$0.00 offline",
    status: "Open source · Hugging Face",
  },
  {
    id: "hedwig-287m",
    family: "hedwig",
    name: "Hedwig 286.7M (Flagship 4090)",
    anchor: "#deep-hedwig",
    purpose: "Push the pure-PyTorch recipe to 286.7M parameters and 16k vocabulary on a single rented GPU under $2.",
    architecture: "Custom Llama-style decoder · 20x1024x16 · 16k BPE · 512 context · 161.9 MB int4",
    method: "From-scratch pretrain (~205M tokens) -> 71,906 SFT pairs -> 52,798 anchored DPO pairs",
    runtime: "PyTorch / Mac app / Hugging Face Space",
    headline: "98.3% DPO win-rate · kept multi-character plots intact across 12 fixed prompts",
    trainCost: "$1.70 on 1x RunPod RTX 4090 (115 min; $2.45 total Hedwig spend)",
    inferCost: "$0.00 offline",
    status: "Open source · Hugging Face",
  },
];

export const HOME_MODELS = [
  {
    id: "hermione",
    status: "Shipped in v0.4.0 · 2 signed GGUFs on Hugging Face",
    name: "Hermione AI (2B v2 & 2B + Web v2)",
    anchor: "/models/#deep-hermione",
    purpose: "Drive all 54 issue, sprint and wiki tools offline on an 8 GB Mac without sending private tickets to a cloud server.",
    architecture: "Qwen3.5-2B QLoRA -> 1.32 GB Q4_K_M GGUF (8,704 context) via bundled llama.cpp",
    headline: "95.8% exact / 100% right tools (2B) · 96.7% exact (2B+Web) · 4B held back at 74.8%",
    cost: "$19.06 RunPod total (~$1.15 v2) · $0.00 offline inference",
  },
  {
    id: "hedwig",
    status: "Open source · Weights, WASM Space & 2 films live",
    name: "Hedwig (13.8M -> 97.6M -> 286.7M)",
    anchor: "/models/#deep-hedwig",
    purpose: "Build every stage of a ChatGPT-style LLM from random weights in pure PyTorch with custom BPE, SFT, anchored DPO and 4-bit export.",
    architecture: "Custom Llama-style decoder (RoPE, RMSNorm, SwiGLU, 4k/8k/16k BPE) · PyTorch, Core ML & JS",
    headline: "98.3% DPO win-rate (286.7M) · 26x faster on GPU than M4 Air · 40/40 browser JS match",
    cost: "$2.45 RunPod total ($0.00 Mac 13.8M) · $0.00 offline inference",
  },
];

export const DEEP_DIVE_MODELS = [
  {
    id: "hermione",
    family: "hermione",
    tag: "CUSTOM MODEL · QLORA GGUF",
    metaRight: "95.8% TO 96.7% EXACT · 1.32 GB",
    name: "Hermione AI",
    status: "Shipped in v0.4.0 · 2 signed GGUFs on Hugging Face",
    summary:
      "Two Qwen3.5-2B QLoRA specialists quantized to 1.32 GB 4-bit Q4_K_M GGUF (8,704-token context): Hermione AI 2B across all 54 workspace tools, and Hermione AI + Web 2B adding web_search and read_web_page.",
    why:
      "Hermione keeps your board, sprints and wiki as one local file on your Mac. Sending private tickets to a paid cloud API defeated the whole point, while stock Qwen3.5-2B got only 42.5% of unseen multi-tool requests right across 54 workspace tools.",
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
      inference: "$0.00 / mo offline via bundled llama.cpp ($271.31 Claude Code app build logged separately)",
    },
    links: [
      { label: "Models on Hugging Face", href: "https://huggingface.co/ansarbuilds/hermione-models", primary: true, external: true },
      { label: "Technical page & docs", href: "/p/hermione/" },
      { label: "Case study", href: "/work/hermione/" },
    ],
  },
  {
    id: "hedwig",
    family: "hedwig",
    tag: "FROM-SCRATCH LLM · PURE PYTORCH",
    metaRight: "13.8M -> 286.7M · $2.45 TOTAL",
    name: "Hedwig",
    status: "Open source · Weights, WASM Space & 2 films live",
    summary:
      "A Llama-style decoder LLM written from random numbers in plain PyTorch with no Hugging Face Trainer: custom 4k/8k/16k byte-level BPE, RoPE, RMSNorm, SwiGLU, bf16 SDPA, SFT, fluency-anchored DPO, and 4-bit quantization across Mac, iPhone Core ML (30/30) and browser JS (40/40).",
    why:
      "Fine-tuning teaches you how to steer a model; building from random weights teaches you why it breaks. On my fanless M4 Air I hit thermal throttling, a 4k-vocab split that chopped 'Potter' into 'pot' + 'ter', and a step-300 DPO reward hack that stuffed 'Lily's' into every third word.",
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
    },
    links: [
      { label: "Full interactive story & token X-ray", href: "/work/hedwig/", primary: true },
      { label: "Live demo on Hugging Face", href: "https://huggingface.co/spaces/ansarbuilds/hedwig-demo", external: true },
      { label: "Code on GitHub", href: "https://github.com/ansarbuilds/hedwig", external: true },
      { label: "300M weights", href: "https://huggingface.co/ansarbuilds/hedwig-300m", external: true },
    ],
  },
];

export const COST_LEDGER_SUMMARY = [
  {
    project: "Hermione AI (2B v1/v2, 2B+Web v1/v2, held-back 4B)",
    macRuns: "$0.00 · 12k synthetic data generator + M4 MLX tail-LoRA diagnostic",
    gpuPods: "v1 A40/L40S/H100 ($17.35) · v2 RTX 4090 (~$0.60) + RTX 3090 (~$0.55)",
    gpuTotal: "$19.06",
    inference: "$0.00 / mo (bundled llama.cpp; $271.31 Claude Code app build logged)",
  },
  {
    project: "Hedwig (13.8M, 97.6M, 286.7M + 6 lab models)",
    macRuns: "$0.00 · M4 Air 13.8M + 92s dry-runs + MoE / Baby / MLX / Core ML",
    gpuPods: "RTX A5000 ($0.10) · A40 66m ($0.65) · RTX 4090 115m ($1.70)",
    gpuTotal: "$2.45",
    inference: "$0.00 / mo (PyTorch, Core ML, browser JS)",
  },
];

export const TECHNICAL_ESSAYS = [
  {
    kicker: "FIELD NOTE 01 · RELEASE GATES (HERMIONE)",
    title: "Never Ship a Checkpoint That Only Lowered Training Loss",
    body:
      "Every Hermione model sits behind an automatic 85% exact-match release gate on 240 unseen workspace requests. QLoRA lifted Qwen3.5-2B from 42.5% to 95.8% exact (100% right tools) and 2B+Web to 96.7%. A larger Qwen3-4B run scored 74.8% because llama-server missed tool tags in its chat template, so the script held it back automatically.",
    cta: "Read Hermione's technical guide",
    href: "/p/hermione/",
    shot: "/shots/hermione/board-dark.jpg",
    shotAlt: "Hermione local-first board and offline AI workspace",
  },
  {
    kicker: "FIELD NOTE 02 · REWARD HACKING AT 14M PARAMS (HEDWIG)",
    title: "The Fluency Anchor That Closed Hedwig's DPO Loophole",
    body:
      "You do not need 70 billion parameters to watch a model game its reward. By step 300 of pure DPO on my 13.8M Mac model, Hedwig discovered that stuffing \"Lily's\" into every third word widened the margin over rejected stories while ruining the prose. Adding a Llama-3-style SFT fluency anchor closed the cheat and lifted preference win-rate from 92.5% on Mac to 98.3% at 286.7M.",
    cta: "Explore Hedwig's token X-ray",
    href: "/work/hedwig/",
    shot: "/p/hedwig/browser-demo.jpg",
    shotAlt: "Hedwig browser demo replaying token probabilities",
  },
];
