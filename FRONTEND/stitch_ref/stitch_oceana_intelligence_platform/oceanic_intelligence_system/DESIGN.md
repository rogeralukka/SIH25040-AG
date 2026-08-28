---
name: Oceanic Intelligence System
colors:
  surface: '#081421'
  surface-dim: '#081421'
  surface-bright: '#2e3a48'
  surface-container-lowest: '#040f1b'
  surface-container-low: '#101c29'
  surface-container: '#15202d'
  surface-container-high: '#1f2b38'
  surface-container-highest: '#2a3643'
  on-surface: '#d7e3f5'
  on-surface-variant: '#c4c6cf'
  inverse-surface: '#d7e3f5'
  inverse-on-surface: '#26313f'
  outline: '#8e9198'
  outline-variant: '#44474e'
  surface-tint: '#b0c8f0'
  primary: '#b0c8f0'
  on-primary: '#183152'
  primary-container: '#001d3d'
  on-primary-container: '#6f86ab'
  inverse-primary: '#485f83'
  secondary: '#5bd5fc'
  on-secondary: '#003543'
  secondary-container: '#00a3c8'
  on-secondary-container: '#003341'
  tertiary: '#a5c8ff'
  on-tertiary: '#00315f'
  tertiary-container: '#001d3d'
  on-tertiary-container: '#6186bc'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#d5e3ff'
  primary-fixed-dim: '#b0c8f0'
  on-primary-fixed: '#001c3b'
  on-primary-fixed-variant: '#30486a'
  secondary-fixed: '#b7eaff'
  secondary-fixed-dim: '#5bd5fc'
  on-secondary-fixed: '#001f28'
  on-secondary-fixed-variant: '#004e61'
  tertiary-fixed: '#d4e3ff'
  tertiary-fixed-dim: '#a5c8ff'
  on-tertiary-fixed: '#001c3a'
  on-tertiary-fixed-variant: '#1e4879'
  background: '#081421'
  on-background: '#d7e3f5'
  surface-variant: '#2a3643'
typography:
  display-lg:
    fontFamily: Playfair Display
    fontSize: 64px
    fontWeight: '400'
    lineHeight: '1.1'
    letterSpacing: -0.02em
  display-lg-mobile:
    fontFamily: Playfair Display
    fontSize: 40px
    fontWeight: '400'
    lineHeight: '1.2'
    letterSpacing: -0.01em
  headline-md:
    fontFamily: Playfair Display
    fontSize: 32px
    fontWeight: '400'
    lineHeight: '1.3'
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.6'
  body-md:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.6'
  label-technical:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '500'
    lineHeight: '1.4'
    letterSpacing: 0.05em
  label-caps:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: '600'
    lineHeight: '1.2'
    letterSpacing: 0.1em
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  unit: 8px
  container-max: 1440px
  gutter: 32px
  margin-desktop: 64px
  margin-mobile: 24px
---

## Brand & Style
The design system embodies the persona of a world-class oceanographic research institution—authoritative, serene, and technically advanced. The narrative is built on the triad of "Ocean as environment, Data as instrument, AI as interface." 

The style is **Refined Minimalist with Glassmorphic accents**, avoiding the frantic energy of typical SaaS platforms in favor of a calm, atmospheric density. It utilizes architectural glass effects and subtle translucency to suggest the layering of water and light, while maintaining the structural precision of a scientific instrument. The emotional response is one of trust, depth, and clarity.

## Colors
The palette is rooted in the "Abyssal Zone," using a deep monochromatic foundation to represent the vastness of the ocean. 

- **Primary & Neutral:** `#000814` (Midnight) and `#001D3D` (Deep Navy) form the background and surface layers.
- **Accents:** `#4CC9F0` (Sea-foam) is used exclusively for critical data points, active AI states, or precise interactive triggers. It must be used sparingly to maintain a premium feel.
- **Functional:** `#003566` provides a mid-tone for structural elements like borders and secondary buttons.
- **Highlights:** Soft natural whites and low-opacity blues are used for text and iconography to ensure legibility without breaking the dark atmospheric immersion.

## Typography
The typography contrasts editorial elegance with technical precision.

- **Headlines:** Uses a refined serif to evoke the feeling of a prestigious journal or scientific publication. Large headlines should use a slight negative letter-spacing.
- **Body:** Uses a neutral sans-serif for high legibility during long-form data analysis and conversational AI interactions.
- **Data & Labels:** Uses a monospaced font for all numerical data, coordinates, and technical metadata. This reinforces the "instrumental" nature of the interface.

## Layout & Spacing
The layout follows a **Sophisticated Editorial Grid** that prioritizes whitespace and asymmetrical compositions to create a sense of scale and importance.

- **Grid:** A 12-column fluid grid on desktop with generous 32px gutters. Elements should often be offset or span unusual column counts (e.g., a 7-column main chat area with a 3-column data sidebar and 2 columns of whitespace).
- **Margins:** Large outer margins (64px+) prevent the UI from feeling "crowded," maintaining a calm, premium atmosphere.
- **Rhythm:** Use an 8px base unit. Vertical rhythm should be loose, allowing content to breathe.

## Elevation & Depth
Depth is created through **Material Layering** rather than traditional drop shadows.

- **Backdrop Blurs:** Use high-diffusion (20px-40px) backdrop filters on surfaces to create the "Architectural Glass" effect. 
- **Tonal Tiers:** Surfaces deeper in the background use the darkest neutral (`#000814`). Elevated panels use a slightly lighter navy with 80% opacity.
- **Inner Glows:** Instead of shadows, use 1px inner borders with very low opacity (10-15% white or sea-foam) on the top and left edges to simulate light hitting the edge of a glass pane.

## Shapes
The shape language is **Soft and Precise**. 

Avoid sharp, aggressive corners, but also avoid overly "bubbly" or playful curves. A 0.25rem (4px) base radius provides a hint of softness while maintaining the structural integrity of a professional instrument. Larger containers like cards or the main AI input box may use 0.5rem (8px) for a subtle distinction.

## Components
- **Conversational Input:** A wide, translucent glass bar at the bottom. Typography inside should be the technical mono font for "system prompts" and the standard sans-serif for user text.
- **Buttons:** Primary buttons use a ghost-style with a subtle `#4CC9F0` border and no fill, or a very dark fill. Secondary buttons are text-only with `label-caps` styling.
- **Cards:** Defined by 1px low-opacity borders (`#003566`) and backdrop blurs. No heavy shadows.
- **Data Viz:** Charts should use thin stroke weights (1px) and the primary accent color for data lines. Background grid lines in charts should be barely visible (5% white).
- **Chips/Status:** Small, monospaced labels with a tiny circular dot indicator for "Live" or "Processing" states.
- **Scrollbars:** Custom-styled to be ultra-thin (4px) and semi-transparent, disappearing when not in use to avoid visual clutter.