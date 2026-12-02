---
name: Peta Formasi CPNS 2026
description: Orienteering map and legend visual system for multi-view public formation exploration with Course Purple active routing and daylight/night cartographic surfaces.
colors:
  course-purple: "#6B21A8"
  course-purple-deep: "#581C87"
  course-purple-wash: "#F3E8FF"
  course-purple-night: "#C084FC"
  course-purple-night-btn: "#6D28D9"
  course-purple-night-hover: "#7C3AED"
  course-purple-night-ink: "#E9D5FF"
  course-purple-night-wash: "#2B1B40"
  thicket-green: "#3F6212"
  thicket-green-ink: "#365314"
  thicket-green-wash: "#ECFCCB"
  thicket-green-night: "#93C451"
  open-amber: "#92400E"
  open-amber-fill: "#B45309"
  open-amber-wash: "#FEF3C7"
  open-amber-night: "#EAB308"
  marsh-blue: "#155E75"
  marsh-blue-wash: "#E0F2FE"
  marsh-blue-night: "#5FA7D6"
  alert-crimson: "#B91C1C"
  alert-crimson-ink: "#7F1D1D"
  alert-crimson-wash: "#FEE2E2"
  contour-brown: "#6B5238"
  contour-brown-night: "#9A8468"
  contour-topo-tint: "rgba(140, 90, 43, 0.22)"
  earth-bar: "#7A6B5D"
  mineral-ground: "#F1F3EF"
  runnable-white: "#FFFFFF"
  topo-subtle: "#E6E9E2"
  field-quiet: "#F7F8F5"
  charcoal-ink: "#181B18"
  olive-slate-ink: "#2A2E29"
  moss-muted-ink: "#52584F"
  contour-hairline: "#CFD6C9"
  night-ground: "#121311"
  night-surface: "#1B1D19"
  night-subtle: "#242620"
  night-quiet: "#161814"
  night-chalk-ink: "#F4F2EC"
  night-parchment-ink: "#DEDAD0"
  night-stone-muted: "#B5AEA0"
  night-hairline: "#34372E"
typography:
  display:
    fontFamily: '"Barlow Condensed", "Barlow", ui-sans-serif, system-ui, -apple-system, sans-serif'
    fontSize: "2.9rem"
    fontWeight: 700
    lineHeight: 1.02
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
  headline:
    fontFamily: '"Barlow Condensed", "Barlow", ui-sans-serif, system-ui, -apple-system, sans-serif'
    fontSize: "1.9rem"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "-0.01em"
  title:
    fontFamily: '"Barlow Condensed", "Barlow", ui-sans-serif, system-ui, -apple-system, sans-serif'
    fontSize: "1.32rem"
    fontWeight: 700
    lineHeight: 1.25
    letterSpacing: "0.005em"
  body:
    fontFamily: '"Barlow", ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
    letterSpacing: "0em"
  label:
    fontFamily: '"Barlow", ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
    fontSize: "0.84rem"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "0em"
rounded:
  track: "2px"
  sm: "4px"
  md: "8px"
  full: "50%"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  2xl: "28px"
