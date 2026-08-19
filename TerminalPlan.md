# TerminalPlan.md

Redesign spec: convert the current dark-editorial Flask portfolio into a **retro CRT
phosphor-green terminal portfolio**, framed as one fake terminal window that reads
top-to-bottom like a shell session.

This document is the single source of truth for the redesign. Execute it in order.
Everything below is specified against the **existing** Flask app — do not scaffold a new
project.

---

## 0. Scope & ground rules

**In scope:** `app.py` (data model only), all three Jinja templates, `static/css/style.css`
(full rewrite), `static/js/main.js` (rewrite), `tests/test_app.py` (assertion updates).

**Out of scope:** routing changes, new dependencies, build tooling, Tailwind, any JS
framework. This stays vanilla Flask + Jinja2 + hand-written CSS/JS.

### Hard constraints — breaking any of these is a failed execution

1. **CSRF token stays.** `templates/contact.html` must keep
   `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">` inside the form.
   Removing it breaks every submission with a 400.
2. **Flash messages stay**, including the `flash-error` / `flash-success` category classes
   and `role="status"`.
3. **Form field names stay** exactly `name`, `email`, `message` — `app.py` reads these.
4. **Route behavior is unchanged.** `/` and `/contact` render; `/about` and `/projects`
   stay redirects to home-page anchors. The anchor ids `#about`, `#projects`, `#skills`
   must still exist on the home page (they are the redirect targets).
5. **All three routes keep passing `info=personal_info`.** Templates keep using `info`.
6. **`ruff check .` and `pytest` must pass** when you are done. Run both.
7. **No fabricated credentials.** See §9 (Content honesty).

---

## 1. Design tokens

Replace the entire `:root` block. These are the exact values — do not improvise a palette.

```css
:root {
  /* phosphor greens */
  --green:        #39ff7a;   /* primary accent, carries the whole UI */
  --green-dim:    #2bbf5c;   /* secondary green, bar fills, hover */
  --green-faint:  #1c7a3c;   /* tertiary, muted glyphs */
  --sage:         #7fae86;   /* body text — see §8 contrast note */
  --ink:          #eafff1;   /* headings / strong text, near-white */
  --amber:        #ffd24a;   /* ONE disciplined accent: status + one tag per card */
  --cyan:         #5cf6ff;   /* prompt glyphs ONLY, nowhere else */

  /* surfaces */
  --bg:           #000000;
  --panel:        #050805;
  --panel-2:      #070b07;
  --line:         #143614;   /* hairline borders */
  --line-bright:  #1f4d1f;   /* hover / emphasis borders */

  /* traffic lights */
  --tl-red:       #ff5f56;
  --tl-amber:     #ffbd2e;
  --tl-green:     #27c93f;

  --font-mono:    'JetBrains Mono', 'IBM Plex Mono', ui-monospace, 'Cascadia Code',
                  Consolas, monospace;
  --ease:         cubic-bezier(0.16, 1, 0.3, 1);
}
```

**Everything is monospace.** There is no second typeface. Hierarchy comes from
**size + weight + glow**, never from a font swap. Delete the Playfair Display / DM Sans
`<link>` and every `--font-display` / `--font-body` reference.

New Google Fonts link in `base.html` `<head>` (keep the two `preconnect` tags):

```html
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700;800&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
```

### Glow utilities

```css
.glow      { text-shadow: 0 0 8px rgba(57,255,122,0.45), 0 0 24px rgba(57,255,122,0.18); }
.glow-soft { text-shadow: 0 0 6px rgba(57,255,122,0.28); }
```

Use `.glow` **sparingly** — name banner, role line, CTA buttons, section prompts. If
everything glows, nothing does.

### Global page treatment

- `body { background: #000; color: var(--sage); font-family: var(--font-mono); }`
- Two faint radial glows on the body background:
  `radial-gradient(ellipse at 85% 0%, rgba(57,255,122,0.08), transparent 55%)` and
  `radial-gradient(ellipse at 0% 40%, rgba(57,255,122,0.05), transparent 50%)`
