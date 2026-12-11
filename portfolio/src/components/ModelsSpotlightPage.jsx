import { useMemo, useState } from "react";
import { ArrowDown, ArrowLeft, ArrowUpRight, Lock, Play } from "lucide-react";
import {
  AGENT_TOOLING_CARDS,
  COMPARISON_MATRIX,
  COST_LEDGER_SUMMARY,
  DEEP_DIVE_MODELS,
  IN_THE_LAB,
  MATRIX_FILTERS,
  SIRIUS_LIVE_CASES,
  SPOTLIGHT_HERO,
  TECHNICAL_ESSAYS,
} from "../data/modelsSpotlight";
import { isPublicLink } from "../data/site";
import { Button, Reveal } from "./bits";
import "./ModelsSpotlightPage.css";

/* ============================================================
   Kahn's longest-path DAG layout & downstream impact chain,
   adapted from DataLineageExplorer.jsx for each model's real
   data-to-runtime training pipeline.
   ============================================================ */
function computeLineageLayout(nodes, edges) {
  const forward = new Map(nodes.map((n) => [n.id, []]));
  const reverse = new Map(nodes.map((n) => [n.id, []]));
  const remainingIn = new Map(nodes.map((n) => [n.id, 0]));

  edges.forEach(([from, to]) => {
    forward.get(from)?.push(to);
    reverse.get(to)?.push(from);
    remainingIn.set(to, (remainingIn.get(to) || 0) + 1);
  });

  const depth = new Map(nodes.map((n) => [n.id, 0]));
  const queue = nodes.filter((n) => remainingIn.get(n.id) === 0).map((n) => n.id);
  while (queue.length) {
    const id = queue.shift();
    for (const next of forward.get(id) || []) {
      depth.set(next, Math.max(depth.get(next), depth.get(id) + 1));
      remainingIn.set(next, remainingIn.get(next) - 1);
      if (remainingIn.get(next) === 0) queue.push(next);
    }
  }

  // Wrap long pipelines neatly into two rows inside a compact 520x154 box,
  // preserving branching columns (such as Padfoot's factory + real binaries -> verifier).
  const columns = new Map();
  nodes.forEach((n) => {
    const col = depth.get(n.id) || 0;
    if (!columns.has(col)) columns.set(col, []);
    columns.get(col).push(n);
  });

  const sortedCols = [...columns.keys()].sort((a, b) => a - b);
  const splitAt = Math.ceil(sortedCols.length / 2);
  const topCols = sortedCols.slice(0, splitAt);
  const botCols = sortedCols.slice(splitAt);

  const W = 520;
  const nodeW = 136;
  const nodeH = 30;
  const positions = new Map();

  const placeRow = (cols, baseY, padX) => {
    cols.forEach((col, colIdx) => {
      const group = columns.get(col);
      const span = Math.max(1, cols.length - 1);
      const x = cols.length === 1 ? (W - nodeW) / 2 : padX + colIdx * ((W - padX * 2 - nodeW) / span);
      group.forEach((node, rowIdx) => {
        const yOffset = group.length > 1 ? (rowIdx - (group.length - 1) / 2) * 38 : 0;
        positions.set(node.id, { x, y: baseY + yOffset });
      });
    });
  };

  const hasMultipleInTop = topCols.some((c) => (columns.get(c)?.length || 0) > 1);
  const topY = hasMultipleInTop ? 26 : 18;
  const botY = hasMultipleInTop ? 104 : 92;
  placeRow(topCols, topY, 16);
  if (botCols.length) placeRow(botCols, botY, 36);

  const height = botCols.length ? botY + nodeH + 18 : topY + nodeH + 26;
  return { positions, forward, reverse, width: W, height, nodeW, nodeH };
}

function traceDownstream(startId, forward) {
  const visited = new Set([startId]);
  const hitEdges = new Set();
  const queue = [startId];
  while (queue.length) {
    const cur = queue.shift();
    for (const next of forward.get(cur) || []) {
      hitEdges.add(`${cur}->${next}`);
      if (!visited.has(next)) {
        visited.add(next);
        queue.push(next);
      }
    }
  }
  return { nodes: visited, edges: hitEdges };
}

function traceNeighbors(id, forward, reverse) {
  const visited = new Set([id]);
  const hitEdges = new Set();
  for (const next of forward.get(id) || []) {
    visited.add(next);
    hitEdges.add(`${id}->${next}`);
  }
  for (const prev of reverse.get(id) || []) {
    visited.add(prev);
    hitEdges.add(`${prev}->${id}`);
  }
  return { nodes: visited, edges: hitEdges };
}