components:
  button-primary:
    backgroundColor: "{colors.course-purple}"
    textColor: "{colors.runnable-white}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "0 18px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.course-purple-deep}"
    textColor: "{colors.runnable-white}"
  button-outline:
    backgroundColor: "{colors.runnable-white}"
    textColor: "{colors.charcoal-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "0 18px"
    height: "44px"
  button-outline-hover:
    backgroundColor: "{colors.topo-subtle}"
    textColor: "{colors.charcoal-ink}"
  button-star:
    backgroundColor: "{colors.runnable-white}"
    textColor: "{colors.moss-muted-ink}"
    rounded: "{rounded.sm}"
    width: "38px"
    height: "38px"
  button-star-active:
    backgroundColor: "{colors.course-purple}"
    textColor: "{colors.runnable-white}"
  input-field:
    backgroundColor: "{colors.field-quiet}"
    textColor: "{colors.charcoal-ink}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: "8px 12px"
    height: "44px"
  input-field-focus:
    backgroundColor: "{colors.runnable-white}"
  card-sheet:
    backgroundColor: "{colors.runnable-white}"
    textColor: "{colors.olive-slate-ink}"
    rounded: "{rounded.md}"
    padding: "20px 22px"
  nav-tab-active:
    textColor: "{colors.course-purple}"
    typography: "{typography.label}"
    padding: "0 12px"
  tag-status-ok:
    backgroundColor: "{colors.thicket-green-wash}"
    textColor: "{colors.thicket-green-ink}"
    rounded: "{rounded.sm}"
    padding: "2px 7px"
  tag-status-wait:
    backgroundColor: "{colors.open-amber-wash}"
    textColor: "{colors.open-amber}"
    rounded: "{rounded.sm}"
    padding: "2px 7px"
  tag-status-partial:
    backgroundColor: "{colors.marsh-blue-wash}"
    textColor: "{colors.marsh-blue}"
    rounded: "{rounded.sm}"
    padding: "2px 7px"
  active-filter-tag:
    backgroundColor: "{colors.course-purple-wash}"
    textColor: "{colors.course-purple-deep}"
    rounded: "{rounded.sm}"
    padding: "0 12px"
    height: "44px"
  control-badge-active:
    backgroundColor: "{colors.course-purple}"
    textColor: "{colors.runnable-white}"
    rounded: "{rounded.full}"
    width: "30px"
    height: "30px"
---

# Design System: Peta Formasi CPNS 2026

## Overview

**Creative North Star: "The Orienteering Map & Legend"**

This system adapts the visual grammar of International Specification for Orienteering Maps (ISOM) into a high-density, low-glare Operate workspace. Surfaces behave like printed cartographic sheets: pale mineral ground anchors the canvas, runnable-forest white panels isolate filter decks, tables, and ledgers via crisp 1px contour hairlines, and a single overprint ink (Course Purple) marks active routes, selected controls, and primary actions.

Daytime legibility leads the palette, paired with a high-contrast night-map dark theme that inverts paper grounds into deep charcoal soil while keeping every semantic ink above WCAG AA contrast. Density stays calibrated for rapid scanning: full-width sticky horizontal navigation replaces persistent sidebars so wide multi-column filter decks and dense comparison tables share one uncluttered frame, and transitions stay clipped to 150ms state feedback with zero ambient motion.

Confirmed visual rejections include generic dark-navy SaaS sidebars, multi-layer ambient shadows on resting cards, decorative institutional crests or emblems, emoji glyphs, em dashes, and capsule-pill tags.

**Key Characteristics:**
- Pale mineral paper canvas with runnable-white data sheets divided by 1px contour hairlines and zero resting card shadows.
- Course Purple overprint ink strictly reserved for active route tabs, current control checkpoints, active filter tokens, focus rings, and primary CTAs.
- ISOM map-legend semantic inks encoding completeness, waiting, partial release, and error states without decorative color wash.
- Self-hosted Barlow and Barlow Condensed typography with enforced tabular numerals across every count, date, and breakdown column.
- Topographic contour linework restricted exclusively to the opening masthead strip, never placed behind forms, tables, or dense prose.

## Colors

The palette pairs restrained mineral paper neutrals with one overprint Course Purple accent and four ISOM semantic map-legend inks, with matched high-contrast overrides for dark mode.

### Primary
- **Course Purple** (`#6B21A8`): Light-mode overprint accent for primary action buttons, active navigation underlines, focus rings, progress fills, active control badges, and top-ranked analytics bars.
- **Course Purple Deep** (`#581C87`): Hover fill for primary buttons and deep ink paired with Course Purple Wash on active tags and text selections.
- **Course Purple Wash** (`#F3E8FF`): Soft lavender surface tint reserved for active control cards, dismissible filter tags, active favorites toggle, and mobile drawer active item fills.
- **Course Purple Night** (`#C084FC`): Dark-mode lifted accent for links, active tab underlines, focus rings, progress bars, and highlighted control borders against dark soil surfaces.
- **Course Purple Night Button** (`#6D28D9`) and **Course Purple Night Hover** (`#7C3AED`): Dark-mode solid fill for primary buttons and active star toggles so white button labels hold WCAG AA contrast (`7.10:1` resting, `5.70:1` hover).
- **Course Purple Night Ink** (`#E9D5FF`) on **Course Purple Night Wash** (`#2B1B40`): Dark-mode active surface tint and text pairing for active control cards, selected drawer rows, and filter tags.

