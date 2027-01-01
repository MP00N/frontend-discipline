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

## 6. The 15-tool list: what to take, what to skip

A community list ("15 tools to take the AI feel out of your UI", Antigravity-oriented) —
all 15 repos were checked to exist on 2026-12-31. What each one actually is, and whether it
belongs in this pack:

| # | Tool | What it is | Take it? |
| --- | --- | --- | --- |
| 01 | shadcn/ui | component source you copy in and own | **yes** — the default base for React UI |
| 02 | Tailwind CSS | utility classes | yes, if the project uses it |
| 03 | Magic UI | animated component collection, copy-paste | yes — same tier as React Bits |
| 04 | Lucide | 2,000+ line icons, one stroke | yes — the default icon set |
| 05 | Adobe Leonardo | contrast-driven palette generator | reference only (a web tool, not a dep) |
| 06 | ui-ux-pro-max | injects UI style / palette / font pairing | **already in this pack** (`vendors/ui-ux-pro-max`) |
| 07 | stitch-skills (Google Labs) | design-to-code skills | **needs Stitch MCP + API key**; not standalone |
| 08 | taste-skill | bans purple gradients and stock cards | **already in this pack** (`vendors/taste-skill`) |
| 09 | DESIGN.md (Google Labs) | a spec format for handing a design system to an agent | **yes** — see below |
| 10 | Astryx (Meta) | React design system, 150+ components, StyleX | needs `@astryxdesign/cli`; 782 MB repo — skip |
| 11 | Playwright MCP | the agent drives the page and verifies it | yes, as an MCP (user adds it) |
| 12 | Chrome DevTools MCP | the agent opens the page, reads console errors | yes, as an MCP (user adds it) |
| 13 | Excalidraw | hand-drawn diagram / wireframe | reference only |
| 14 | tldraw | infinite canvas | reference only (licence key for production) |
| 15 | rembg | one-line background removal | reference only |

**The one worth adding now: DESIGN.md** (`github.com/google-labs-code/design.md`,
Apache-2.0). It is a *format*, not a library: YAML tokens in front matter + prose rationale
below, and a linter:

```bash
npx @google/design.md lint DESIGN.md   # checks token refs, WCAG contrast, structure
```

When a project has a `DESIGN.md`, **read it first and follow its tokens** — it is the
project's own design system, so it outranks the generic UI baseline for colour, type and
radius. If the project has none and the user wants one, that is the format to write.

## 7. Where the "AI look" comes from

The list's opening line is the useful part: purple gradients and the same stock card grid
are the tell. That matches `taste-skill` (already in this pack) — load it for the art
direction before picking a palette.
