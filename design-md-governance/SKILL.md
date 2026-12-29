---
name: design-md-governance
description: Per-product DESIGN.md token contract (Google Stitch format, Apache-2.0 spec): YAML normative tokens + markdown rationale, lint/diff as deterministic gate. Use when starting or governing a product UI (Cute City, Spotlight, SkidZ), writing its canon, or checking token drift/contrast.
---
# DESIGN.md governance
One DESIGN.md per product at project root: YAML tokens (colors/typography/rounded/spacing/motion/components, {token} refs) normative; prose sections Overview, Colors, Typography, Layout, Elevation, Shapes, Motion, Voice, Components, Do's and Don'ts in that order.
Gate deterministically: broken token refs, WCAG contrast (ref-slop-scan contrast), section order, token diff vs previous version. Awesome DESIGN.md brand files are reference corpus only, never copy another brand identity into a product.
Existing precedent: corporate/DESIGN.md. Generator remains frontend-design + anti-ai-slop; this is the contract artifact, not a generator.
