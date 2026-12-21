# collaborative-de-ai-rewriting

[中文说明 → `README.md`](./README.md)

A standalone, bilingual-documented companion skill (`SKILL.md`) for **collaborative de-AI rewriting** of Chinese formal and semi-formal prose (academic paragraphs, literature reviews, research reports, course essays, internship summaries, and structured reflections).

> **Language note:** The core rulebook (`SKILL.md`) is written in **Chinese** and targets Chinese formal/semi-formal prose conventions (such as disyllabic rhythm, logical flow without telegraphic clipping, and Chinese punctuation handling).

---

## Relationship to `aggressive-de-ai-rewriting`

This skill is designed as a sister skill to `aggressive-de-ai-rewriting`, yet this repository is **100% standalone with zero external skill dependencies**. You can install and use it completely on its own.

- **`aggressive-de-ai-rewriting`**: Built for explicit, one-pass, heavy syntactic restructuring when reducing mechanical AIGC patterns is the primary goal.
- **`collaborative-de-ai-rewriting` (this skill)**: Built for authors who want to preserve their natural cadence and judgment, fix only genuine frequency abuse or flow problems, and collaborate with the model before any structural rewrite or gap-filling.

---

## Core Philosophy: 3 Diagnostic Questions

Instead of enforcing rigid phrase blacklists, the editor applies three context-aware checks alongside a **Deletion & Reversion Test** (drop any added word if the sentence stands without it; revert any swapped word if the original was shorter and more accurate):

1. **Scene fit (`场景是否匹配`)**: Does an expression such as `值得注意的是`, `不是……而是……`, or `总而言之` actually earn its weight here? Keep it when it carries real meaning; trim it when it is filler.
2. **Frequency abuse (`频次是否滥用`)**: Is the same transition or framing template repeated mechanically within the same or neighboring paragraphs? One justified use is fine; stacked repetition gets trimmed.
3. **Flow & logic jumps (`脉络跳跃`)**: Does the paragraph read like a stuffed keyword collage, or jump from A to C while missing B?

---

## Three-Tier Collaborative Gate

| Tier | Trigger | Behavior |
| --- | --- | --- |
| **1. Light Language Polish (Quiet Fix)** | Coherent logic; only repetition, misplaced grandiosity, or clipped monosyllables | Apply minimal, quiet edits and return clean plain text |
| **2. Flow & Structure (Diagnose + Ask)** | Logic jumps (A → C missing B), keyword-collage reordering, or cutting arguments | Pause before rewriting; give an independent editor's diagnosis and **1–3 concise, option-backed questions** without inventing missing causes |
| **3. Hands-Off Mode** | User explicitly says “直接改 / 别问了” (just rewrite / stop asking) | Execute in one pass, **except** never fabricate unstated causes or data—flag genuine gaps briefly outside the pure body |

---

## Plain-Text-First Word Delivery Gate

Even when the source file is a `.docx` document, **all drafting, diagnostic discussions, and revision rounds default strictly to plain text in chat**. Word files are created, exported, or edited **only after** the user explicitly confirms the final version or commands using Word. When touching `.docx` XML, non-body elements (`w:drawing`, `w:pict`, `v:imagedata`, `m:oMath`/`m:oMathPara`, captions, headers/footers) and run-level `w:rPr` formatting are preserved, and a backup is kept before writing.

---

## Recommended Models & Thinking Effort

Based on the author's testing preference, **Gemini 4 Neon** with **extended thinking** is recommended for balancing strict fact preservation, structural diagnosis, and restrained editing without over-rewriting. Other reasoning-capable models can also load this skill directly.

---

## Repository Structure & Installation

```text
collaborative-de-ai-rewriting/
├── SKILL.md                    # Core execution rules (Chinese, standalone)
├── README.md                   # Chinese documentation
├── README_EN.md                # English documentation (this file)
├── examples/
│   └── before_after.md         # 2 illustrative examples (mechanism demo only)
├── scripts/
│   └── verify_fidelity.py      # Zero-dependency Python 3 fidelity & .docx inspector
├── CHANGELOG.md                # Bilingual changelog
└── LICENSE                     # MITNC-1.0 License
```

Copy the `collaborative-de-ai-rewriting/` folder into your AI assistant's skills directory, or paste `SKILL.md` directly into your project/system instructions.

---

## Usage Modes

- **Default (Pure Output):** Paste your text. Tier-1 passages return pure plain text; Tier-2 passages pause with a concise diagnosis and 1–3 option-backed questions.
- **Review / Diff Mode (`审校模式` / `附带对比`):** Ask for review mode to receive a brief summary of what was kept, trimmed, or flagged alongside the revised text.
- **Hands-Off Mode (`直接改 / 别问了`):** Request a single-pass edit; real logic/data gaps remain unfabricated and are noted briefly outside the body.

---

## Verification Script: `scripts/verify_fidelity.py`

A zero-dependency Python 3 safety-net script using only the standard library:

```bash
# Show bilingual help
python3 scripts/verify_fidelity.py --help

# Compare original vs. revised text for hard facts, length drift, and informational counts
python3 scripts/verify_fidelity.py original.txt revised.txt

# Inspect a .docx file for protected non-body XML elements
python3 scripts/verify_fidelity.py --inspect-docx draft.docx
```

The script acts as a **safety net, not a rigid failure gate**:
- Flags diffs in standards, model identifiers, and numbers/units;
- Warns on length drift (noting short-text variance caveats);
- Reports **informational counts** for punctuation (counting Chinese `——` cleanly as 1 em-dash unit rather than 2) and repeated phrases without turning them into hard failures.

---

## Academic Integrity Disclaimer

This skill helps authors improve clarity, logical coherence, and natural phrasing while preserving factual integrity and authorial voice. It makes **no guarantee** of passing or evading any AIGC detector and never substitutes for original research or reasoning. Authors remain responsible for verifying all facts, citations, and claims and for complying with their institution's AI-assisted writing disclosure policies.

---

## License

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](https://github.com/the-shop/mitnc/blob/main/LICENSE)

Licensed under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE) (SPDX: `LicenseRef-MITNC-1.0`): MIT-style permissive terms for everyone except Anthropic, PBC and its affiliates and other Excluded Parties, who receive no rights. See [LICENSE](LICENSE).

Copyright (c) 2026 Kevinjiangnan
