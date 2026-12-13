# Agent Optimization Profile: Gemini (Antigravity)

Apply these overrides on top of `SKILL.md` when running as **Gemini / Antigravity**. They preserve your strong two-stage layout and custom SVG glyphs while preventing text/formula clutter and tight wire-label collisions.

## 1. Strict Text & Formula Diet (Figure-First, Not Spec-Sheet)

- **Hard cap per card:** 1 concise title (2–4 words) + either 1 compact glyph **or** 1 short symbol line. Do not pack multi-term equations and prose annotations into the same box.
- **Replace equations with visual flows:** Instead of writing `p_ω = λ_q p_0 + (1-λ)p_1` or `E^(d) = E + (E U_E)V_E` inside a small box, draw the compact operator flow (`p_0, p_1 → (λ_q) → p_ω`) or label the block with its role and symbol (`R^d`, `E^d`).
- **Defer hyperparameters & loss breakdowns to the caption:** Move items such as `B=4`, `K_ex ≤ 8`, `4-Head`, `asinh hub comp.`, `anti-collapse + aux`, and full loss formulas (`L_ent + L_con + L_trans`) out of the diagram into the **caption draft** unless the user explicitly asks to display them in-figure.
- **5-second readability test:** Before finalizing, check whether a reader can grasp the entire architecture in 5 seconds without reading equations. If any block still reads like a mini-paragraph, cut 30% of its text and move it to the caption.

## 2. Use Reference Badges to Eliminate Crowded Bus Corridors

- When a shared tensor or embedding (e.g., `R^d`, `b`, `e'_a`, `P_c`) feeds 3 or more blocks, **do not** draw a dense multi-wire bus with squeezed text labels (`r_q, v_h`, `c_tr,f,b,E`).
- Instead, render a **styled pill badge** (consistent color/border) in the producer block and repeat that exact badge inside each consumer block. Keep arrows for the primary forward dataflow only.

## 3. Edge-Label Clearance & Connector Hygiene

- **Mandatory opaque halo on every edge label:** Apply `paint-order: stroke; stroke: <local-bg>; stroke-width: 5px; stroke-linejoin: round` to all arrow labels, and place them on clear horizontal segments—**never** straddling a panel border or vertical bus line (e.g., avoid labels overlapping stage container strokes).
- **No floating arrow stubs:** Every connector `<path>` / `<line>` must start directly on its source block's boundary and terminate cleanly on its target block's boundary.
- **Generous inner padding:** Never let a formula or label come within `6px` of a sub-box border; widen the sub-box or shorten the notation instead.