- `::selection { background: rgba(57,255,122,0.30); color: var(--ink); }`
- Radii: **3–8px only**. No pills except the tech tags (which get 3px, not 999px).
- **Delete the film-grain `body::before`** from the current stylesheet — the scanline
  overlay (§5) replaces it. Two stacked noise layers muddies the phosphor glow.

---

## 2. Data model changes — `app.py`

Only `personal_info` changes. Do **not** touch routes, `save_message`, `EMAIL_RE`,
`MESSAGES_FILE`, the secret-key handling, or CSRF setup.

Replace the `personal_info` dict with this shape. Values below are the real ones sourced
from the resume — use them verbatim.

```python
personal_info = {
    "name": "Kishan Jagadish",
    "handle": "kishan",
    "title": "Python Developer & BCA Student",
    "role_line": "Python developer & BCA student, building automation and data pipelines",
    "bio": (
        "I build automation, data pipelines, and finance-adjacent tools in Python. "
        "Four years managing real-money stock portfolios taught me to care about "
        "correct numbers; a builder's background taught me to ship. Currently deep in "
        "market data tooling and cloud fundamentals."
    ),
    "email": "kj.kishan.j@gmail.com",
    "github": "https://github.com/LARVALID420",
    "linkedin": "https://linkedin.com/in/kj-kishan-j",
    "location": "Bengaluru, KA",

    # ASCII [x] checks under the hero bio
    "meta_checks": [
        "based in Bengaluru (UTC+5:30)",
        "BCA '25-'29 at CHRIST (Deemed to be University)",
        "open to internships & freelance",
    ],

    # neofetch-style key/value identity block.
    # accent=True renders the value in amber (use on Status only).
    "neofetch": [
        {"key": "OS",     "value": "Human v1.0 (student build)"},
        {"key": "Host",   "value": "Bengaluru, KA (UTC+5:30)"},
        {"key": "Role",   "value": "Python Developer / BCA Student"},
        {"key": "Uptime", "value": "BCA '25-'29 - 4 yrs portfolio mgmt"},
        {"key": "Shell",  "value": "VS Code - git - venv"},
        {"key": "Stack",  "value": "Python - C# - C++ - Pandas - AWS"},
        {"key": "Focus",  "value": "finance x automation, data pipelines"},
        {"key": "Status", "value": "open to internships", "accent": True},
    ],

    # skills now carry an honest self-assessed level for the ASCII bar meters
    "skills": [
        {"name": "Python",           "level": 90},
        {"name": "OOP",              "level": 82},
        {"name": "DSA",              "level": 78},
        {"name": "HTML/CSS/JS",      "level": 75},
        {"name": "AWS & Azure",      "level": 65},
        {"name": "C++",              "level": 60},
        {"name": "C#",               "level": 58},
        {"name": "NumPy & Pandas",   "level": 55},
    ],

    "projects": [
        {
            "slug": "marketpulse",
            "title": "MarketPulse",
            "description": (
                "Automated Python pipeline that ingests historical stock data, detects "
                "price/volume anomalies with a rolling 30-day mean and standard "
                "deviation, and auto-generates Markdown reports with embedded charts."
            ),
            "tech": ["Python", "Pandas", "NumPy", "Matplotlib"],
            "highlight_tag": "open source",
            "perms": "-rwxr-xr-x",
            "size": "4.2K",
            "modified": "Jan 2026",
            "link": "https://github.com/LARVALID420/MarketPulse",
            "source": "https://github.com/LARVALID420/MarketPulse",
        },
        {
            "slug": "byteboard",
            "title": "ByteBoard",
            "description": (
                "Blog platform built for Christ University students to share technical "
                "knowledge and resources. Led a dev team of 12+ to launch and maintain it."
            ),
            "tech": ["DynamoDB", "Cognito", "Lambda", "Serverless"],
            "highlight_tag": "live",
            "perms": "-rwxr-xr-x",
            "size": "8.7K",
            "modified": "Nov 2025",
            "link": "https://thebyteboard-csbyc.blog",
            "source": None,
        },
        {
            "slug": "wastewise",
            "title": "WasteWise",
            "description": (
                "Grid-based simulation prototype for municipal waste collection, with a "
                "shortest-distance routing algorithm and a cyberpunk Tailwind front end."
            ),
            "tech": ["Python", "Tailwind CSS", "Algorithms"],
            "highlight_tag": "prototype",
            "perms": "-rwxr-xr-x",
            "size": "3.1K",
            "modified": "Aug 2025",
            "link": "https://github.com/LARVALID420/WasteWise",
            "source": "https://github.com/LARVALID420/WasteWise",
        },
    ],
}
```

