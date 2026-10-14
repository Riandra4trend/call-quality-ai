# Design system: QA studio

QA reviewers read transcripts and listen to calls for hours, in ordinary offices. The QA studio is therefore
calm and readable rather than striking: slate-white surfaces and near-black ink keep long transcripts easy on the
eyes, and colour is rationed so that each hue keeps exactly one meaning. Teal is for controls, blue and magenta say
who spoke, and green, red and amber say pass, fail and needs attention. Because two of those pairs are hard to tell
apart for some readers (measured below), no colour ever carries a meaning alone: speakers always have a text label,
statuses always have an icon and a word.

The tokens live in code in `web/src/styles/tokens.css` as CSS custom properties. `web/src/styles/tokens.test.ts`
parses that file and checks the contrast and colour-vision claims made on this page, so the document and the code
cannot drift apart silently.

## Colour

| Token | Hex | Role | Contrast on page / panel |
| --- | --- | --- | --- |
| `--color-bg` | `#f8fafc` | Page background (slate white) | |
| `--color-surface` | `#ffffff` | Panels, transcript, dialogs | |
| `--color-ink` | `#0f172a` | Text, timestamps, the playhead | 17.1 / 17.9 |
| `--color-ink-2` | `#334155` | Secondary text | 9.9 / 10.4 |
| `--color-ink-3` | `#5b6b80` | Muted text, captions, axis labels | 5.2 / 5.4 |
| `--color-primary` | `#0e7490` | Teal: buttons, links, focus ring, selected tab | 5.1 / 5.4 |
| `--color-agent` | `#2563eb` | Agent: line rule, waveform lane, swatch, always with an Agent label | 4.9 / 5.2 |
| `--color-customer` | `#be185d` | Customer: line rule, waveform lane, sentiment line, always with a Customer label | 5.8 / 6.0 |
| `--color-pass` | `#15803d` | Pass status, with a check icon and the word | 4.8 / 5.0 |
| `--color-flag` | `#b91c1c` | Fail, critical and flags, with a cross or shield icon and the word | 6.2 / 6.5 |
| `--color-attention` | `#b45309` | Needs review, with a warning or hourglass icon and the word | 4.8 / 5.0 |
| `--color-data` | `#475569` | Neutral data marks (histogram, fail-rate and kappa bars) | |
| `--color-redacted` | `#1e293b` | Redaction chips and the redacted track | |

Each status colour also has a `-soft` tint for badge backgrounds; the strong colour stays legible on its own tint
(4.5:1 or more, tested). Every text colour clears WCAG AA (4.5:1) on both the page and the panels.

### Measured colour-vision separation

Separation is measured as Delta E in OKLab (x100), with the Machado, Oliveira and Fernandes (2009) simulation for
red-green colour vision deficiency, by `web/src/lib/color/vision.ts`:

| Pair | Normal vision | Protanopia | Deuteranopia | Consequence |
| --- | --- | --- | --- | --- |
| Agent blue vs customer magenta | 32.1 | 23.6 | 24.6 | The two speakers stay distinct for every reader (target 8 under simulation, 15 for normal vision) |
| Pass green vs flag red | 28.9 | 15.6 | 4.2 | Indistinguishable for deuteranopic readers, so status always carries an icon and a word |
| Flag red vs customer magenta | 8.2 | 9.7 | 7.2 | Too close even for normal vision, so flags never sit on the customer lane as a red tint: they get their own track with a flag icon |

## Typography

- Inter (variable, bundled with `@fontsource-variable/inter`, no font CDN) for everything
- Transcript text at 15 px with a 1.6 line height, held to about 70 characters (`--measure-transcript: 70ch`),
  a comfortable measure for long reading sessions
- Speaker labels in semibold capitals with a colour rule beside them
- Tabular numerals (`.tabular`, `font-variant-numeric: tabular-nums`) for timestamps, durations, scores in tables
  and axis ticks, so columns align and digits do not jump during playback; large standalone figures (KPI values,
  the call score) keep proportional figures
- Scale: 12, 13, 14 (base), 15, 17, 22 and 28 px

## Spacing, radii, elevation

- Spacing on a 4 px base: 4, 8, 12, 16, 20, 24, 32, 40 px (`--space-1` to `--space-10`)
- Radii: 4 px for chips and marks, 6 px for controls, 10 px for panels, pill for badges
- Two shadows only: a hairline lift for panels and a deeper one for dialogs and the mobile menu
- Layout: a 232 px navigation rail, a sticky 56 px top bar, content up to 1280 px; below 960 px the rail becomes a
  drawer and the call review becomes tabs; the layout holds from 390 px phones to 1440 px desktops

## Components

In-house React components on the tokens, no component library:

- **Status badges** (`ItemStatusBadge`, `OutcomeBadge`, `ReviewBadge`, `CriticalBadge`, `DecisionBadge`): icon, word
  and tone together, never colour alone
- **Speaker tag**: a colour rule plus the word Agent, Customer or Speaker unknown
- **Redaction chip**: an ink chip with a lock icon and the kind (NIK, Card number, Phone, Account, OTP or PIN,
  Number); screen readers hear "Redacted NIK"; a card whose checksum failed says so in its tooltip
- **Waveform**: two lanes drawn from per-channel peaks of the redacted audio, labelled Agent and Customer, a hatched
  band over every redacted span on both lanes (the tone covers both channels), a flag track above and a redacted
  track below; select a point to play from there, or use the arrow keys
- **Transcript**: one line per turn with a timestamp button that plays from there, the speaker tag, redaction chips
  and the evidence highlight; the line being spoken is tinted teal and scrolled into view
- **Scorecard**: items grouped by category with failures first; each shows status, reason, weight, measures, the
  latest override and its evidence; selecting evidence plays the audio from a second and a half before it and
  highlights the words in the transcript
- **Override dialog**: native `dialog`, a decision radio group, a required reason of at least 10 characters, the
  engine's decision shown beside the reviewer's
- **Charts** (histogram, fail-rate bars, sentiment trend, kappa bars): one neutral data colour for single-series
  magnitude, 24 px maximum bar thickness with 4 px rounded data ends, hairline solid gridlines, a labelled reference
  line (pass mark, neutral sentiment), a hover and focus tooltip from real HTML buttons, and a "Show as table" twin
- **States**: skeleton loading, empty states with a next step, and error states that name the problem and show
  the request id to quote

## Accessibility rules

- Never colour alone: speakers have labels, statuses have icons and words, flags have their own track and icon
- WCAG AA contrast for all text, tested in code
- Every interactive element is a real button, link or form control with a visible focus ring (`--focus-ring`)
- Charts have a table view; tooltips also appear on keyboard focus
- A skip link, landmarks (`nav`, `main`), `aria-current` on the active page, a labelled waveform slider with a time
  value, and the native dialog for modal focus handling
- Reduced motion disables animation and transitions
- Copy in English and Bahasa Indonesia (`web/src/messages/<feature>/en.ts` and `id.ts`), with a parity test

## Why this fits the users

The reviewer's job is to decide quickly whether an automated flag is right. Everything on the call screen points
from a flag to its evidence: a flag on the waveform, a quote in the scorecard and a line in the transcript are the
same moment, one selection plays it. Redaction is visible but quiet (dark chips, hatched audio) so the reviewer
sees where a number was without the number ever reaching the screen. The calm palette keeps attention on the few
saturated marks that matter: a red badge, a flag, the playhead.
