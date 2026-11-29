# DESIGN.md - Peta Formasi CPNS 2026

Style reference: a navy-sidebar analytics dashboard (image supplied by the user, institutional branding removed). Replaces the earlier Brex-style pass; the first civic-paper design is in git history.

## Read
Public-data formation explorer for CPNS 2026 applicants. Operate mode: scanning, filtering and comparing dense tables comes first. Brand is carried by the sidebar, clear cards and one blue accent.

## Color
| Token | Value | Role |
|---|---|---|
| `--bg` | `#EEF2F8` | Page canvas |
| `--surface` | `#FFFFFF` | Cards, tables, inputs |
| `--surface-subtle` | `#F4F6FB` | Table headers, quiet fills |
| `--ink-primary` / `--ink-body` | `#0F1B33` / `#1B2A44` | Headings and text |
| `--ink-muted` | `#526480` | Helper text |
| `--accent` | `#1D4ED8` | Primary button, focus ring, highlights |
| `--nav-bg` / `--nav-active` | `#12306B` / `#2F6FEB` | Sidebar and its active item |
| `--st-ok` / `--st-wait` / `--st-other` | `#16A34A` / `#F59E0B` / `#8C9AB3` | Status dots and the donut |
| `--border` | `#DAE1EE` | Card hairlines |

Dark mode swaps to `#0A1120` canvas, `#131C2F` cards and lighter blue accent.

## Layout
- Fixed navy sidebar (248px) with five pages: Ringkasan, Cari Formasi, Analitik, Instansi & Jadwal, Pengaturan. Pages switch by URL hash, one group of sections visible at a time.
- Sticky topbar: page title, search that jumps to Cari Formasi, link to SSCASN.
- Under 900px the sidebar becomes a drawer opened from the Menu button.
- No institutional logo, crest or illustration. Brand is a plain text wordmark.

## Typography
Inter 400/500/600 everywhere. Tabular numerals on all figures.

## Shape
Cards 14px radius with a soft two-layer shadow and a hairline border. Buttons and inputs 12-14px. Labels are plain text; status uses a small colored dot, not a filled capsule. Chips for quick search are underlined text.

## Components
- **Stat card:** tinted circle with a line icon, number, label.
- **Status donut:** SVG ring built from the agency list, with a legend of counts and percentages.
- **Tables:** white card, subtle header row, tabular numerals.

## Don't
- No crests, emblems or illustrations of institutions.
- No filled capsule badges for tags or filters.
- No nested cards or section numbers.

## Known gaps
- Detector flags Inter as an overused font and one nested card. Kept for now.
- Pengaturan page and the mobile drawer were not screenshotted. Check them before shipping.
