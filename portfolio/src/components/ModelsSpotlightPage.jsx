import { useMemo, useState } from "react";
import { ArrowDown, ArrowLeft, ArrowUpRight, Lock, Play } from "lucide-react";
import {
  COMPARISON_MATRIX,
  COST_LEDGER_SUMMARY,
  DEEP_DIVE_MODELS,
  MATRIX_FILTERS,
  SPOTLIGHT_HERO,
  TECHNICAL_ESSAYS,
} from "../data/modelsSpotlight";
import { isPublicLink } from "../data/site";
import { Button, Reveal } from "./bits";
import "./ModelsSpotlightPage.css";

/* ============================================================
   Kahn's longest-path DAG layout & downstream impact chain,
   adapted from DataLineageExplorer.jsx for Hermione & Hedwig.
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

  const topY = 18;
  const botY = 92;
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
    </div>
  );
}

function ModelVideoPreview({ model }) {
  const [playing, setPlaying] = useState(false);
  const [clip, setClip] = useState("primary");
  const { video } = model;
  const src = clip === "secondary" && video.secondarySrc ? video.secondarySrc : video.src;
  const poster = clip === "secondary" && video.secondaryPoster ? video.secondaryPoster : video.poster;
  const title = clip === "secondary" && video.secondaryLabel ? video.secondaryLabel : video.title;

  return (
    <div className="ms-film-frame">
      <div className="ms-video-box">
        {playing ? (
          <video key={src} src={src} poster={poster} controls autoPlay playsInline preload="metadata" />
        ) : (
          <>
            <img className="ms-video-poster" src={poster} alt={title} loading="lazy" decoding="async" />
            <div className="ms-video-poster-scrim">
              <span className="ms-video-badge">FILM · {video.duration}</span>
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
      {video.secondarySrc && (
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
            1. {video.title}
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
            2. {video.secondaryLabel}
          </button>
        </div>
      )}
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

const GATE_BARS = [
  { label: "Base 2B", val: 42.5, pass: false },
  { label: "Held 4B", val: 74.8, pass: false },
  { label: "Herm 2B", val: 95.8, pass: true },
  { label: "2B+Web", val: 96.7, pass: true },
  { label: "Hed 14M", val: 92.5, pass: true },
  { label: "Hed 287M", val: 98.3, pass: true },
];

function ReleaseGateAside() {
  const W = 460;
  const H = 208;
  const topY = 18;
  const botY = 176;
  const chartH = botY - topY;
  const minV = 30;
  const maxV = 100;
  const gateY = botY - ((85 - minV) / (maxV - minV)) * chartH;

  return (
    <aside className="ms-aside" aria-labelledby="release-gate-title">
      <div>
        <p className="ms-kicker">RELEASE GATE DISCIPLINE</p>
        <h2 id="release-gate-title" className="ms-aside-title">
          Every Shipped Checkpoint Cleared Its Held-Out Gate
        </h2>
        <p className="ms-aside-body">
          Hermione AI requires 85% exact match on 240 unseen multi-tool requests: both 2B v2 models cleared at 95.8%
          and 96.7%, while Qwen3-4B scored 74.8% and was held back automatically. Hedwig climbed from 92.5% DPO
          win-rate on a MacBook Air ($0) to 98.3% at 286.7M on a single RTX 4090 ($1.70).
        </p>
      </div>
      <div>
        <svg
          viewBox={`0 0 ${W} ${H}`}
          style={{ width: "100%", height: "auto", display: "block" }}
          role="img"
          aria-label="Hermione exact match (42.5% base, 74.8% held-back 4B, 95.8% 2B, 96.7% 2B+Web) and Hedwig DPO win-rate (92.5% 14M, 98.3% 287M) against the 85% release gate"
        >
          {[100, 85, 70, 50, 30].map((t) => {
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
            85% RELEASE GATE
          </text>

          {GATE_BARS.map((b, i) => {
            const h = ((b.val - minV) / (maxV - minV)) * chartH;
            const x = 22 + i * 66;
            return (
              <g key={b.label}>
                <rect
                  x={x}
                  y={botY - h}
                  width="36"
                  height={h}
                  rx="4"
                  fill={b.pass ? "var(--ms-accent)" : "var(--ms-bar-muted)"}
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

export default function ModelsSpotlightPage() {
  const [filter, setFilter] = useState("all");

  const visibleRows = useMemo(
    () => (filter === "all" ? COMPARISON_MATRIX : COMPARISON_MATRIX.filter((r) => r.family === filter)),
    [filter]
  );

  const visibleDeepDives = useMemo(
    () => (filter === "all" ? DEEP_DIVE_MODELS : DEEP_DIVE_MODELS.filter((m) => m.family === filter)),
    [filter]
  );

  return (
    <div className="ms-page">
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
                  <span>Explore Hermione &amp; Hedwig</span>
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

      <div className="ms-frame-shell">
        <div className="ms-frame-inner">
          <div className="ms-hairline-rail ms-hairline-rail--left" aria-hidden="true" />
          <div className="ms-hairline-rail ms-hairline-rail--right" aria-hidden="true" />

          <section id="comparison-matrix" className="ms-section" aria-labelledby="matrix-heading">
            <div className="ms-section-head">
              <div>
                <p className="ms-kicker">01 · Side-by-Side Comparison Matrix</p>
                <h2 id="matrix-heading" className="ms-section-title">
                  Every shipped Hermione AI and Hedwig checkpoint in one table.
                </h2>
                <p className="ms-section-sub">
                  Filter by model family or select a checkpoint to jump to its architecture, benchmarks, lineage graph
                  and cost ledger.
                </p>
              </div>
            </div>

            <div className="ms-filter-bar" role="group" aria-label="Filter models">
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
                    <th>Checkpoint</th>
                    <th>Why It Exists</th>
                    <th>Architecture &amp; Size</th>
                    <th>Training Method</th>
                    <th>Runtime</th>
                    <th>Verified Benchmark</th>
                    <th>Train + Inference Cost</th>
                  </tr>
                </thead>
                <tbody>
                  {visibleRows.map((row) => (
                    <tr key={row.id}>
                      <td data-label="Checkpoint">
                        <a className="ms-matrix-name" href={row.anchor}>
                          <span>{row.name}</span>
                        </a>
                        <div>
                          <span className="ms-matrix-badge">{row.status}</span>
                        </div>
                      </td>
                      <td data-label="Why It Exists">{row.purpose}</td>
                      <td data-label="Architecture & Size" className="ms-mono-cell">
                        {row.architecture}
                      </td>
                      <td data-label="Training Method">{row.method}</td>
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

                  <ModelVideoPreview model={model} />

                  <p className="ms-subkicker">Why I built it</p>
                  <p className="ms-why">{model.why}</p>

                  <p className="ms-subkicker">Architecture &amp; data lineage (click or hover a stage)</p>
                  <ModelLineageDag modelName={model.name} lineage={model.lineage} />

                  <p className="ms-subkicker">Verified benchmarks</p>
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

          <ReleaseGateAside />

          <section id="cost-ledger" className="ms-section" aria-labelledby="cost-heading">
            <div className="ms-section-head">
              <div>
                <p className="ms-kicker">03 · Training &amp; Inference Cost Ledger</p>
                <h2 id="cost-heading" className="ms-section-title">
                  Rehearse for $0 on Apple Silicon. Rent CUDA by the minute. Run offline free.
                </h2>
                <p className="ms-section-sub">
                  Both model families started with $0 local rehearsals on my 16 GB M4 Mac before renting RunPod GPUs by
                  the minute. Total logged GPU spend across both: $21.51. Ongoing inference: $0.00.
                </p>
              </div>
            </div>

            <div className="ms-matrix-table-wrap">
              <table className="ms-matrix-table">
                <thead>
                  <tr>
                    <th>Model Family</th>
                    <th>$0 Local M4 Mac Work</th>
                    <th>RunPod GPU Pods Used</th>
                    <th>Cloud GPU Bill</th>
                    <th>Ongoing Inference</th>
                  </tr>
                </thead>
                <tbody>
                  {COST_LEDGER_SUMMARY.map((row) => (
                    <tr key={row.project}>
                      <td data-label="Model Family">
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
          </section>

          <section className="ms-section" aria-labelledby="essays-heading">
            <div className="ms-section-head">
              <div>
                <p className="ms-kicker">04 · Field Notes from Training</p>
                <h2 id="essays-heading" className="ms-section-title">
                  Two lessons that shaped both models.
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
                    <img src={essay.shot} alt={essay.shotAlt} loading="lazy" decoding="async" />
                  </div>
                </article>
              ))}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
