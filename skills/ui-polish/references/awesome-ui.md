# Component libraries and design references (curated)

Second tier. `libraries.md` is the must-have ten (toast, cmdk, OTP, ...). This file is for
the **look**: motion-heavy component kits, shader backgrounds, design reference galleries.

Rule of use: **ask the user first.** These pull in dependencies and a visual style. Before
adding one, say what it is for and let the user pick. Do not add one silently.

All links were reachable on 2026-12-31 (HTTP 200). Style and licence vary — check the repo
before adding.

---

## 1. Motion-heavy component kits (React, shadcn-style copy-in)

These give you the "why does this look like Apple's site and mine looks like homework"
gap: ripple on press, liquid metal, glow borders, particle loaders, 3D cards, jelly motion,
a thinking orb.

| Kit | What it is | URL |
| --- | --- | --- |
| React Bits | Text, background and interaction effects, wide catalogue | reactbits.dev |
| Aceternity UI | High-gloss marketing components | ui.aceternity.com |
| Motion Primitives | Micro-interactions, smooth and small | motion-primitives.com |
| Cult UI | Creative interaction components | cult-ui.com |
| Animate UI | Components with built-in animation | animate-ui.com |
| Libraries.dev | The effect catalogue from the video | libraries.dev |
| Rare UI | Rare animated components, one file each, shadcn CLI/MCP install | rareui.com |
| ExpoKit | Liquid glass, 3D, charts, mobile-first | expokit.in |
| goopUI | Drip / stretch / merge liquid physics | goop.timmcmasters.work/docs/components |
| beUI | Animation-rich, web and React Native | beui.dev |
| AffectUI | AI-product components, agent observability | affectui.com |
| Looseleaf | Paper texture + pen line + tape, notebook style | kevintngo.github.io/looseleaf |
| Sketchbook UI | Hand-drawn notebook React components | sarthakrawat-1.github.io/sketchbook-ui |
| Tone UI | General component set | (search "tone ui") |

## 2. Design references — look before you build

Do not invent the aesthetic. Pick a reference first, then implement. **Give the model the
link**, not a sentence like "make it look premium".

| Site | What it gives | URL |
| --- | --- | --- |
| Refero Styles | 2000+ real product styles (colour, type, layout) + a `DESIGN.md` you can hand to the model | styles.refero.design |
| Scrolltide | Cinematic web design: prompts, 3D scenes, scroll interaction | scrolltide.co |
| Scroll Shaders | 11 styles, 117 animated shaders (fluid, gradient, particles) | scrollshaders.com |
| CTA Gallery | CTA / signup / subscribe design cases | cta.gallery |
| Footer Design | Footer design cases | footer.design |

### A real product to study: LxinWrt (OpenWrt LuCI theme)

`github.com/52Lxcloud/luci-theme-lxinwrt` — Apache-2.0, pure CSS, no build output shipped,
~55 KB gzip. A clean, restrained admin dashboard: token-only colour, light/dark via
`[data-theme]`, a ⌘K command palette, a network-topology diagram, dense data tables.

**Worth copying**: the token layer (`--lx-surface`, `--lx-border`, `--lx-text-*`), the
four-step radius scale, the three-step shadow scale, `focus-visible` on every control.

**What it does NOT do** (check these when you use it as a model):

| Missing | Why it matters |
| --- | --- |
| no `prefers-reduced-motion` anywhere | the baseline requires it; add it yourself |
| `transition: .12s` (no property list) | animates `all`; name the property (`transform`, `opacity`) |
| no 44px minimum hit area | dense admin tables are mouse-first; touch targets are small |

So: a good **look** reference, not a complete **rules** reference.

## 3. Platform notes

- **Android**: Material Design 3 (MD3) is the default. If the user dislikes it, **MIUIX**
  (miuix) is the alternative.
- **iOS**: platform HIG; do not port a web kit's look onto it.

## 4. How to use this with a user

1. Ask: "Want a component kit for this, or hand-written?" Name 2–3 candidates and what each
   costs (dependency, style lock-in).
2. The user picks (or says no) → then add it.
3. After adding, keep the token system: a kit's palette does not override the project's
   semantic tokens unless the user wants it to.

## 5. Agent-side skill lists (for the person installing, not for the model)

If the user is curating their agent's skill set (Muse, Codex, Claude Code), the same
"check first, ask, then install" rule applies. Example candidates from a community list:

- active learning / self-improving skill, find-skills (skill discovery)
- AI-tone removal (`human-copy` covers this pack's version)
- X (Twitter) reader, web-wide search, Remotion video

Verify each: safety, compatibility, overlap with what is already installed. Then ask the
user before installing.