### Secondary
- **Thicket Green** (`#3F6212`), **Thicket Green Ink** (`#365314`), and **Thicket Green Wash** (`#ECFCCB`): Verified complete status and CAT-only test badges, progress bar segments, and legend markers (`#93C451` in dark mode paired with `#CFE8A9` text on `#1E2B14` surface wash).
- **Open Amber** (`#92400E`), **Open Amber Fill** (`#B45309`), and **Open Amber Wash** (`#FEF3C7`): Waiting-for-announcement status and row-level verification cautions (`#EAB308` on `#2E2412` in dark mode).
- **Marsh Blue** (`#155E75`) and **Marsh Blue Wash** (`#E0F2FE`): Partial decree, preliminary info, and pending-breakdown status segments and badges (`#5FA7D6` paired with `#BAE6FD` ink on `#142736` in dark mode).
- **Alert Crimson** (`#B91C1C`), **Alert Crimson Ink** (`#7F1D1D`), and **Alert Crimson Wash** (`#FEE2E2`): Blocking dataset load errors (`#EF4444` border with `#FECACA` ink on `#3B1518` in dark mode).
- **Contour Brown** (`#6B5238`, dark `#9A8468`), **Contour Topo Tint** (`rgba(140, 90, 43, 0.22)`), and **Earth Bar** (`#7A6B5D`): Strong structural contour borders on form controls, outline buttons, table header rules, scrollbars, masthead contour strokes, and neutral analytics bar fills.

### Neutral
- **Mineral Ground** (`#F1F3EF`): Light-mode outer map canvas behind all sheet containers.
- **Runnable White** (`#FFFFFF`): Light-mode primary container fill for header, sheet cards, table wrappers, modal drawers, and inverse primary button text.
- **Topo Subtle** (`#E6E9E2`): Light-mode table header ground, segmented control tray, past control-node fill, progress track well, and outline button hover state.
- **Field Quiet** (`#F7F8F5`): Light-mode quiet fill for inputs, search bars, skeleton rows, table row hover states, modal headers and footers, and site footer.
- **Charcoal Ink** (`#181B18`): High-contrast primary headings, table cell titles, button labels, and bold tabular figures (`15.56:1` on Mineral Ground).
- **Olive Slate Ink** (`#2A2E29`): Default body prose, ledger labels, and table cell values.
- **Moss Muted Ink** (`#52584F`): Secondary helper copy, metadata timestamps, inactive navigation tabs, and placeholder text.
- **Contour Hairline** (`#CFD6C9`): Default `1px` perimeter stroke and row divider separating sheets, list items, and table rows.
- **Night Surfaces and Inks** (`#121311` Night Ground, `#1B1D19` Night Surface, `#242620` Night Subtle, `#161814` Night Quiet, `#F4F2EC` Night Chalk Ink, `#DEDAD0` Night Parchment Ink, `#B5AEA0` Night Stone Muted, `#34372E` Night Hairline): Calibrated low-glare dark map equivalents across every surface tier.

### Named Rules
**The Course Purple Rule.** Course Purple is reserved exclusively for the active navigation route, active control checkpoint, selected filter state, focus ring, and primary action buttons; static chrome and neutral data rows never wear purple.

**The Map-Legend Ink Rule.** Status colors follow ISOM cartographic encoding (Thicket Green for complete/verified, Open Amber for waiting/check-needed, Marsh Blue for partial/preliminary) and appear strictly as purposeful indicators, legend segments, or bordered semantic tags.

## Typography

**Display Font:** `"Barlow Condensed"` (with `"Barlow"`, ui-sans-serif, system-ui, -apple-system, sans-serif)
**Body Font:** `"Barlow"` (with ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif)
**Label/Mono Font:** `"Barlow"` (with tabular numerals enabled on numeric figures)

**Character:** Self-hosted `Barlow` (`400`, `500`, `600`, `700`) and `Barlow Condensed` (`600`, `700`) pair upright cartographic precision with high scannability across dense tabular data. Condensed uppercase headings act as map-sheet coordinates and wayfinding numerals, while regular-width `Barlow` preserves legibility in multi-line qualification lists and form inputs.

