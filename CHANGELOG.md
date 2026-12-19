# Changelog / 更新日志

## v1.0.0 (2026-12-19)

### 中文
- 首次公开发布独立技能包 `collaborative-de-ai-rewriting`（零外部技能依赖）。
- 继承严谨书面语改写基础底线：100% 硬事实保真（数字、单位、型号、标准号、公式、限定词与开放式疑问）、非正文与 `.docx` XML 安全保护、语体忠实与反对虚构评分。
- 新增**先纯文本迭代 / Word 交付门禁**：无论源文件是否为 `.docx`，均默认以纯文本沟通迭代，仅在用户明确确认终稿或指令操作 Word 时读写 `.docx`。
- 软化硬黑名单为“场景匹配 + 频次滥用”两问筛查与**删除与回退测试（Deletion & Reversion Test）**；尊重真实三元并列与自然短句呼吸。
- 引入**脉络优先 + 三档协作门禁**：纯语言微调安静直改；逻辑跳跃或结构重排先给出独立诊断与 1–3 个带选项的短问题，绝不脑补；放手模式下对真实缺口仅在正文外极简提示。
- 新增中英双语说明文档（`README.md`、`README_EN.md`）、2 组机制演示示例（`examples/before_after.md`）与零依赖 Python 3 校验脚本（`scripts/verify_fidelity.py`）。

### English
- Initial standalone public release of `collaborative-de-ai-rewriting` (zero external skill dependencies).
- Inherits core formal-prose safety foundations: 100% hard-fact preservation (numbers, units, models, standards, formulas, qualifiers, claim strength, open questions), non-body & `.docx` XML protection, register fidelity, and zero gimmicky AI-score claims.
- Adds the **Plain-Text-First / Word Delivery Gate**: default strictly to plain text in chat across drafting and revision rounds even when the source is `.docx`, touching Word only after explicit user confirmation or command.
- Replaces rigid phrase blacklists with two context-aware checks (**scene fit** and **frequency abuse**) plus a **Deletion & Reversion Test**, preserving natural short sentences and genuine three-item parallels.
- Introduces **flow-first + three-tier collaborative gate**: quiet fixes for minor language polish; independent diagnosis + 1–3 option-backed questions for logic jumps/structural edits (never fabricating missing causes); hands-off mode with brief out-of-body gap flags when real gaps exist.
- Includes bilingual documentation (`README.md`, `README_EN.md`), 2 neutral mechanism-demo examples (`examples/before_after.md`), and zero-dependency Python 3 safety-net script (`scripts/verify_fidelity.py`).
