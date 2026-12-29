---
name: vercel-web-guidelines
description: Audit UI source against Vercel Web Interface Guidelines (104 rules, ~90 distinct): accessibility, focus, forms, animation, typography, images, performance, i18n, anti-patterns. Auditor only, not a visual generator. Use after building UI, alongside anti-ai-slop (aesthetics) and ref-slop-scan (deterministic gate).
license: MIT (rules text, Copyright 2025 Vercel Labs; upstream vercel-labs/web-interface-guidelines, pinned snapshot in references/command.md)
---
# Vercel Web Guidelines (auditor layer)
Read references/command.md, check named files rule by rule, report file:line findings grouped by file, pass if clean.
Estate adaptation: sentence case headings/buttons (frontend-design) overrides upstream Title Case. React/Tailwind-flavoured rules apply only where that stack is in use.
One-visual-generator rule: frontend-design + anti-ai-slop generate; this skill, Impeccable detector, and ref-slop-scan only audit. Never let an auditor deal a palette/layout.
