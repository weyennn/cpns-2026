# DESIGN.md - Peta Formasi CPNS 2026

## Design Read
Reading this as: public-data formation explorer and analysis dashboard for general CPNS 2026 applicants across Indonesia, in a warm editorial civic-data style, dial ENERGY 2 / RHYTHM 2 / MOTION 1.

## Dials
- ENERGY: 2 (confident civic-editorial contrast, clear hierarchy, authoritative data framing without flashy hype)
- RHYTHM: 2 (consistent analytical grid with deliberate structural breaks between the finder, comparative charts, agency rules table, and national release tracker)
- MOTION: 1 (hover states, crisp focus rings, subtle drawer/tab state transitions only; zero floating/bouncing loops)

## Identity and Brand
- Product name: Peta Formasi CPNS 2026 (pure typographic wordmark, no decorative icon or fabricated emblem)
- Audience: Indonesian public searching CPNS 2026 formations across all education levels, majors, agencies, and formation categories
- Identity motif: Crisp hairline rule with an editorial index number (`01`, `02`, `03`, `04`) anchoring each major analytical section and tabular numerals throughout all data views

## Color Palette (2 core + 1 accent + neutrals, verified WCAG AA in both modes)
### Light Mode (Default - Warm Civic Paper)
- Background canvas: `#F7F5F0` (warm paper reduces glare during long table reading)
- Surface card/panel: `#FFFFFF` (clean elevation contrast against canvas without heavy drop shadows)
- Subtle surface: `#EEEAE1` (table headers, filter wells, secondary summary bands)
- Primary Ink (core 1): `#162B49` (deep civic navy for headlines, primary buttons, and active navigation)
- Secondary Ink / Body: `#1F2933` (high-contrast charcoal for body and table rows)
- Muted Text: `#4B5563` (verified >= 4.5:1 on both `#FFFFFF` and `#F7F5F0`)
- Accent (terracotta ochre): `#A8431D` (used sparingly for active focus highlights, primary callouts, and key chart highlight bars; verified >= 4.5:1 with white text and on `#FFFFFF`)
- Secondary Core (slate teal for secondary data series / verified status): `#1B5E63` (verified >= 4.5:1 on light surfaces)
- Border: `#D4CFC4` (crisp hairline structural divider; component borders `#8A8375` where 3:1 non-text contrast is required)

### Dark Mode (Full Toggle Support)
- Background canvas: `#11161D` (deep slate ink)
- Surface card/panel: `#18202B`
- Subtle surface: `#202B3A`
- Primary Ink / Headline: `#F3F5F8`
- Body Text: `#E2E7EE`
- Muted Text: `#A8B3C2` (verified >= 4.5:1 on `#18202B` and `#11161D`)
- Primary Interactive Fill: `#9EC2F0` with `#0F172A` dark ink text, or `#2B5288` with `#FFFFFF` text (verified >= 4.5:1)
- Accent (warm amber-terracotta): `#E68A5C` (verified >= 4.5:1 on `#18202B`)
- Secondary Core (bright teal): `#5CC4C9` (verified >= 4.5:1 on `#18202B`)
- Border: `#313E50` (interactive border `#6E8098` >= 3:1)

## Typography
- Display / Headings: `Plus Jakarta Sans` (Google Fonts with clean fallback `-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`) - Indonesian-friendly geometric humanist sans with crisp legibility for civic headlines.
- Body & Tables: `IBM Plex Sans` (fallback `system-ui, sans-serif`) - designed for dense technical/data tables with clean numerals and clear distinction between `1`, `I`, and `l` (critical for education codes like `D-III`, `S-1`, `SLTA`).
- Tabular Figures: `font-variant-numeric: tabular-nums` on every number, count, IPK, salary, and percentage so columns align cleanly without resorting to decorative monospace headings.

## One-Line Reasons (R-31)
- Color: Warm civic paper and deep navy evoke official public statistical bulletins rather than generic SaaS templates, while terracotta serves as the single deliberate focal accent.
- Typography: Plus Jakarta Sans gives editorial authority to Indonesian headings while IBM Plex Sans preserves fast scanning in dense 4,000+ row formation tables.
- Layout: Leads immediately with the Formation Finder (the primary user decision: "which formations match my major and level?") instead of burying it under a marketing hero or four generic stat cards.
- Spacing: Tighter spacing inside data controls and generous vertical breaks (`48px-64px` desktop, `28px-36px` mobile) between the four analytical sections establish RHYTHM 2.
- Borders and Radius: Sharp-to-subtle radii (`4px` inputs/badges, `8px` panels, `0px` table dividers) with hairline borders keep visual noise low; shadows are restricted solely to the floating detail drawer and sticky bar elevation.
- Charts: Every SVG chart states the exact analytical question in its title and includes an explicit toggle for Kemenhut (70,000 rows) so smaller agencies remain legible and comparable.
