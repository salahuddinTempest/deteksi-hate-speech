# Design System

## Theme Strategy
A vibrant and colorful interface that avoids plain white backgrounds. It uses a "Committed" color strategy with soft lavender and indigo tones to feel energetic and modern, while maintaining clear contrast for the text analysis tool.

## Color Palette (OKLCH)
- **Background (`--bg-body`)**: `oklch(0.96 0.03 280)` (Soft lavender/indigo tint)
- **Surface (`--bg-surface`)**: `oklch(1 0 0)` (Pure white for cards to maintain readability)
- **Surface Hover (`--bg-surface-hover`)**: `oklch(0.98 0.01 280)`
- **Border (`--border-subtle`)**: `oklch(0.85 0.05 280)` (Tinted border)
- **Border Focus (`--border-focus`)**: `oklch(0.65 0.25 320)` (Vibrant pink/violet)
- **Primary Text (`--text-main`)**: `oklch(0.25 0.04 280)` (Deep indigo text)
- **Secondary Text (`--text-muted`)**: `oklch(0.50 0.06 280)`
- **Primary Brand (`--accent-primary`)**: `oklch(0.60 0.20 280)` (Rich vibrant indigo for buttons and headers)
- **Accent Hover (`--accent-hover`)**: `oklch(0.55 0.25 280)`
- **Safe Verdict (`--status-safe`)**: `oklch(0.60 0.18 150)` (Vibrant, accessible emerald green)
- **Safe Verdict Bg (`--status-safe-bg`)**: `oklch(0.94 0.06 150)`
- **Hate Verdict (`--status-hate`)**: `oklch(0.60 0.22 20)` (Vibrant, accessible crimson)
- **Hate Verdict Bg (`--status-hate-bg`)**: `oklch(0.94 0.06 20)`

## Typography
- **Font Family**: 'Inter', system-ui, -apple-system, sans-serif.
- **Hierarchy**:
  - `h1`: 2.5rem, font-weight 700, letter-spacing -0.03em.
  - `h2`: 1.5rem, font-weight 600, letter-spacing -0.02em.
  - `body`: 1rem (16px), line-height 1.6, max-width 70ch.
  - `mono` (for processed text): 'JetBrains Mono', 'Fira Code', monospace, 0.875rem.

## Spacing & Layout
- **Container**: Max-width of 800px to keep reading length comfortable.
- **Rhythm**: Base unit 8px. Use 16px (1rem) for component padding, 32px (2rem) between sections.
- **Border Radius**: 12px for cards and containers, 8px for buttons and inputs. (Avoiding over-rounded pills).

## Interaction & Motion
- **Transitions**: 200ms `ease-out` for hover states and opacity.
- **Focus States**: 2px solid ring using `--accent-primary`, offset by 2px with the background color to ensure visibility.
- **Results Reveal**: Soft fade-in and slight slide-up (10px) using `cubic-bezier(0.16, 1, 0.3, 1)` to feel snappy and premium.