### Hierarchy
- **Display** (`700`, `2.9rem` desktop / `2.15rem` mobile, `1.02` line-height, `-0.01em` tracking, uppercase): Masthead hero title, paired with `2.55rem` (`1` line-height) hero metric figures.
- **Headline** (`700`, `1.9rem`, `1.25` line-height, `-0.01em` tracking, uppercase): Top-level page section headings anchored above a `1px` bottom rule.
- **Title** (`700`, `1.32rem` on control-course and overview sheet heads; `1.08rem`-`1.12rem` on chart, tracker, policy, and state headings; uppercase `0.005em` tracking in `Barlow Condensed`; plus `1.25rem` mixed-case `Barlow` in slide-over drawer titles): Panel, sheet, and drawer headings.
- **Body** (`400`, `1rem` / `16px`, `1.55` line-height, max `60ch`-`78ch` measure): Default prose, descriptions, and `0.91rem` dense data table cells.
- **Label** (`600`-`700`, `0.78rem`-`0.92rem`, `1.25` line-height): Form labels (`0.83rem`), table column headers (`0.84rem` bold), buttons (`0.92rem`), compact controls (`0.88rem`), and status tags (`0.78rem`).

### Named Rules
**The Tabular Numeral Rule.** Every numeric count, quota breakdown, percentage, date span, and tabular figure enforces tabular numerals so column totals and live counters align vertically without horizontal jitter.

**The Condensed Wayfinding Rule.** Barlow Condensed uppercase is limited to navigation brand titles, page headings, sheet and panel headers, hero counts, and numbered control-point circles; dense data cells, filter inputs, and modal body copy stay in regular-width Barlow.

## Layout

Pages share a single-column centered `1320px` shell (`28px` desktop horizontal padding, `20px` at `<= 1120px`, `16px` at `<= 720px`) topped by a sticky `64px` horizontal header. Multi-view routing toggles one active page section group at a time via URL hash so wide control decks and data tables use the full viewport width without left-rail compression.

Spatial rhythm follows consistent modular increments (`4px`, `8px`, `12px`, `16px`, `20px`, `28px`):
- **Masthead Grid:** Asymmetric `1.35fr : 1fr` split (`28px` gap, `320px` minimum secondary card) collapsing to single column at `<= 1120px`.
- **Control Course Track:** `5` equal columns (`14px` gap) collapsing to `3` columns at `<= 1120px` and `1` column at `<= 720px`.
- **Filter Workbench:** `4` equal columns (`12px` gap) with a `2`-column keyword span, collapsing to `2` columns at `<= 1120px` and `1` column at `<= 720px`.
- **Overview & Analytics Grids:** `2`-column equal splits (`18px` gap) with wide lead chart panels spanning `2` columns; tracker layouts use a `1.45fr : 0.95fr` split (`20px` gap) paired with a `2`-column agency card grid (`12px` gap).
- **Navigation & Table Collapse:** Below `960px`, horizontal navigation and primary CTA move into a slide-in left drawer (`min(300px, 86vw)`, `180ms ease-out` transform). Below `720px`, wide desktop tables hide in favor of stacked mobile cards with `>= 44px` tap targets.

### Named Rules
**The Full-Canvas Header Rule.** Primary navigation stays anchored in a compact sticky horizontal topbar on desktop (`> 960px`) and shifts into a left slide-in drawer below 960px, preserving full canvas width for multi-column filter decks and tabular data.

**The Responsive Card-Swap Rule.** Dense horizontal data tables are replaced below 720px by stacked single-column cards with 44px-minimum action rows rather than forcing horizontal pinch-scrolling on mobile.

## Elevation & Depth

This system is flat by default. Resting cards, filter decks, table wrappers, and policy panels carry zero drop shadows and establish hierarchy strictly through surface value steps (`#F1F3EF` ground -> `#FFFFFF` sheet -> `#E6E9E2` / `#F7F8F5` recessed wells, and `#121311` -> `#1B1D19` -> `#242620` / `#161814` in dark mode) combined with `1px` contour hairlines.

