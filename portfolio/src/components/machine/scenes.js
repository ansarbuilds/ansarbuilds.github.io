// The apps that open on the laptop as the home page scrolls, in order.
// Words and numbers come from site.js; this adds each scene's colours and
// where to get the app.
import { PALETTES } from "../universe/palettes.js";
import { NOW, SHIPPED } from "../../data/site.js";

const shipped = (slug) => SHIPPED.find((item) => item.slug === slug);

const APPS = [
  { id: "shipped-hermione", slug: "hermione", name: "Hermione", icon: "/shots/dock/hermione.png", ink: "#ffffff", get: { on: "Mac, iPad and iPhone", state: "Released, open source", label: "Download for Mac", href: "https://github.com/ansarbuilds/Hermione/releases" },
    line: shipped("hermione").line,
    text: "Ask for a change in plain words. A 2B model that lives in the app picks the right tool and does it, offline.",
    proof: ["95.8%", "of 240 unseen requests done exactly right"], cta: "The full story" },
  { id: "shipped-saywhen", slug: "saywhen", name: "saywhen", icon: "/shots/dock/saywhen.png", ink: "#ffffff", get: { on: "Mac and Windows", state: "Public beta, open source", label: "Download the beta", href: "https://github.com/ansarbuilds/saywhen/releases/tag/v0.3.0" },
    line: shipped("saywhen").line,
    text: "The webcam and the microphone have to agree you're talking to it. Then you get a moment to stop it before anything is sent.",
    proof: ["34/34", "spoken commands cleaned up exactly in my replay test"], cta: "The full story" },
  { id: "shipped-haloscript", slug: "haloscript", name: "Haloscript", icon: "/shots/dock/haloscript.png", ink: "#ffffff", get: { on: "Mac, iPad and iPhone", state: "On the App Store", label: "View on the App Store", href: "https://apps.apple.com/ca/app/haloscript/id6820670080" },
    line: shipped("haloscript").line,
    text: "Shuffle scenes on a corkboard until the story works, then open one and write. It syncs through your own iCloud.",
    proof: ["3", "Apple platforms, live on the App Store"], cta: "The full story" },
  { id: "now", slug: "sirius", name: "Sirius", icon: "/shots/dock/sirius.png", ink: "#ffffff", get: { on: "Mac", state: "Beta, in progress", label: "Try the models", href: "https://huggingface.co/spaces/ansarbuilds/sirius-demo" }, tag: "Building now",
    line: NOW.line,
    text: "It notices when you've slipped into a rabbit hole, waits two minutes, then offers one gentle way back.",
    proof: ["0", "false nudges while on task in the held-out test"], cta: "Read more", fine: NOW.note },
  { id: "hedwig", slug: "hedwig", name: "Hedwig", icon: "/shots/dock/hedwig.svg", ink: "#ffffff", get: { on: "Any browser", state: "Open source", label: "Try the live demo", href: "https://huggingface.co/spaces/ansarbuilds/hedwig-demo" },
    line: "A language model I built from random numbers.",
    text: "This is a real run. At every step the model weighs its options and picks one. The bars are the chances it gave each word.",
    proof: ["$2.45", "of rented GPU time to reach 286.7M parameters"], cta: "How I built it" },
];

// Colours come from the world each one lives in.
export const SCENES = APPS.map((app) => ({ ...app, bg: PALETTES[app.slug].bg, glow: PALETTES[app.slug].glow, accent: PALETTES[app.slug].accent }));