**Note on `"source": None`** — ByteBoard has no public repo. The template must render the
source link **conditionally** (`{% if project.source %}`), not emit a dead `href="None"`.

---

## 3. Template spec

Shared prompt convention. Every section is introduced by a command line:

```html
<p class="cmd">
  <span class="cmd-user">kishan</span><span class="cmd-path">~/dev</span>
  <span class="cmd-sigil">$</span>
  <span class="cmd-text">whoami --full</span>
</p>
```

`cmd-user` = green, `cmd-path` = cyan, `cmd-sigil` = green-faint, `cmd-text` = ink.
Every section gets one. This is the primary structural rhythm of the page.

### 3.1 `base.html` — the terminal window frame

Wraps the entire page in one fake terminal window (`max-width: 1120px`, centered,
`margin: 2.5rem auto`).

- **Keep** the skip link, the `<meta description>`, the favicon (swap the `K` glyph to
  phosphor green `%2339ff7a` on black), and the `<script>` tag at the bottom.
- **Title bar** (`.tbar`, sticky to the top of the window, `--panel-2` background,
  bottom hairline):
  - Left: three traffic-light dots, 11px circles, `--tl-red` / `--tl-amber` / `--tl-green`.
  - Then the path label: `<span class="tbar-user">kishan</span>@portfolio: <span class="tbar-path">~/dev</span>`
    — user in green, `~/dev` in cyan, the rest sage.
  - Right: nav links `~/work` `~/stack` `~/contact`, sage, brightening to green + `.glow-soft`
    on hover. These point to `{{ url_for('index') }}#projects`, `#skills`, and
    `{{ url_for('contact') }}` respectively.
  - Far right: status cluster — a blinking amber dot + `available for work` in amber.
- **Footer** inside the window, top hairline:
  - Left: `$ echo "(c) 2026 Kishan Jagadish - built with Flask, shipped from Bengaluru"`
    followed by a blinking block cursor.
  - Right, faint: a fake-git status line — `main@<sha> - uptime 99.98%`. See §9 before
    writing a commit hash.

**Delete the hamburger button and its JS.** For a terminal aesthetic a slide-in drawer is
wrong; instead, at `≤768px` the title bar stacks into two rows and the nav links wrap
underneath the path label. This is simpler, more authentic, and removes a whole class of
JS state bugs. The `nav-toggle` markup, the `.nav-links.open` CSS, and the `setNavOpen`
function all go away.

### 3.2 `index.html`

Six blocks, in order. Keep the `id="about"`, `id="projects"`, `id="skills"` anchors on the
appropriate sections (redirect targets — see constraint 4).

**(1) Hero — `whoami --full`** (`id="about"`)
- Command prompt line.
- **Name banner**: `<h1 class="name-banner">Kishan Jagadish<span class="cursor-underscore">_</span></h1>`
  — `clamp(2.4rem, 6vw, 3.75rem)`, weight 800, color `--ink`, `.glow` applied. The
  trailing underscore is green and blinks.
  *(The reference prompt calls for `font-size !important` — that is a workaround for
  third-party preview hosts and is **not** needed here. We control the stylesheet. Do not
  add `!important`.)*
- Role line: `> {{ info.role_line }}` — `>` in sage, text in green with `.glow-soft`, ~17px.
- Bio: `{{ info.bio }}` in sage, `max-width: 640px`. Wrap 2–3 key phrases in
  `<span class="hl">` (green, no glow) — do this in the template, not by mangling the data.
- Meta checks: loop `info.meta_checks`, each rendered as
  `<span class="check"><span class="check-bracket">[x]</span> {{ item }}</span>` in a
  flex-wrap row. Bracket green, text sage.