### Shadow Vocabulary
- **Elevated Overlay** (`box-shadow: 0 16px 40px rgba(27, 25, 22, 0.22)` light, `0 20px 48px rgba(0, 0, 0, 0.65)` dark): Applied solely to the slide-over detail modal and mobile navigation drawer sitting above dimmed backdrop scrims (`rgba(18, 19, 17, 0.55)` drawer, `rgba(18, 19, 17, 0.62)` detail modal).
- **Finish Control Double Ring** (`box-shadow: inset 0 0 0 2px var(--bg), inset 0 0 0 4px var(--accent)`): Applied solely to the terminal control-point badge to render the concentric ISOM finish marker without outer lift.

### Named Rules
**The Flat-Paper Rule.** Resting cards, tables, and control panels never cast ambient drop shadows; hierarchy relies on surface value shifts and 1px contour hairlines, reserving shadows strictly for modal drawers and overlays.

## Shapes

Form language favors crisp cartographic geometry over soft consumer rounding:
- **Interactive Controls & Tags (`4px` radius):** Buttons, inputs, selects, status tags, active filter tags, segmented control trays and tabs, modal key-value tiles, and drawer nav links all share `4px` corners.
- **Data Sheets & Containers (`8px` radius):** Coverage cards, course cards, sheet cards, filter decks, table wrappers, mobile cards, chart panels, tracker cards, policy cards, and state boxes share `8px` corners with `1px` solid borders.
- **Meter Tracks (`2px` radius):** Progress bars, status proportion bars, and horizontal analytics tracks use tight `2px` ends (`3px` on skeleton loaders).
- **True Circles (`50%`):** Strictly limited to `30px` numbered control-point badges and `11px` legend indicator dots.
- **Contour Motif Clipping:** A single low-contrast topographic SVG (`rgba(140, 90, 43, 0.22)` light, `rgba(184, 155, 122, 0.2)` dark) sits clipped top-right inside the masthead strip and never repeats beneath forms, charts, or tables.

### Named Rules
**The No-Capsule Rule.** Tags, active filter tokens, and segmented buttons use crisp 4px corners with 1px borders; 50% circular geometry is restricted exclusively to numbered control-point badges and 11px legend dots.

## Components

Interactive primitives share `150ms ease` color and border transitions, `3px solid` Course Purple keyboard focus outlines (`2px` offset), and `>= 44px` touch heights on mobile and primary toolbar controls.

### Buttons
- **Shape:** Sharp rectangular controls (`4px` radius) with `1px` borders and `1px` downward press feedback.
- **Primary:** Course Purple `#6B21A8` (dark `#6D28D9`) fill with `#FFFFFF` label, `0 18px` horizontal padding (`0 14px` compact), `min-height: 44px`.
- **Hover / Focus:** Shifts to `#581C87` (dark `#7C3AED`) with `3px` Course Purple focus ring; disabled buttons drop to `0.45` opacity.
- **Outline / Star Toggle:** Outline buttons pair `#FFFFFF` (dark `#1B1D19`) fill with `#6B5238` (dark `#9A8468`) contour border, shifting to `#E6E9E2` (dark `#242620`) on hover; star favorite toggles sit at `38px x 38px` in desktop table rows (`44px x 44px` on mobile) and invert to solid Course Purple fill when active.

### Chips & Tags
- **Quick-Filter Links:** Underlined inline text buttons (`min-height: 44px`, `0.88rem`) highlighting in bold Course Purple when matched.
- **Active Filter Tags:** Dismissible `44px`-tall rectangular tokens (`4px` radius, `0 12px` padding) in `#F3E8FF` with `#6B21A8` border and `#581C87` text, inverting to solid primary purple on hover.
- **Status & Qualification Tags:** Compact `4px`-radius `1px`-bordered labels (`2px 7px` padding, `0.78rem` weight `600`) mapping neutral education levels to `#E6E9E2`, verified complete items to Thicket Green, pending cautions to Open Amber, and preliminary decrees to Marsh Blue.

### Cards & Containers
- **Corner Style:** `8px` radius across coverage cards, sheet cards, filter decks, chart panels, tracker cards, policy cards, table wrappers, mobile cards, and state boxes.
- **Background & Border:** Runnable White `#FFFFFF` (dark `#1B1D19`) inside `1px solid #CFD6C9` (dark `#34372E`); error state boxes invert to Alert Crimson Wash `#FEE2E2` with `#B91C1C` border.
- **Shadow Strategy:** Flat (`none`).
- **Internal Padding:** `20px 22px` on overview sheets and coverage cards, `20px` on chart panels, `15px`-`18px` on dense tracker cards and filter decks, dropping to `16px` on `<= 720px` viewports.