function ModelLineageDag({ modelName, lineage }) {
  const [pinned, setPinned] = useState(lineage.nodes[0]?.id || null);
  const [hovered, setHovered] = useState(null);

  const { positions, forward, reverse, width, height, nodeW, nodeH } = useMemo(
    () => computeLineageLayout(lineage.nodes, lineage.edges),
    [lineage.edges, lineage.nodes]
  );

  const active = useMemo(() => {
    if (hovered) return { id: hovered, ...traceNeighbors(hovered, forward, reverse) };
    if (pinned) return { id: pinned, ...traceDownstream(pinned, forward) };
    return null;
  }, [forward, hovered, pinned, reverse]);

  const activeNode = lineage.nodes.find((n) => n.id === (hovered || pinned)) || lineage.nodes[0];
  const downstreamCount = activeNode ? traceDownstream(activeNode.id, forward).nodes.size - 1 : 0;

  return (
    <div className="ms-lineage-wrap">
      <div className="ms-lineage-scroll">
        <svg
          className="ms-lineage-svg"
          viewBox={`0 0 ${width} ${height}`}
          role="group"
          aria-label={`${modelName} data and training lineage graph`}
        >
          {lineage.edges.map(([from, to]) => {
            const a = positions.get(from);
            const b = positions.get(to);
            if (!a || !b) return null;
            const key = `${from}->${to}`;
            const isHot = active?.edges.has(key);
            const isDim = active && !isHot;
            let d;
            if (Math.abs(a.y - b.y) < 34 && b.x > a.x) {
              d = `M ${a.x + nodeW} ${a.y + nodeH / 2} L ${b.x} ${b.y + nodeH / 2}`;
            } else {
              const midY = (a.y + nodeH + b.y) / 2;
              d = `M ${a.x + nodeW / 2} ${a.y + nodeH} L ${a.x + nodeW / 2} ${midY} L ${b.x + nodeW / 2} ${midY} L ${b.x + nodeW / 2} ${b.y}`;
            }
            return (
              <path
                key={key}
                d={d}
                className={`ms-lineage-edge ${isHot ? "is-hot" : ""} ${isDim ? "is-dim" : ""}`}
              />
            );
          })}

          {lineage.nodes.map((node) => {
            const pos = positions.get(node.id);
            if (!pos) return null;
            const isHot = active?.nodes.has(node.id);
            const isDim = active && !isHot;
            return (
              <g
                key={node.id}
                className={`ms-lineage-node ${isHot ? "is-hot" : ""} ${isDim ? "is-dim" : ""}`}
                role="button"
                tabIndex={0}
                aria-label={`${node.label}: ${node.desc}`}
                onClick={() => setPinned((cur) => (cur === node.id ? null : node.id))}
                onMouseEnter={() => setHovered(node.id)}
                onMouseLeave={() => setHovered(null)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    setPinned((cur) => (cur === node.id ? null : node.id));
                  }
                }}
              >
                <rect x={pos.x} y={pos.y} width={nodeW} height={nodeH} rx={5} />
                <circle cx={pos.x} cy={pos.y + nodeH / 2} r={2.2} fill="var(--ms-accent)" />
                <circle cx={pos.x + nodeW} cy={pos.y + nodeH / 2} r={2.2} fill="var(--ms-accent)" />
                <text x={pos.x + nodeW / 2} y={pos.y + 18.5}>
                  {node.label}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
      {activeNode && (
        <div className="ms-lineage-detail">
          <strong>{activeNode.label}</strong> ({downstreamCount} downstream stage{downstreamCount === 1 ? "" : "s"}):{" "}
          {activeNode.desc}
        </div>
      )}
    </div>
  );
}

/* ============================================================
   Interactive SVG Training Loss Curve (Sirius 1,500-step M4 MPS)
   ============================================================ */
function LossCurveChart({ points }) {
  const [idx, setIdx] = useState(points.length - 1);
  const W = 440;
  const H = 138;
  const padL = 38;
  const padR = 14;
  const padT = 14;
  const padB = 24;
  const maxLoss = 0.25;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;

  const coords = points.map((pt, i) => ({
    ...pt,
    x: padL + (i / (points.length - 1)) * plotW,
    y: padT + (1 - pt.loss / maxLoss) * plotH,
  }));

  const pathD = coords.map((c, i) => `${i === 0 ? "M" : "L"} ${c.x.toFixed(1)} ${c.y.toFixed(1)}`).join(" ");
  const areaD = `${pathD} L ${coords.at(-1).x.toFixed(1)} ${padT + plotH} L ${coords[0].x.toFixed(1)} ${padT + plotH} Z`;
  const active = coords[idx] || coords.at(-1);

  return (
    <div>
      <svg
        className="ms-loss-svg"
        viewBox={`0 0 ${W} ${H}`}
        role="img"
        aria-label={`Sirius M4 MPS training loss falling from ${points[0].loss} at step ${points[0].step} to ${points.at(-1).loss} at step ${points.at(-1).step}`}
      >
        {[0.25, 0.15, 0.05, 0].map((tick) => {
          const y = padT + (1 - tick / maxLoss) * plotH;
          return (
            <g key={tick}>
              <line x1={padL} y1={y} x2={W - padR} y2={y} stroke="var(--ms-hairline)" strokeWidth="1" />
              <text x={padL - 6} y={y + 3} textAnchor="end" fontSize="9" fontFamily="var(--mono)" fill="var(--ms-ink-muted)">
                {tick.toFixed(2)}
              </text>
            </g>
          );
        })}

        <path d={areaD} fill="var(--ms-accent-soft)" />
        <path d={pathD} fill="none" stroke="var(--ms-accent)" strokeWidth="2.2" />

        {coords.map((c, i) => (
          <circle
            key={c.step}
            cx={c.x}
            cy={c.y}
            r={i === idx ? 4.5 : 2.4}
            fill={i === idx ? "var(--ms-accent)" : "var(--ms-bg-elev)"}
            stroke="var(--ms-accent)"
            strokeWidth="1.6"
          />
        ))}

        <text x={padL} y={H - 5} fontSize="9" fontFamily="var(--mono)" fill="var(--ms-ink-muted)">
          step 50 (17s)
        </text>
        <text x={W - padR} y={H - 5} textAnchor="end" fontSize="9" fontFamily="var(--mono)" fill="var(--ms-ink-muted)">
          step 1,500 (551s · $0 Mac)
        </text>
      </svg>

      <div className="ms-loss-controls">
        <span>
          Step {active.step.toLocaleString("en-US")} · Loss {active.loss.toFixed(3)} · {active.sec}s elapsed
        </span>
        <input
          type="range"
          className="ms-loss-slider"
          min={0}
          max={points.length - 1}
          value={idx}
          onChange={(e) => setIdx(Number(e.target.value))}
          aria-label="Inspect Sirius training step"
        />
      </div>
    </div>
  );
}

/* ============================================================
   Tabbed Benchmark & Loss Graph Widget
   ============================================================ */
function ModelCharts({ model }) {
  const [tabId, setTabId] = useState(model.chartTabs[0].id);
  const current = model.chartTabs.find((t) => t.id === tabId) || model.chartTabs[0];

  return (
    <div className="ms-chart-box">
      {model.chartTabs.length > 1 && (
        <div className="ms-chart-tabs" role="group" aria-label={`${model.name} chart views`}>
          {model.chartTabs.map((tab) => (
            <button
              key={tab.id}
              type="button"
              className="ms-chart-tab"
              aria-pressed={current.id === tab.id}
              onClick={() => setTabId(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </div>
      )}

      <p className="ms-chart-caption">{current.caption}</p>

      {current.kind === "line" ? (
        <LossCurveChart points={current.points} />
      ) : (
        <div className="ms-bars">
          {current.series.map((row) => {
            const ratio = Math.max(0.015, Math.min(1, row.value / current.max));
            return (
              <div key={row.label} className="ms-bar-item">
                <div className="ms-bar-head">
                  <span>{row.label}</span>
                  <span className="ms-bar-val">
                    {row.value}
                    {current.unit}
                  </span>
                </div>
                <div className="ms-bar-track">
                  <div
                    className={`ms-bar-fill ms-bar-fill--${row.tone || "accent"}`}
                    style={{ "--bar-scale": ratio.toFixed(4) }}
                  />
                  {current.gate && (
                    <span
                      className="ms-bar-gate"
                      style={{ left: `${(current.gate.value / current.max) * 100}%` }}
                      title={current.gate.label}
                    />
                  )}
                </div>
                <div className="ms-bar-detail">{row.detail}</div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

/* ============================================================
   Film & Motion-Picture Preview Frame
   ============================================================ */
const PADFOOT_CASES = [
  {
    label: "Ground-truth .ksy",
    status: "VERIFIER: PASS (100%)",
    ok: true,
    code: `meta:\n  id: real_05_wav\n  endian: le\nseq:\n  - id: riff_magic\n    contents: "RIFF"\n  - id: file_size\n    type: u4\n  - id: wave_magic\n    contents: "WAVE"`,
    note: "Compiles via kaitai-struct-compiler and parses 100% of bytes across all samples (0.064s/item).",
  },
  {
    label: "size-eos cheat",
    status: "BLOCKED (0.0% STRUCTURED)",
    ok: false,
    code: `seq:\n  - id: magic\n    contents: "RIFF"\n  - id: rest_of_file\n    size-eos: true`,
    note: "Parses 100% of files by dumping every remaining byte into one untyped blob; check.py scores structured = 0.0%.",
  },
  {
    label: "Untuned Qwen-Coder 1.5B",
    status: "BASELINE: 0.0% (0/20 REAL)",
    ok: false,
    code: `UNKNOWN: looks compressed or encrypted`,
    note: "Untuned 1.5B and 7B bailed out on 50/50 val and 20/20 real formats, even with clear RIFF/WAVE or PACK ASCII headers.",
  },
];

const STUDIES_CASES = [
  {
    label: "Jev: 2B vs 7B",
    head: "250 SUPPORT TICKETS · HELD-OUT TEST",
    verdict: "2B WINS +16 PTS AT 5X SPEED",
    ok: true,
    detail: "2B specialist routed 80.0% to the right team vs 64.0% for qwen2.5:7b (which was right only 68% of the time when claiming 100% certainty).",
  },
  {
    label: "Rules vs Local 7B",
    head: "ANALYTICS ASSISTANT · 6 MCP TOOLS",
    verdict: "8/10 TIE · 1 MS VS 6.2 S",
    ok: true,
    detail: "On 10 unseen post-fix questions both got 8/10, but fixed rules ran 6,200x faster and failed loudly instead of inventing week numbers.",
  },
  {
    label: "PRH-JEPA Audit",
    head: "WIT-1024 REPLICATION · 16 GB M4",
    verdict: "6/6 MATCHED · -35% CLIP FOUND",
    ok: false,
    detail: "Reproduced all 6 open language baselines within 0.0012, and found a hidden 0.95 coordinate clip drove 35% of Qwen2.5-3B's score.",
  },
  {
    label: "REA Tool Study",
    head: "20 TARGET PROGRAMS · 45 + 18 RUNS",
    verdict: "2.3X COST · NO ACCURACY GAIN",
    ok: false,
    detail: "Left alone, the agent chose REA in only 11/45 runs (44/45 right vs 45/45 ordinary tools); forcing REA cost 2.3x per run.",
  },
];

function ModelMediaPreview({ model }) {
  const [playing, setPlaying] = useState(false);
  const [clip, setClip] = useState("primary");
  const [simIdx, setSimIdx] = useState(0);
  const [showShot, setShowShot] = useState(false);

  if (model.previewKind === "video" && model.video) {
    const src = clip === "secondary" && model.video.secondarySrc ? model.video.secondarySrc : model.video.src;
    const poster = clip === "secondary" && model.video.secondaryPoster ? model.video.secondaryPoster : model.video.poster;
    const title = clip === "secondary" && model.video.secondaryLabel ? model.video.secondaryLabel : model.video.title;

    return (
      <div className="ms-film-frame">
        <div className="ms-video-box">
          {playing ? (
            <video key={src} src={src} poster={poster} controls autoPlay playsInline preload="metadata" />
          ) : (
            <>
              <img className="ms-video-poster" src={poster} alt={title} loading="lazy" decoding="async" />
              <div className="ms-video-poster-scrim">
                <span className="ms-video-badge">
                  FILM · {model.video.duration}
                </span>
                <div className="ms-video-controls-bar">
                  <span style={{ font: "500 12px/1.4 var(--mono)", color: "#f4f4f5" }}>{title}</span>
                  <button
                    type="button"
                    className="ms-play-trigger"
                    onClick={() => setPlaying(true)}
                    aria-label={`Play ${title}`}
                  >
                    <Play size={13} aria-hidden="true" />
                    <span>Play film</span>
                  </button>
                </div>
              </div>
            </>
          )}
        </div>
        {model.video.secondarySrc && (
          <div className="ms-clip-switcher" role="group" aria-label={`${model.name} video clips`}>
            <button
              type="button"
              className="ms-clip-btn"
              aria-pressed={clip === "primary"}
              onClick={() => {
                setClip("primary");
                setPlaying(false);
              }}
            >
              1. {model.video.title}
            </button>
            <button
              type="button"
              className="ms-clip-btn"
              aria-pressed={clip === "secondary"}
              onClick={() => {
                setClip("secondary");
                setPlaying(false);
              }}
            >
              2. {model.video.secondaryLabel}
            </button>
          </div>
        )}
      </div>
    );
  }

  if (model.previewKind === "sirius-sim") {
    const item = SIRIUS_LIVE_CASES[simIdx] || SIRIUS_LIVE_CASES[0];
    const isDrift = item.verdict === "RABBIT_HOLE";
    return (
      <div>
        <div className="ms-film-frame">
          <div className="ms-film-watermark" aria-hidden="true">Sirius</div>
          {showShot && model.shots?.[0] ? (
            <div className="ms-video-box">
              <img className="ms-video-poster" src={model.shots[0].src} alt={model.shots[0].alt} loading="lazy" />
            </div>
          ) : (
            <div className="ms-sim">
              <div className="ms-sim-bar">
                <span>TESTED ROUTER REPLAY · RUST ORT</span>
                <span>THRESHOLD 0.81</span>
              </div>
              <div className="ms-sim-tabs" role="group" aria-label="Tested Sirius window cases">
                {["Form 1040 YT", "Tax Evaders YT", "AI Vlog Trap", "1Password"].map((lbl, i) => (
                  <button
                    key={lbl}
                    type="button"
                    className="ms-sim-tab"
                    aria-pressed={simIdx === i}
                    onClick={() => setSimIdx(i)}
                  >
                    {lbl}
                  </button>
                ))}
              </div>
              <div className="ms-sim-screen">
                <div className="ms-sim-row">
                  <span style={{ color: "#9da3b4" }}>GOAL: {item.goal}</span>
                  <span className={`ms-sim-pill ${isDrift ? "ms-sim-pill--bad" : "ms-sim-pill--ok"}`}>
                    {item.verdict} · {item.rhScore}% RH
                  </span>
                </div>
                <div className="ms-sim-code">{item.window}</div>
                <div style={{ marginTop: 8, color: "#b6bccb", fontSize: 11 }}>
                  Router: <strong>{item.router}</strong> · {item.action}
                </div>
              </div>
            </div>
          )}
          <div className="ms-clip-switcher">
            <button type="button" className="ms-clip-btn" aria-pressed={!showShot} onClick={() => setShowShot(false)}>
              Interactive model replay
            </button>
            <button type="button" className="ms-clip-btn" aria-pressed={showShot} onClick={() => setShowShot(true)}>
              macOS app screenshot
            </button>
          </div>
        </div>
        {model.mediaNote && <p className="ms-media-note">{model.mediaNote}</p>}
      </div>
    );
  }

  if (model.previewKind === "padfoot-sim") {
    const item = PADFOOT_CASES[simIdx] || PADFOOT_CASES[0];
    return (
      <div>
        <div className="ms-film-frame">
          <div className="ms-film-watermark" aria-hidden="true">Padfoot</div>
          <div className="ms-sim">
            <div className="ms-sim-bar">
              <span>KAITAI SUBPROCESS VERIFIER · 5S SANDBOX</span>
              <span>REAL_05_WAV</span>
            </div>
            <div className="ms-sim-tabs" role="group" aria-label="Padfoot verifier test modes">
              {PADFOOT_CASES.map((c, i) => (
                <button
                  key={c.label}
                  type="button"
                  className="ms-sim-tab"
                  aria-pressed={simIdx === i}
                  onClick={() => setSimIdx(i)}
                >
                  {c.label}
                </button>
              ))}
            </div>
            <div className="ms-sim-screen">
              <div className="ms-sim-row">
                <span style={{ color: "#9da3b4" }}>HEX: 52 49 46 46 .. 57 41 56 45</span>
                <span className={`ms-sim-pill ${item.ok ? "ms-sim-pill--ok" : "ms-sim-pill--bad"}`}>{item.status}</span>
              </div>
              <div className="ms-sim-code">{item.code}</div>
              <div style={{ marginTop: 8, color: "#b6bccb", fontSize: 11 }}>{item.note}</div>
            </div>
          </div>
        </div>
        {model.mediaNote && <p className="ms-media-note">{model.mediaNote}</p>}
      </div>
    );
  }

  const study = STUDIES_CASES[simIdx] || STUDIES_CASES[0];
  return (
    <div>
      <div className="ms-film-frame">
        <div className="ms-film-watermark" aria-hidden="true">Bench</div>
        <div className="ms-sim">
          <div className="ms-sim-bar">
            <span>REPRODUCIBLE M4 BENCHMARKS</span>
            <span>$0.00 LOCAL</span>
          </div>
          <div className="ms-sim-tabs" role="group" aria-label="Empirical benchmark studies">
            {STUDIES_CASES.map((c, i) => (
              <button
                key={c.label}
                type="button"
                className="ms-sim-tab"
                aria-pressed={simIdx === i}
                onClick={() => setSimIdx(i)}
              >
                {c.label}
              </button>
            ))}
          </div>
          <div className="ms-sim-screen">
            <div className="ms-sim-row">
              <span style={{ color: "#9da3b4" }}>{study.head}</span>
              <span className={`ms-sim-pill ${study.ok ? "ms-sim-pill--ok" : "ms-sim-pill--bad"}`}>{study.verdict}</span>
            </div>
            <div style={{ marginTop: 10, color: "#e4e6ef", fontSize: 12, lineHeight: 1.55 }}>{study.detail}</div>
          </div>
        </div>
      </div>
      {model.mediaNote && <p className="ms-media-note">{model.mediaNote}</p>}
    </div>
  );
}

function CardLinks({ links }) {
  const safeLinks = (links || []).filter((l) => l.locked || isPublicLink(l.href));
  return (
    <div className="ms-card-links">
      {safeLinks.map((link) =>
        link.locked ? (
          <span className="ab-btn is-locked" key={link.label}>
            <Lock size={14} aria-hidden="true" />
            <span>{link.label}</span>
          </span>
        ) : (
          <Button key={link.label} href={link.href} primary={link.primary}>
            {link.label}
          </Button>
        )
      )}
    </div>
  );
}

/* ============================================================
   SiriusBench Gate SVG Chart (real v1 -> v2 -> v3-Nov26 -> v3-Nov28)
   ============================================================ */
const SIRIUS_GATE_BARS = [
  { label: "MiniLM base", val: 61.6 },
  { label: "Rules+BGE", val: 72.5 },
  { label: "v2 Real (231)", val: 66.2 },
  { label: "v3 Dry-Run", val: 78.9 },
  { label: "v3 Core", val: 92.2 },
  { label: "v3 Dual", val: 91.3 },
];

function SiriusGateAside() {
  const W = 460;
  const H = 208;
  const topY = 18;
  const botY = 176;
  const chartH = botY - topY;
  const minV = 50;
  const maxV = 100;
  const gateY = botY - ((88 - minV) / (maxV - minV)) * chartH;

  return (
    <aside className="ms-aside" aria-labelledby="sirius-gate-title">
      <div>
        <p className="ms-kicker">RELEASE GATE DISCIPLINE</p>
        <h2 id="sirius-gate-title" className="ms-aside-title">
          91.3% Precision and 96.0% Recall on 231 Real Recorded Mac Windows
        </h2>
        <p className="ms-aside-body">
          Every Sirius checkpoint is graded by <code>eval_v3_gate.py</code> on 231 real windows I recorded and locked
          before training, plus 364 unseen <code>SiriusBench</code> trails. The Nov 26 dry-run hit 78.9% precision and
          failed the 88% gate; only after rebalancing synthetic class priors and toolbar noise did the Nov 28 $0 Mac
          run clear every gate (91.3% dual-router precision, 0 SiriusBench false nudges).
        </p>
      </div>
      <div>
        <svg
          viewBox={`0 0 ${W} ${H}`}
          style={{ width: "100%", height: "auto", display: "block" }}
          role="img"
          aria-label="Sirius rabbit-hole precision climbing from 61.6% untuned baseline and 66.2% v2 to 92.2% v3 Core and 91.3% v3 Dual Router above the 88% release gate"
        >
          {[100, 90, 80, 70, 60, 50].map((t) => {
            const y = botY - ((t - minV) / (maxV - minV)) * chartH;
            return (
              <g key={t}>
                <line x1="10" y1={y} x2="414" y2={y} stroke="var(--ms-hairline)" strokeWidth="1" />
                <text x="454" y={y + 3} textAnchor="end" fontSize="10" fontFamily="var(--mono)" fill="var(--ms-ink-muted)">
                  {t}%
                </text>
              </g>
            );
          })}

          <line
            x1="10"
            y1={gateY}
            x2="414"
            y2={gateY}
            stroke="var(--ms-accent)"
            strokeWidth="1.4"
            strokeDasharray="5 4"
          />
          <text x="14" y={gateY - 5} fontSize="9.5" fontFamily="var(--mono)" fill="var(--ms-accent-ink)">
            88% RELEASE GATE
          </text>

          {SIRIUS_GATE_BARS.map((b, i) => {
            const h = ((b.val - minV) / (maxV - minV)) * chartH;
            const x = 22 + i * 66;
            const passed = b.val >= 88;
            return (
              <g key={b.label}>
                <rect
                  x={x}
                  y={botY - h}
                  width="36"
                  height={h}
                  rx="4"
                  fill={passed ? "var(--ms-accent)" : "var(--ms-bar-muted)"}
                />
                <text
                  x={x + 18}
                  y={botY - h - 6}
                  textAnchor="middle"
                  fontSize="9.5"
                  fontFamily="var(--mono)"
                  fill="var(--ms-ink)"
                >
                  {b.val}%
                </text>
                <text
                  x={x + 18}
                  y={botY + 16}
                  textAnchor="middle"
                  fontSize="8.5"
                  fontFamily="var(--mono)"
                  fill="var(--ms-ink-muted)"
                >
                  {b.label}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
    </aside>
  );
}

/* ============================================================
   Main Page Component (/models/)
   ============================================================ */
export default function ModelsSpotlightPage() {
  const [filter, setFilter] = useState("all");

  const visibleRows = useMemo(
    () => (filter === "all" ? COMPARISON_MATRIX : COMPARISON_MATRIX.filter((r) => r.category === filter)),
    [filter]
  );

  const visibleDeepDives = useMemo(
    () => (filter === "all" ? DEEP_DIVE_MODELS : DEEP_DIVE_MODELS.filter((m) => m.category === filter)),
    [filter]
  );

  return (
    <div className="ms-page">
      {/* 1. HERO & COMPUTE LEDGER */}
      <header className="ms-hero">
        <div className="ms-hero-inner">
          <a href="/" className="ms-back">
            <ArrowLeft size={14} aria-hidden="true" /> Portfolio home
          </a>

          <p className="ms-kicker">
            <span className="ms-kicker-dot" aria-hidden="true" />
            {SPOTLIGHT_HERO.kicker}
          </p>

          <div className="ms-hero-main">
            <div className="ms-hero-copy">
              <h1 className="ms-hero-title">
                <span className="ms-hero-line">
                  <span>{SPOTLIGHT_HERO.titleLines[0]}</span>
                </span>
                <span className="ms-hero-line">
                  <span className="ms-accent-word">{SPOTLIGHT_HERO.titleLines[1]}</span>
                </span>
              </h1>
              <p className="ms-hero-lede">{SPOTLIGHT_HERO.lede}</p>
              <div className="ms-hero-actions">
                <a className="ab-btn is-primary" href="#deep-dives">
                  <span>Explore the models</span>
                  <ArrowDown size={15} aria-hidden="true" />
                </a>
                <a className="ab-btn" href="#cost-ledger">
                  <span>Real GPU &amp; $0 Mac costs</span>
                </a>
              </div>
            </div>

            <div className="ms-hero-ledger" aria-label="Verified compute ledger">
              {SPOTLIGHT_HERO.ledger.map((item) => (
                <div key={item.label} className="ms-ledger-row">
                  {item.label}
                  <strong>{item.value}</strong>
                  <span className="ms-ledger-note">{item.note}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="ms-counters-row">
            {SPOTLIGHT_HERO.counters.map((c) => (
              <div key={c.label}>
                <div className="ms-counter-val">{c.value}</div>
                <div className="ms-counter-lbl">{c.label}</div>
              </div>
            ))}
            <div>
              <div className="ms-counter-val">26x</div>
              <div className="ms-counter-lbl">RunPod GPU speedup vs fanless M4 Air</div>
            </div>
          </div>
        </div>
      </header>

      {/* 2. FRAME WITH HAIRLINES */}
      <div className="ms-frame-shell">
        <div className="ms-frame-inner">
          <div className="ms-hairline-rail ms-hairline-rail--left" aria-hidden="true" />
          <div className="ms-hairline-rail ms-hairline-rail--right" aria-hidden="true" />

          {/* SIDE-BY-SIDE COMPARISON MATRIX */}
          <section id="comparison-matrix" className="ms-section" aria-labelledby="matrix-heading">
            <div className="ms-section-head">
              <div>
                <p className="ms-kicker">01 · Side-by-Side Comparison Matrix</p>
                <h2 id="matrix-heading" className="ms-section-title">
                  Every custom model, agent, skill and benchmark in one table.
                </h2>
                <p className="ms-section-sub">
                  Filter by category or select any project name to jump to its architecture, benchmarks, lineage graph
                  and cost ledger.
                </p>
              </div>
            </div>

            <div className="ms-filter-bar" role="group" aria-label="Filter models and agents">
              {MATRIX_FILTERS.map((f) => (
                <button
                  key={f.id}
                  type="button"
                  className="ms-filter-btn"
                  aria-pressed={filter === f.id}
                  onClick={() => setFilter(f.id)}
                >
                  {f.label}
                </button>
              ))}
            </div>

            <div className="ms-matrix-table-wrap">
              <table className="ms-matrix-table">
                <thead>
                  <tr>
                    <th>Model / Agent</th>
                    <th>Why It Exists</th>
                    <th>Architecture &amp; Params</th>
                    <th>Training / Method</th>
                    <th>Runtime</th>
                    <th>Verified Benchmark</th>
                    <th>Train + Inference Cost</th>
                  </tr>
                </thead>
                <tbody>
                  {visibleRows.map((row) => (
                    <tr key={row.id}>
                      <td data-label="Model / Agent">
                        <a className="ms-matrix-name" href={row.anchor}>
                          <span>{row.name}</span>
                        </a>
                        <div>
                          <span className="ms-matrix-badge">{row.status}</span>
                        </div>
                      </td>
                      <td data-label="Why It Exists">{row.purpose}</td>
                      <td data-label="Architecture & Params" className="ms-mono-cell">
                        {row.architecture}
                      </td>
                      <td data-label="Training / Method">{row.method}</td>
                      <td data-label="Runtime" className="ms-mono-cell">
                        {row.runtime}
                      </td>
                      <td data-label="Verified Benchmark" className="ms-mono-cell">
                        <strong>{row.headline}</strong>
                      </td>
                      <td data-label="Train + Inference Cost" className="ms-mono-cell">
                        <strong>{row.trainCost}</strong>
                        <div style={{ marginTop: 3 }}>{row.inferCost}</div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          {/* 3. PER-MODEL DEEP-DIVE CARDS */}
          <section id="deep-dives" className="ms-section" aria-labelledby="deep-heading">
            <div className="ms-section-head">
              <div>
                <p className="ms-kicker">02 · Deep Dives, Lineage &amp; Interactive Graphs</p>
                <h2 id="deep-heading" className="ms-section-title">
                  Why each model exists, how data flows through it, and what the tests say.
                </h2>
              </div>
            </div>

            <div className="ms-deep-grid">
              {visibleDeepDives.map((model, i) => (
                <Reveal as="article" key={model.id} id={`deep-${model.id}`} className="ms-card" delay={i * 40}>
                  <div className="ms-card-top">
                    <span className="ms-card-tag">{model.tag}</span>
                    <span className="ms-card-meta">{model.metaRight}</span>
                  </div>

                  <h3 className="ms-card-title">{model.name}</h3>
                  <p className="ms-card-status">{model.status}</p>
                  <p className="ms-card-desc">{model.summary}</p>

                  <ModelMediaPreview model={model} />

                  <p className="ms-subkicker">Why I built it</p>
                  <p className="ms-why">{model.why}</p>

                  <p className="ms-subkicker">Architecture &amp; data lineage (click or hover a stage)</p>
                  <ModelLineageDag modelName={model.name} lineage={model.lineage} />

                  <p className="ms-subkicker">Verified benchmarks &amp; training curves</p>
                  <ModelCharts model={model} />

                  <div className="ms-cost-block" aria-label={`${model.name} cost breakdown`}>
                    <div className="ms-cost-row">
                      <span>Local $0 Mac runs</span>
                      <strong>{model.costs.local}</strong>
                    </div>
                    <div className="ms-cost-row">
                      <span>RunPod GPU spend</span>
                      <strong>{model.costs.cloud}</strong>
                    </div>
                    <div className="ms-cost-row">
                      <span>Ongoing inference</span>
                      <strong>{model.costs.inference}</strong>
                    </div>
                  </div>

                  <CardLinks links={model.links} />
                </Reveal>
              ))}
            </div>
          </section>

          {/* 4. SIRIUSBENCH RELEASE GATE ASIDE */}
          <SiriusGateAside />

          {/* 5. AGENT INFRASTRUCTURE & PORTABLE SKILLS */}
          {(filter === "all" || filter === "agent") && (
            <section id="lab-agents" className="ms-section" aria-labelledby="agents-heading">
              <div className="ms-section-head">
                <div>
                  <p className="ms-kicker">03 · Local Agents, Observability &amp; Skills</p>
                  <h2 id="agents-heading" className="ms-section-title">
                    Agents need caps, black-box recorders and cited receipts.
                  </h2>
                </div>
              </div>

              <div className="ms-tooling-grid">
                {AGENT_TOOLING_CARDS.map((card, i) => (
                  <Reveal as="article" key={card.id} className="ms-tool-card" delay={i * 40}>
                    <span className="ms-card-tag" style={{ alignSelf: "flex-start" }}>
                      {card.tag}
                    </span>
                    <div className="ms-tool-head">
                      <h3 className="ms-tool-title">{card.title}</h3>
                      <span className="ms-tool-stat">{card.stat}</span>
                    </div>
                    <p className="ms-why" style={{ marginTop: 0 }}>
                      {card.why}
                    </p>
                    <p className="ms-bar-detail">{card.detail}</p>
                    <CardLinks links={card.links} />
                  </Reveal>
                ))}
              </div>
            </section>
          )}

          {/* 6. COMPLETE TRAINING & INFERENCE COST LEDGER */}
          <section id="cost-ledger" className="ms-section" aria-labelledby="cost-heading">
            <div className="ms-section-head">
              <div>
                <p className="ms-kicker">04 · Training &amp; Inference Cost Ledger</p>
                <h2 id="cost-heading" className="ms-section-title">
                  Rehearse for $0 on Apple Silicon. Rent CUDA by the minute. Run offline free.
                </h2>
                <p className="ms-section-sub">
                  Every model starts with a $0 local dry-run and anti-leakage check on my 16 GB M4 Mac before a RunPod
                  pod is spun up. Once quantized to int8 ONNX, int4 or Q4_K_M GGUF, ongoing inference costs $0.00.
                </p>
              </div>
            </div>

            <div className="ms-matrix-table-wrap">
              <table className="ms-matrix-table">
                <thead>
                  <tr>
                    <th>Project</th>
                    <th>$0 Local M4 Mac Work</th>
                    <th>RunPod GPU Pods Used</th>
                    <th>Cloud GPU Bill</th>
                    <th>Ongoing Inference</th>
                  </tr>
                </thead>
                <tbody>
                  {COST_LEDGER_SUMMARY.map((row) => (
                    <tr key={row.project}>
                      <td data-label="Project">
                        <strong style={{ color: "var(--ms-ink)" }}>{row.project}</strong>
                      </td>
                      <td data-label="$0 Local M4 Mac Work" className="ms-mono-cell">
                        {row.macRuns}
                      </td>
                      <td data-label="RunPod GPU Pods Used" className="ms-mono-cell">
                        {row.gpuPods}
                      </td>
                      <td data-label="Cloud GPU Bill" className="ms-mono-cell">
                        <strong>{row.gpuTotal}</strong>
                      </td>
                      <td data-label="Ongoing Inference" className="ms-mono-cell">
                        {row.inference}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="ms-media-note">
              *Hermione ($19.06) and Hedwig ($2.45) log exact RunPod totals ($21.51 combined). Sirius v1 records its 48
              GB MIG RTX PRO 6000 Qwen3-32B distillation against its approved ~$15 to $40 budget without an exact
              invoice line in the repo; shipped Sirius v3-local cost $0.00 on M4.
            </p>
          </section>

          {/* 7. TECHNICAL ESSAYS */}
          <section className="ms-section" aria-labelledby="essays-heading">
            <div className="ms-section-head">
              <div>
                <p className="ms-kicker">05 · Field Notes from Training</p>
                <h2 id="essays-heading" className="ms-section-title">
                  Three lessons that showed up across every run.
                </h2>
              </div>
            </div>

            <div className="ms-essays">
              {TECHNICAL_ESSAYS.map((essay) => (
                <article key={essay.title} className="ms-essay-row">
                  <div>
                    <p className="ms-kicker">{essay.kicker}</p>
                    <h3 className="ms-essay-title">{essay.title}</h3>
                    <p className="ms-essay-body">{essay.body}</p>
                    <div style={{ marginTop: 20 }}>
                      <a
                        className="ab-text-link"
                        href={essay.href}
                        {...(essay.href.endsWith(".html") ? { target: "_blank", rel: "noopener noreferrer" } : {})}
                      >
                        <span>{essay.cta}</span>
                        <ArrowUpRight size={15} aria-hidden="true" />
                      </a>
                    </div>
                  </div>

                  <div className="ms-essay-media">
                    {essay.shot ? (
                      <img src={essay.shot} alt={essay.shotAlt} loading="lazy" decoding="async" />
                    ) : (
                      <div className="ms-essay-chart">
                        <div className="ms-sim-bar">
                          <span>HELD-OUT ACCURACY · M4 LOCAL</span>
                          <span>$0 INFERENCE</span>
                        </div>
                        <div className="ms-essay-cards">
                          {essay.metrics.map(([k, v]) => (
                            <div key={k} className="ms-essay-stat">
                              <span>{k}</span>
                              <strong>{v}</strong>
                            </div>
                          ))}
                        </div>
                        <div className="ms-essay-bars" aria-hidden="true">
                          {essay.bars.map((b) => (
                            <div key={b.label} className="ms-essay-col">
                              <span>{b.pct}%</span>
                              <div
                                className={`ms-essay-bar ${b.accent ? "" : "is-muted"}`}
                                style={{ height: `${Math.max(14, b.pct * 0.78)}px` }}
                              />
                              <span>{b.label}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </article>
              ))}
            </div>
          </section>

          {/* 8. IN THE LAB */}
          <aside className="ms-lab-note" aria-label="In the lab">
            <p className="ms-kicker">{IN_THE_LAB.kicker}</p>
            <p>{IN_THE_LAB.note}</p>
          </aside>
        </div>
      </div>
    </div>
  );
}