- CTA row: a solid button `$ ls ~/projects →` (green background, black text, glow shadow)
  linking to `#projects`, and a ghost button `./contact --hire` (transparent, hairline
  border) linking to the contact route.

**(2) Identity card — `neofetch`**
- Command prompt line.
- Panel, `display: grid; grid-template-columns: 230px 1fr; gap: 2rem`.
- Left: a `<pre class="ascii-avatar">` holding a small green pixel-art figure (glowing),
  with a sage `kishan@dev` label beneath. Keep the ASCII art **under 12 lines and under 20
  chars wide** so it never forces horizontal scroll. Mark it `aria-hidden="true"` — it is
  decorative and reads as garbage to a screen reader.
- Right: title row `kishan@portfolio ----------` in green, then loop `info.neofetch` as a
  two-column list — `key` in green weight 700, `value` in sage. When `item.accent` is
  truthy, render the value in amber with a small amber glow dot before it.
- Below the list: a strip of 8 small color swatches (12px squares) using the palette
  greens, amber, cyan and two greys — pure decoration, `aria-hidden="true"`.

**(3) Work grid — `ls -la ~/projects`** (`id="projects"`)
- Command prompt line: `ls -la ~/projects` with a trailing faint comment
  `# {{ info.projects|length }} selected`.
- Label `> selected work` + heading `Things I built and shipped // drwxr-xr-x`.
- Grid: `repeat(auto-fit, minmax(320px, 1fr))`. **There are 3 projects, not 4** — the
  reference's 2×2 does not apply. Three across at desktop width is correct and reads as a
  directory listing.
- Card (`.proj-card`, `--panel` background, `--line` hairline, on hover: `--line-bright`
  + `translateY(-3px)` + green glow shadow):
  - Top row, `display:flex; justify-content:space-between; align-items:baseline; gap:1rem`
    — **baseline-aligned on one row so they never overlap**:
    - Left: `<span class="proj-name">{{ project.title|lower }}/</span>` in green, the
      trailing slash in `--green-faint`.
    - Right: `<span class="proj-meta">{{ project.perms }} {{ project.size }} {{ project.modified }}</span>`
      in `--green-faint`, `font-size: 0.72rem`, `white-space: nowrap`.
  - Description in sage.
  - Tech tags: loop `project.tech` → small mono pills, 3px radius, `--line` outline, green
    text. Then append **one** amber pill from `project.highlight_tag` (amber text, amber
    30%-alpha border). Exactly one amber per card.
  - Links row: `→ live demo` always; `→ source` only `{% if project.source %}`. Both
    `target="_blank" rel="noopener"`.

**(4) Proficiency — `cat stack.txt | sort -r`** (`id="skills"`)
- Command prompt line, label `> proficiency`, heading
  `The tools I reach for // self-assessed, honest`.
- Panel containing two columns of four rows (`grid-template-columns: 1fr 1fr; gap: 2.5rem`;
  collapses to one column ≤768px).
- Each row is a 3-part grid — `150px 1fr 48px`:
  - Label in sage.
  - Track: 9px tall, `--panel-2` background, `--line` hairline, 3px radius. Fill:
    `linear-gradient(90deg, var(--green-dim), var(--green))` + green box-shadow glow,
    width set inline from `{{ skill.level }}%`.
  - Right-aligned percentage in `--green-faint`.
- The fill must be a real element with `role="progressbar"`, `aria-valuenow="{{ skill.level }}"`,
  `aria-valuemin="0"`, `aria-valuemax="100"`, and `aria-label="{{ skill.name }} proficiency"`.

**(5)** The contact CTA panel lives on `contact.html`, not here. On the home page, end
after the skills section — the footer follows from `base.html`.

### 3.3 `contact.html`

- Hero: command prompt `./contact --hire`, then a headline with a green-highlighted phrase
  (`Let's build something together.`) and a sage sub-line.
- **Command box**: a `--panel-2` inset, `--line` border, green glow, containing
  `<span class="cb-sigil">$</span> mail kj.kishan.j@gmail.com` plus a blinking green block
  caret. Make it a `<button class="cmd-box" type="button" data-copy="{{ info.email }}">`
  so it is keyboard-reachable, with `aria-label="Copy email address"`. Copy behavior in §6.
