# Design System

## Theme Strategy
A sky-atmosphere interface derived from a sunset sky reference photo. Uses a "Committed" color strategy with a deep sky-blue gradient as the dominant surface and warm peach/golden tones for hate verdicts and sunlit cloud accents. CSS-only animated clouds drift across the background for atmosphere.

## Color Palette (OKLCH)
- **Background gradient**: `oklch(0.82 0.05 245)` → `oklch(0.92 0.03 250)` (Deep sky to pale horizon)
- **Surface (`--bg-surface`)**: `oklch(1 0 0)` (Pure white for cards)
- **Surface Hover (`--bg-surface-hover`)**: `oklch(0.96 0.02 245)`
- **Border (`--border-subtle`)**: `oklch(0.82 0.04 245)` (Sky-tinted border)
- **Border Focus (`--border-focus`)**: `oklch(0.48 0.16 280)` (Deep violet-blue)
- **Primary Text (`--text-main`)**: `oklch(0.15 0.04 250)` (Deep sky navy, 4.8:1 on body)
- **Secondary Text (`--text-muted`)**: `oklch(0.38 0.04 245)`
- **Primary Brand (`--accent-primary`)**: `oklch(0.50 0.14 245)` (Rich sky blue)
- **Accent Hover (`--accent-hover`)**: `oklch(0.44 0.16 245)`
- **Safe Verdict (`--status-safe`)**: `oklch(0.70 0.10 80)` (Golden — sunlit cloud)
- **Safe Verdict Bg (`--status-safe-bg`)**: `oklch(0.93 0.04 80)`
- **Hate Verdict (`--status-hate`)**: `oklch(0.62 0.16 40)` (Warm peach-coral)
- **Hate Verdict Bg (`--status-hate-bg`)**: `oklch(0.93 0.05 40)`
- **Sky Peach (`--sky-peach`)**: `oklch(0.80 0.08 55)` (Cloud highlight accent)

## Typography
- **Font Family**: 'Inter', system-ui, -apple-system, sans-serif.
- **Hierarchy**:
  - `h1`: 2.5rem, font-weight 700, letter-spacing -0.03em, `text-wrap: balance`.
  - `body`: 1rem (16px), line-height 1.6, max-width 70ch, `text-wrap: pretty`.
  - `label`: 0.8125rem, font-weight 600, uppercase, letter-spacing 0.04em.
  - `mono` (for processed text): 'JetBrains Mono', 'Fira Code', monospace, 0.875rem.

## Spacing & Layout
- **Container**: Max-width of 720px to keep reading length comfortable.
- **Rhythm**: Base unit 8px. Use 16px (1rem) for component padding, 32px (2rem) between sections.
- **Border Radius**: 12px for cards and containers, 8px for buttons and inputs.

## Interaction & Motion
- **Transitions**: 200ms `ease-out` for hover states and opacity.
- **Focus States**: 2px solid ring using `--accent-primary`, offset by 2px.
- **Results Reveal**: Soft fade-in and slide-up (10px) using `cubic-bezier(0.16, 1, 0.3, 1)`.
- **Sky Clouds**: 5 CSS-only cloud shapes drift across the viewport at varying speeds (38–60s), opacity, and vertical positions. Hidden on mobile. One cloud is peach-tinted (sunlit).
- **Reduced Motion**: All animations and cloud drift disabled via `prefers-reduced-motion: reduce`.
