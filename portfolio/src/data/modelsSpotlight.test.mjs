import { test } from "node:test";
import assert from "node:assert/strict";
import {
  COMPARISON_MATRIX,
  COST_LEDGER_SUMMARY,
  DEEP_DIVE_MODELS,
  HOME_MODELS,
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
  const target = parseTarget("/models/#deep-hermione", new URL("https://ansarbuilds.dev/"));
  assert.deepEqual(target, { route: "models", section: "deep-hermione", legacy: false });
});

test("spotlight focuses strictly on Hermione AI and Hedwig with house style and public links", () => {
  assert.deepEqual(HOME_MODELS.map((m) => m.id), ["hermione", "hedwig"]);
  assert.deepEqual(DEEP_DIVE_MODELS.map((m) => m.id), ["hermione", "hedwig"]);

  const all = [
    SPOTLIGHT_HERO,
    COMPARISON_MATRIX,
    HOME_MODELS,
    DEEP_DIVE_MODELS,
    COST_LEDGER_SUMMARY,
    TECHNICAL_ESSAYS,
  ];
  for (const text of collectStrings(all)) {
    assert.ok(!text.includes("—"), `em dash found in spotlight copy: ${text}`);
  }

  for (const item of DEEP_DIVE_MODELS) {
    for (const link of item.links || []) {
      if (!link.locked) assert.ok(isPublicLink(link.href), `${item.id} links private repo: ${link.href}`);
    }
  }
});

test("every deep-dive lineage DAG has valid node edges", () => {
  for (const model of DEEP_DIVE_MODELS) {
    const ids = new Set(model.lineage.nodes.map((n) => n.id));
    assert.ok(ids.size >= 4, `${model.id} should have at least 4 lineage stages`);
    for (const [from, to] of model.lineage.edges) {
      assert.ok(ids.has(from), `${model.id} missing source node ${from}`);
      assert.ok(ids.has(to), `${model.id} missing target node ${to}`);
    }
  }
});