- Contact details: keep the three existing rows (Email / GitHub / LinkedIn) but restyle —
  drop the circular icon badges, render each as a terminal-ish row:
  `<span class="detail-key">email</span> <span class="detail-sep">→</span> <a>…</a>`.
  Keep the existing SVGs only if they sit inline at 14px in `--green-faint`; otherwise drop
  them. Icons are optional here — the mono key/arrow/value reads better.
- **Form** — this is the part with the hard constraints:
  - Keep the CSRF hidden input, the `name`/`email`/`message` fields, `required`, and the
    `action`/`method`.
  - Labels become lowercase mono with a green `>` prefix: `> your name`.
  - Inputs: `--panel-2` background, `--line` border, `--ink` text, mono font, 3px radius.
    Focus: `border-color: var(--green)` + `box-shadow: 0 0 0 3px rgba(57,255,122,0.15)`.
  - Caret color: `caret-color: var(--green)`.
  - Placeholders in `--green-faint`.
  - Submit button: full width, solid green, black text, `$ send --message →`.
  - Flash messages: keep both category classes. `flash-success` = green left border +
    `rgba(57,255,122,0.10)` background; `flash-error` = a red-orange `#ff6b5a` left border
    + matching faint background. Prefix the text with a mono `[ok]` / `[err]` bracket
    respectively, via CSS `::before`, not by editing the flashed string in `app.py`.
- Social pills row: `github` `linkedin` `email`, each led by a green `→`.

---

## 4. Section separators

Between top-level sections, a thin gradient rule:

```css
.rule {
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--line-bright), transparent);
  margin: 4.5rem 0;
  border: 0;
}
```

---

## 5. CRT scanline overlay

A fixed, full-viewport, non-interactive overlay. This is the single most important effect —
it is what makes the whole page read as a monitor.

```css
.crt {
  position: fixed;
  inset: 0;
  z-index: 9999;
  pointer-events: none;          /* MANDATORY - without this the page is unclickable */
  mix-blend-mode: multiply;
  opacity: 0.5;
  background: repeating-linear-gradient(
    to bottom,
    transparent 0px,
    transparent 2px,
    rgba(0,0,0,0.16) 3px,
    transparent 4px
  );
}
```

Add `<div class="crt" aria-hidden="true"></div>` as the first child of `<body>` in
`base.html`.

Optionally add a second fixed layer with a soft inset vignette
(`box-shadow: inset 0 0 180px rgba(0,0,0,0.9)`), same `pointer-events: none`.

**Do not animate the scanlines.** A moving scanline is a motion-sickness trigger and adds
nothing at this scale.

---

## 6. `static/js/main.js` — rewrite

Delete the nav-toggle logic (§3.1). Keep it dependency-free and IIFE-wrapped.

1. **Scroll reveal** — keep the existing `IntersectionObserver` pattern, retuned: sections
   fade in like shell output. `opacity 0 → 1`, `translateY(10px) → 0`, `0.4s var(--ease)`,
   threshold `0.12`. Keep the no-`IntersectionObserver` fallback that immediately adds
   `.visible` — without it, older browsers render a blank page.
2. **Title-bar scroll state** — add `.scrolled` to the title bar past 8px so it gains a
   slightly denser background. Passive listener.
3. **Copy-to-clipboard** on `[data-copy]`:
   - `navigator.clipboard.writeText(el.dataset.copy)`; localhost is a secure context so
     this works in dev.
   - On success swap the caret area to `[copied]` in amber for 1.6s, then restore.
   - Wrap in `.catch()` with a `document.execCommand('copy')` textarea fallback. Never let
     a rejected promise leave the button in a dead state.
   - Announce via an `aria-live="polite"` span so the copy is not silent to screen readers.
4. **Reduced motion** — read `window.matchMedia('(prefers-reduced-motion: reduce)').matches`
   once; when true, skip the observer entirely and mark everything `.visible` immediately.

**Optional stretch (only if everything else is done and passing):** a typing effect on the
role line. It must (a) be skipped entirely under reduced motion, (b) reserve the final line
height up front so there is no layout shift, and (c) leave the full text in the DOM for
screen readers. If any of those three is awkward, skip it — it is not worth a CLS penalty.