### Inputs & Fields
- **Style:** `44px` minimum height, `8px 12px` padding, `4px` radius, `1px solid #6B5238` contour border on filter workbench controls (`#CFD6C9` on topbar search), over `#F7F8F5` quiet surface (`0.83rem` weight-`600` top label).
- **Focus:** Shifts surface from `#F7F8F5` to `#FFFFFF`, border to `#6B21A8`, plus `3px` keyboard focus outline (`2px` offset).

### Navigation
- **Top Course Bar:** Sticky `64px`-minimum white header with `1px` bottom border, `26px` folded-map SVG mark and uppercase `Barlow Condensed` brand title, horizontal `0 12px` route tabs (`3px` bottom border indicator turning Course Purple on the active route), `240px` quick search, theme toggle, and Course Purple primary CTA.
- **Segmented Controls:** `4px`-padded `#E6E9E2` trays holding `44px`-tall tabs; active option lifts to `#FFFFFF` fill with `#6B21A8` border and ink.
- **Mobile Drawer:** Left-anchored `min(300px, 86vw)` panel (`1px` right contour border, Elevated Overlay shadow, `180ms ease-out` slide) with `44px` navigation rows and Course Purple Wash active state.

### Data Tables & Detail Drawer
- **Tables:** `8px`-radius wrapper enclosing `0.91rem` `Barlow` rows (`12px 14px` padding, `1px` `#CFD6C9` row lines, `#F7F8F5` row hover) under `#E6E9E2` column headers anchored by a `2px solid #6B5238` bottom rule and right-aligned tabular quota columns (`1.25rem` `Barlow Condensed` totals).
- **Detail Drawer:** Right-anchored slide-over (`min(640px, 100%)`, `1px solid #6B5238` left border, Elevated Overlay shadow) with `#F7F8F5` sticky header and footer, `2`-column summary tiles, bordered qualification list items, and inline external-link SVG indicators on PDF links.

### Control Course Deadline Track
- **Structure:** Horizontal `5`-column grid pairing a milestone header rail with a `2px` Course Purple connecting line, `30px` circular numbered badge (`Barlow Condensed` `700`), and countdown pill above an `8px`-radius milestone card.
- **States:** Upcoming nodes show hollow purple-ringed badges on white cards; the active node fills the badge solid purple with a Course Purple Wash card and purple border; past nodes step down to `#E6E9E2` ground and muted `#6B5238` ring; the final checkpoint renders an ISOM double concentric ring via inset shadows.

## Do's and Don'ts

### Do:
- **Do** reserve Course Purple (`#6B21A8` light / `#C084FC` & `#6D28D9` dark) strictly for active routes, current checkpoints, selected filters, focus rings, and primary CTAs.
- **Do** enforce tabular numerals and `Barlow` / `Barlow Condensed` role boundaries across all counts, dates, quotas, and table columns.
- **Do** separate resting sheets and tables through `#F1F3EF` vs `#FFFFFF` (dark `#121311` vs `#1B1D19`) value steps and `1px` contour hairlines instead of drop shadows.
- **Do** preserve `>= 44px` interactive tap targets, `3px` focus-visible outlines, and WCAG AA contrast ratios across both light and dark themes.
- **Do** encode release and verification status strictly through the three ISOM map-legend pairings (Thicket Green, Open Amber, Marsh Blue) with explicit text labels.

### Don't:
- **Don't** add institutional logos, government crests, agency emblems, emojis, or em dashes anywhere in copy, labels, or iconography.
- **Don't** use capsule/pill (`9999px`) badges on filters, status tags, or buttons; reserve `50%` circles solely for numbered control-point badges and legend dots.
- **Don't** restore dark-navy left sidebars, floating shadow stacks on resting cards, or gradient fills on charts and panels.
- **Don't** place topographic contour SVG artwork behind form fields, tables, or dense multi-line reading areas.
- **Don't** strip current-page indicators, pressed-state attributes, keyboard focus traps, or the `<= 720px` card fallback for multi-column tables.
