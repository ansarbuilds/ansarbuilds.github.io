# Mohamed Ansar, portfolio

The source for [ansarbuilds.dev](https://ansarbuilds.dev). React 19, Vite 8 and Tailwind v4, with one hand-written WebGL shader.

## The story the home page tells

One page, in this order (`src/components/Home.jsx`, copy in `src/data/site.js`):

1. **The apps** (`machine/Machine.jsx`, `#top` to `#hedwig`): the headline, a word about the film, then Hermione, saywhen, Haloscript, Sirius (`#now`) and Hedwig, each in a window that floats in its own world. Scenes are in `machine/scenes.js`; what each app does is in `machine/demos.jsx`. Those are small re-creations, not recordings, except that Hedwig's words and chances are the start of the real run in `data/hedwigRun.js` (a unit test keeps them equal). Each runs once, then stops; Replay runs it again. Phones dock the window under the nav.
2. **Results** (`#results`): Hermione's release test, from `data/modelsSpotlight.js`.
3. **Models** (`#models`): the film about Hermione AI and Hedwig.
4. **Get them** (`#get`): every app, where it runs and where to get it.
5. **Why I build** (`#about`) and the code numbers, **How I build** (`#how`) and **Contact** (`#contact`).

**The film.** One film plays behind the whole page (`src/components/universe/`): a black hole, a tunnel of code, a city with trains, an ocean of sound, a ringed planet, a galaxy and the inside of a neural network. None of it is video. `worlds.js` holds one WebGL2 shader per world, with its solid 3D machinery, `ship.js` is the craft that leads through all of them, its armour reflecting whichever world it is in, and `flight.js` is where it and its two wingmen fly. `palettes.js` holds one strict palette per world, used by the ship, the film's grade and the page's own colours. `sound.js` makes the sound live (a chord and air per world, engines, portals); it loads and plays only after the visitor turns it on. `engine.js` draws it all with depth of field, light shafts, glow, lens streaks and the portals, and smooths each frame with the ones before it. `emblem.js` builds each app's icon out of about 98,000 grains, which then fuse into one solid slab. `Universe.jsx` runs it. A section picks its world with `data-world`; project pages and `/work/` use the same film, and `Filmed.jsx` puts the models page and Hedwig's page inside it. The film has a story (`story.js`, with its models and explosions in `foes.js`): the ship flies through the apps' worlds with hunters after it, a ship launches from each app's emblem and joins, and together they bring down a colossus behind the contact section. No shot flashes more than three times a second. The visitor flies the ship: the pointer steers, a click or tap on the background fires and rolls. It loads after the page, stops in a hidden tab, draws up to 2.5 million pixels (ships and emblems at full size, worlds smaller and rebuilt from several frames), lowers its own detail on a slow machine, has a pause button, and holds a still frame for reduced motion or a computer with no graphics chip. Home, `/models/` and `/work/hedwig/` are always dark because of it.

**The opening.** A film of two minutes and twenty seconds, made in Blender, tells how AI got here and what I made with it. A robot is promised in 1958 to walk, talk, see and write. It can't, so a train takes it away, and it waits out the winter under the snow until someone comes with a lantern. It learns chess in a taxi in 1997, gets two graphics cards on the subway in 2012, plays AlphaGo's move 37 and reads the 2017 paper on a bullet train, folds a protein in a submarine in 2020, talks back on a jet in 2022, and ends up beside me at a desk, building the apps. It plays once a visit at the top of the home page, silent unless asked; a real scroll or Escape ends it for that visit, Skip ends it for good, and a button in the hero plays it again with sound. `Opening.jsx` plays `public/opening/film.mp4` (`film-small.mp4` on phones) and sets the narrator's words from `cues.js` over it, so they stay real text. If the browser can't play it, or it takes more than eight seconds to start, the page just opens. The dates and claims are history, so check a source before changing one. The people in it are made up.

To make it again you need Blender 5 with the MPFB add-on, ffmpeg and a Mac (it uses the system's fonts and Metal). Each scene is one file in `film/`, named by its year. `kit.py` holds the shapes, `robot.py` the joints, `android.py` the robot and its paint, `people.py` the people, `world.py` the surfaces, camera and renderer, and `film/logos/` the companies' marks, from Simple Icons. `hands.py` (the robot) and `grip.py` (people) work out how a hand holds a thing, and check that no finger goes through it. Surfaces, skies and props are public domain, from Poly Haven; `fetch.py` downloads them into `$LAB/assets`. The people are made from MakeHuman's public-domain parts, in `$LAB/mh`. The protein is a real one, PDB 6Y4F. The voice is two Kokoro voices blended, run on the Mac. `film/sound/film.py` holds the score, played on the VSCO 2 Community Edition orchestra samples (CC0), and the effects, which it makes itself.

```bash
export LAB=/some/folder
film/render.sh s2016 48,170            # a look at two frames
film/score.sh                          # the voice, the music and the effects
film/render.sh                         # every frame; skips those already there
film/finish.sh public/opening          # once all ten scenes are there
```

A frame takes about ten seconds at 1280 wide on an M4, two or three times that at 1600 (`W=1600 N=32`); `finish.sh` uses the wider frames where a scene has them all. If a line moves, change it in both `film/sound/` and `cues.js`.

**The modelled crafts.** The lead ship, the colossus and the hunters are built in Blender by the scripts in `models/` (`forge.py` is the kit, `finish.py` the paint and the baking). `blender -b --python models/ship.py -- look` renders stills into `$SHOTS`; `-- bake` writes the shape to `src/components/universe/models/` and the paint as PNGs into `$SHOTS`, which `cwebp` turns into `[kind]-[colour|stuff|normal].webp`, plus a half-size `-small` set for phones. `meshes.js` draws them with their own shadows. They are fetched after the first picture; until then, with data saver on, or if they fail, the simpler ships in `ship.js` and `foes.js` stand in.

`ring.py` (a twelfth of a station) and `city.py` (five towers, a stretch of line, two train cars and a freighter in one file, big pieces first: `order.py`) and `tunnel.py` (two slices of wall and the three rings of a gate) build the worlds themselves. `sets.js` repeats each world's camera and says where every copy stands; while they show, `uBare` tells the shader in `worlds.js` to leave out what they replace.

Each project opens at `/work/<slug>/` (`CaseStudy.jsx`): the short version, numbers with their notes, screens, how it works, what I learned, the stack, then the long version.

## What is listed, and the numbers

- **Listed projects** are `LISTED_SLUGS` in `src/data/site.js`. Only they appear on the home page, in `/work/`, the command palette and the sitemap. Every other project still has its page at `/work/<slug>/` (older ones keep their original design, wrapped in `.legacy`), marked `noindex`.
- **Private repositories** are named in `PRIVATE_REPOS`. Links to them are dropped from case studies, so no visitor lands on a 404. Remove a name when that repository goes public.
- **The code numbers are the profile README's.** `npm run sync:telemetry` (run before every build) reads `code-telemetry.svg` and `build-hours.svg` from the `ansarbuilds/ansarbuilds` profile repository and writes `src/data/telemetry.json`. If the fetch fails, the saved numbers stay. The deploy workflow runs daily, so the site follows the README within a day.
- **Hermione's numbers** on the home page come from its entry in `projects.js`, so the spotlight and its page always agree.

## Look and motion

- **Theme.** Light (stone) and dark (obsidian), with cobalt as the one accent. It follows the system until the visitor picks one with the switch in the nav, which is remembered. A script in `index.html` sets it before the first paint. Tokens are at the top of `src/site.css`; `src/lib/theme.test.mjs` holds every text pairing to AA contrast in both themes.
- **The light field** (`Field.jsx`, `lib/fieldShader.js`) sits behind every page except home. It is one full-screen WebGL2 fragment shader: domain-warped noise in cobalt, violet and cyan, thin lines where it folds, a swirl that follows the pointer, grain. It is quiet on the left where text sits and quietens as the page scrolls. It renders at half resolution, stops when the tab is hidden, and draws one still frame for reduced motion. Without WebGL a CSS gradient shows instead.
- **Page changes** use the View Transitions API: a project's screenshot carries over from the home page to its case study.
- **Scroll reveals** use one IntersectionObserver per element (`bits.jsx`); device frames enter with CSS scroll-driven animations where supported.
- `MOTION.md` has the older motion rules, still used by the legacy pages.

## URLs and the build

- **Every view has a real URL** (`src/lib/routes.js`). Old hash links (`/#project/saywhen`) still open the right view and are rewritten.
- **Each URL is a file.** After `vite build`, `scripts/prerender-routes.mjs` writes `dist/work/<slug>/index.html` and the other views with their own title, description, canonical URL, share image and JSON-LD, plus a static version of the page for readers that don't run scripts. It writes `404.html` and the sitemap too.
- **Budgets.** `npm run check:budget` fails the build past the limits in `scripts/check-budget.mjs`. First-load JS is about 100 kB gzipped.
- **Project data** for the home page and index comes from `src/data/projectIndex.js`, a generated slim copy of `projects.js`. After editing `projects.js`, run `node scripts/make-project-index.mjs`; a unit test fails if you forget.
- **Share images.** `PW_CHANNEL=chrome node scripts/make-share-images.mjs [slugs]` draws the site card (`public/og-image.png`) and a card per project at `public/p/<slug>/og.jpg`. saywhen's and Hermione's cards are made separately and left alone.

## Where things live

```
src/
  data/site.js           home page copy, listed projects, private repos
  data/telemetry.json    synced code numbers (do not edit by hand)
  data/projects.js       every project's full story, stats, stack and links
  components/
    Home.jsx             the home page sections
    CaseStudy.jsx        /work/<slug>/ for listed projects
    ProjectWorkPage.jsx  /work/
    machine/             the app windows, their scenes and demos
    universe/            the film behind the site: worlds, engine, player, modelled crafts
    Field.jsx            the light field
    bits.jsx             reveals, device frame, buttons
    ProjectPage.jsx, HedwigPage.jsx, DataLineageExplorer.jsx   older pages
  site.css               the design system
scripts/                 prerender, telemetry sync, share images, budget
tests/browser/           Playwright: story order, laptop scenes, theme, routing, a11y, phone widths
```

## Adding a project to the home page

Write its full entry in `src/data/projects.js`, regenerate the index, then add its slug to `LISTED_SLUGS` and its spotlight (line, STAR paragraphs, stats, stack, screenshot) to `SHIPPED` or `MORE` in `src/data/site.js`. Add it to `public/sitemap.xml`.

## Writing style

Plain words, first person, short sentences, no em dashes. Work projects stay generic: no employer, product, customer or retailer names, and no numbers.

## saywhen launch page

`public/p/saywhen/index.html` is a standalone page at `/p/saywhen/` with the 60-second launch film (`demo.mp4`, a re-encode of the film in the saywhen repository), its poster and the share image. `real-run.mp4` is a real 23-second screen recording, cropped and silent, shown under the film, with a `.jpg` poster. The survey figures stay in the page text. `public/p/saywhen/loops/` holds five short silent loops (MP4, with a WebP still each) rendered from the saywhen repository's `docs/visuals/animated/`. They play only while on screen, and not at all for reduced motion or data saver. They are illustrations, not screen recordings. The saywhen README links to it, so keep the URL stable. `public/shots/spotlight/saywhen.webp` is the film's poster frame, an illustration and not a screenshot. `public/shots/saywhen/home-preview.webp` is the app in its browser demo mode.

## Run it

```bash
npm install
npm run dev      # http://localhost:5173
npm run build    # outputs to dist/
npm run lint
npm run test:unit
PW_CHANNEL=chrome npx playwright test
```

## Deploy

`.github/workflows/deploy-portfolio.yml` builds and publishes to GitHub Pages on every push to `main` that touches `portfolio/**`. Pages must be set to the **GitHub Actions** source.

## Deploy

`.github/workflows/deploy-portfolio.yml` builds and publishes to GitHub Pages on every push to `main` that touches `portfolio/**`, and once a day so the code numbers stay in sync. Pages must be set to the **GitHub Actions** source.

## Artwork

`public/shots/spotlight/storyera.webp`, `agent-flight-recorder.jpg`, and `exposure-audit.jpg` are original AI-generated editorial illustrations, not application screenshots. The prompts for the two newer covers are in [ARTWORK_PROMPTS.md](ARTWORK_PROMPTS.md). The two StoryEra diagrams in `public/shots/storyera/` come from the MIT-licensed StoryEra repository. `public/shots/spotlight/jarvis.webp` is also an editorial illustration, not a screenshot; the real Jarvis dashboard is shown in `public/shots/jarvis/dashboard.webp` and the demo at `/p/jarvis/demo/`.