---

## 7. Blinking cursors

```css
@keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
.cursor-block { display:inline-block; width:0.55em; height:1em; background:var(--green);
                vertical-align:-0.14em; animation: blink 1.1s step-end infinite; }
```

Used after the hero name (as an underscore), in the contact command box, and after the
footer echo line. The amber status dot in the title bar uses the same keyframe at a slower
`2s`.

---

## 8. Accessibility — non-negotiable

1. **Contrast.** `--sage: #7fae86` on `#000` is ~7.4:1 — comfortably AA. The reference's
   `#5f8d68` is ~5.0:1, which passes for body text but is tight once the scanline overlay
   multiplies over it. **Use `#7fae86`.** After building, spot-check sage-on-panel and
   `--green-faint` text (`#1c7a3c` is ~3.0:1 — it is **only** allowed for decorative
   glyphs, permission strings, and the swatch strip, never for content a user must read).
2. **`prefers-reduced-motion: reduce`** must disable: all blinking cursors, the status dot
   pulse, reveal transitions, and hover transforms. Keep the existing global reduce block
   and add `animation: none` for `.cursor-block` and the status dot explicitly — the global
   `animation-duration: 0.01ms` trick leaves a blinking element stuck at whatever frame it
   lands on, which can be the invisible one.
3. **Focus.** Keep `:focus-visible { outline: 2px solid var(--green); outline-offset: 3px; }`.
   Verify it is visible on the title-bar nav, all buttons, the command box, and form inputs.
4. **Touch targets** stay ≥44px on nav links, buttons, project links, and social pills.
5. **Skip link** stays, restyled to the green palette.
6. **Decorative content** — ASCII avatar, swatch strip, scanline overlay, traffic-light
   dots, and all bracket glyphs get `aria-hidden="true"`.
7. Skill bars get real ARIA progressbar semantics (§3.2 block 4).
8. The `[x]` meta checks are decorative brackets around real text — hide the bracket span,
   keep the text.

---

## 9. Content honesty

The reference prompt is built around a **fictional persona** (Ada Reyes) and includes
invented social proof. Do not carry that over.

- **No fabricated GitHub star counts.** The reference's `star 4.2k` is fiction. Real repos
  here have no meaningful star count, so the card meta row uses the `ls -la` triple
  (`perms · size · modified`) instead — which is *more* authentic to the aesthetic anyway.
  If a repo genuinely has stars later, add them then.
- **The footer git line is decorative.** `uptime 99.98%` is flavor text, which is fine, but
  do not print a **fake commit SHA** next to a real repo — someone will try to look it up.
  Either (a) drop the SHA and use `main - last deploy: Aug 2026`, or (b) *stretch goal*
  inject the real short SHA in `app.py` via
  `subprocess.run(['git','rev-parse','--short','HEAD'])` wrapped in try/except with a
  static fallback, passed through `personal_info`. Prefer (a) — (b) adds a failure mode for
  a decorative string.
- Skill percentages are **self-assessed** and the section heading says so. Keep them varied
  and honest; do not round everything up to 90+.
- Everything else (location, education, projects, stack, availability) comes from the real
  resume and is already in §2.

---

## 10. Test updates — `tests/test_app.py`

The existing suite has 7 tests. Two assertions are coupled to copy that this redesign
changes:

- `test_index_renders_project_fields` asserts `b'MarketPulse'` and
  `b'Automated Python pipeline'`. The §2 description keeps the phrase
  *"Automated Python pipeline"*, so both still pass — **verify, do not assume.** If you
  reword the description, update the assertion in the same commit.
- Project titles are rendered `|lower` with a trailing slash, so the card name is
  `marketpulse/`. If you assert on the card name specifically, assert the lowercase form.

Add three tests:

```python
def test_index_renders_neofetch_identity(client):
    resp = client.get('/')
    assert b'kishan@portfolio' in resp.data
    assert b'open to internships' in resp.data


def test_index_renders_skill_meters(client):
    resp = client.get('/')
    assert b'role="progressbar"' in resp.data
    assert b'aria-valuenow="90"' in resp.data     # Python


def test_contact_form_still_has_csrf_token(client):
    # guards the redesign against dropping the hidden CSRF input
    app_module.app.config['WTF_CSRF_ENABLED'] = True
    try:
        resp = client.get('/contact')
        assert b'name="csrf_token"' in resp.data
    finally:
        app_module.app.config['WTF_CSRF_ENABLED'] = False
```

