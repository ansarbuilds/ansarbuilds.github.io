import { test } from "node:test";
import assert from "node:assert/strict";
import {
  AGENT_TOOLING_CARDS,
  COMPARISON_MATRIX,
  COST_LEDGER_SUMMARY,
  DEEP_DIVE_MODELS,
  IN_THE_LAB,
  SIRIUS_LIVE_CASES,
  SIRIUS_MPS_LOSS,
  SPOTLIGHT_HERO,
  TECHNICAL_ESSAYS,
} from "./modelsSpotlight.js";
import { isPublicLink } from "./site.js";
import { parseTarget, pathForRoute, routeFromLegacyHash, routeFromPath } from "../lib/routes.js";
import { titleForRoute } from "../lib/routeTitle.js";

function collectStrings(value, out = []) {
  if (typeof value === "string") out.push(value);
  else if (Array.isArray(value)) value.forEach((item) => collectStrings(item, out));
  else if (value && typeof value === "object") Object.values(value).forEach((item) => collectStrings(item, out));
  return out;
}

test("models route resolves from path, legacy hash and deep-dive anchors", () => {
  assert.equal(routeFromPath("/models/"), "models");
  assert.equal(routeFromPath("/models"), "models");
  assert.equal(routeFromPath("/models/index.html"), "models");
  assert.equal(pathForRoute("models"), "/models/");
  assert.equal(routeFromLegacyHash("models"), "models");
  assert.equal(titleForRoute("models"), "Models & Agents · Mohamed Ansar");
  const target = parseTarget("/models/#deep-sirius", new URL("https://ansarbuilds.dev/"));
  assert.deepEqual(target, { route: "models", section: "deep-sirius", legacy: false });
});

test("spotlight copy follows house style (no em dashes) and never links private repos", () => {
  const all = [
    SPOTLIGHT_HERO,
    COMPARISON_MATRIX,
    DEEP_DIVE_MODELS,
    AGENT_TOOLING_CARDS,
    COST_LEDGER_SUMMARY,
    TECHNICAL_ESSAYS,
    IN_THE_LAB,
    SIRIUS_LIVE_CASES,
  ];
  for (const text of collectStrings(all)) {
    assert.ok(!text.includes("—"), `em dash found in spotlight copy: ${text}`);
  }

  for (const item of [...DEEP_DIVE_MODELS, ...AGENT_TOOLING_CARDS]) {
    for (const link of item.links || []) {
      if (!link.locked) {
        assert.ok(isPublicLink(link.href), `${item.id} links private repo: ${link.href}`);
        assert.ok(
          !/github\.com\/ansarbuilds\/(padfoot|Robin|site-recon|ai-digital-double)\b/i.test(link.href),
          `${item.id} links private repo: ${link.href}`
        );
      }
    }
  }
});

test("every deep-dive lineage DAG has valid node edges and Sirius loss curve decreases monotonically at endpoints", () => {
  for (const model of DEEP_DIVE_MODELS) {
    const ids = new Set(model.lineage.nodes.map((n) => n.id));
    assert.ok(ids.size >= 4, `${model.id} should have at least 4 lineage stages`);
    for (const [from, to] of model.lineage.edges) {
      assert.ok(ids.has(from), `${model.id} missing source node ${from}`);
      assert.ok(ids.has(to), `${model.id} missing target node ${to}`);
    }
  }
  assert.equal(SIRIUS_MPS_LOSS[0].step, 50);
  assert.equal(SIRIUS_MPS_LOSS.at(-1).step, 1500);
  assert.ok(SIRIUS_MPS_LOSS.at(-1).loss < SIRIUS_MPS_LOSS[0].loss);
});