Skill levels live in `personal_info`, so `aria-valuenow="90"` is coupled to the data. That
coupling is intentional — it catches a template that silently stops rendering levels.

---

## 11. Responsive rules

Single breakpoint at `768px`, matching the current stylesheet.

- Title bar stacks to two rows; nav links wrap; the `available for work` status moves under
  the path label or hides (`display:none` below 480px is acceptable).
- Terminal window margin drops to `0.75rem`; radius to 4px.
- neofetch card: avatar stacks **above** the identity list (`grid-template-columns: 1fr`).
- Project grid → one column. Skill grid → one column.
- Skill row: label column shrinks from `150px` to `110px`; percentage stays right-aligned.
- Hero name banner: `clamp()` already handles it — verify it does not overflow at 320px.
- **Horizontal scroll is a bug.** The ASCII avatar and the long neofetch values are the
  likely culprits. Check at 320px, 375px, and 768px.

---

## 12. Execution order

Work in this sequence — each step leaves the app runnable.

1. `app.py` — swap in the new `personal_info`. Run `pytest`; expect the two copy-coupled
   assertions to be the only thing at risk.
2. `base.html` — window frame, title bar, footer, font swap, `.crt` overlay, delete the
   hamburger.
3. `style.css` — full rewrite. Tokens → base/reset → CRT → window frame → prompt lines →
   hero → neofetch → project cards → skill meters → contact/form → footer → animations →
   responsive. Delete every Playfair/DM Sans rule as you go.
4. `index.html` — the four home-page blocks.
5. `contact.html` — CTA panel, command box, form restyle.
6. `main.js` — rewrite per §6.
7. `tests/test_app.py` — update the two assertions, add the three new tests.
8. Run `ruff check .` and `pytest`. Both must pass.
9. Load `http://127.0.0.1:5000` and `/contact`; check the browser console is clean (no 404s,
   no JS errors).
10. Submit the contact form once end-to-end — a real POST with a real CSRF token, confirming
    the success flash renders in the new style and the message lands in `messages.jsonl`.

---

## 13. Verification checklist

Do not report done until every box is checked.

- [ ] `ruff check .` passes
- [ ] `pytest` passes (10 tests)
- [ ] Browser console clean on `/` and `/contact` — no errors, no 404s
- [ ] Contact form submits successfully; success flash renders; `messages.jsonl` gets a line
- [ ] Empty-field submit shows the error flash in the error style
- [ ] Invalid email shows the validation error
- [ ] `/about` and `/projects` still redirect to `/#about` and `/#projects`, and both
      anchors still exist and scroll to the right place
- [ ] No horizontal scroll at 320px / 375px / 768px / 1440px
- [ ] Keyboard-only pass: skip link → nav → CTAs → project links → form → submit, with a
      visible focus ring at every stop
- [ ] Scanline overlay does not block a single click anywhere on the page
- [ ] With `prefers-reduced-motion: reduce` forced on, nothing blinks and no cursor is stuck
      invisible
- [ ] Copy-to-clipboard works and shows `[copied]` feedback
- [ ] Exactly one amber accent per project card, plus the title-bar status — no amber creep
- [ ] Zero Playfair Display / DM Sans references remain in the codebase

---

## 14. Anti-patterns — do not do these

- No purple/indigo gradients anywhere. That palette is the house style of generated slop
  and instantly undercuts the aesthetic.
- No second typeface. No Inter. Monospace only.
- No emoji in headings.
- No `border-radius: 999px` pills.
- No centered-everything layout — this is left-aligned and command-driven.
- No glossy marketing-page tropes: no testimonial carousel, no logo cloud, no
  gradient-mesh hero blob.
- No glow on body text. Glow is for the name, role line, accents, and CTAs only.
- Do not delete the CSRF token, the flash categories, or the anchor ids.
