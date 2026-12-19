#!/usr/bin/env python3
"""
collaborative-de-ai-rewriting — Zero-dependency fidelity & .docx safety inspector.
协作式去 AI 改写 — 零依赖硬事实保真与 .docx 非正文节点安全巡检脚本。

Usage / 用法:
  python3 verify_fidelity.py <original.txt> <revised.txt>
  python3 verify_fidelity.py --inspect-docx <document.docx>
"""

import argparse
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Dict, List, Set, Tuple
import xml.etree.ElementTree as ET


# Standards, e.g., GB/T 1040-2006, ISO 9001:2015, ASTM D638, IEEE 802.11
STANDARD_RE = re.compile(
    r"\b(?:GB/T|GB|HG/T|FZ/T|JT/T|ISO|IEC|ASTM|IEEE|ANSI|EN|DIN|JIS)\s*[A-Z0-9][A-Z0-9.\-:/]*",
    re.IGNORECASE,
)

# Model/product codes with letters+digits+hyphens (excluding standards caught separately)
MODEL_RE = re.compile(r"\b[A-Za-z]+-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b|\b[A-Za-z]{1,4}\d{2,}[A-Za-z0-9]*\b")

# Numbers with optional sign/± and common scientific/engineering units
NUM_UNIT_RE = re.compile(
    r"(?:±\s*)?\d+(?:\.\d+)?\s*(?:%|℃|°C|K|MPa|kPa|Pa|GPa|mm|cm|nm|μm|um|km|m|mg|kg|g|mL|L|ms|s|min|h|Hz|kHz|MHz|GHz|dB|rpm|V|mV|A|mA|W|kW|J|kJ|eV|mol|个|条|项|年|月|日|倍|次)?"
)

# Common AI-prone expressions (informational counts only, NOT hard failures)
INFO_PHRASES = [
    "值得注意的是",
    "总而言之",
    "显而易见",
    "毫无疑问",
    "综上所述",
    "赋能",
    "抓手",
    "不是",
    "而是",
    "不仅",
    "随着",
    "与此同时",
    "予以",
    "开展",
    "实施",
]

# Non-body XML markers to inspect inside .docx packages
DOCX_PROTECTED_TAGS = [
    "w:drawing",
    "w:pict",
    "v:imagedata",
    "m:oMathPara",
    "m:oMath",
]


def _normalize_token(tok: str) -> str:
    return re.sub(r"\s+", "", tok).strip()


def extract_hard_facts(text: str) -> Dict[str, Counter]:
    standards = Counter(_normalize_token(m.group(0)) for m in STANDARD_RE.finditer(text))
    # Remove matched standard spans before scanning models & numbers to reduce noise
    scrubbed = STANDARD_RE.sub(" ", text)

    models = Counter()
    for m in MODEL_RE.finditer(scrubbed):
        tok = _normalize_token(m.group(0))
        if tok.upper() in {"UTF-8", "GB-T"}:
            continue
        models[tok] += 1

    numbers_units = Counter()
    for m in NUM_UNIT_RE.finditer(scrubbed):
        tok = _normalize_token(m.group(0))
        if tok:
            numbers_units[tok] += 1

    return {
        "standards": standards,
        "models": models,
        "numbers_units": numbers_units,
    }


def count_em_dashes(text: str) -> int:
    """Count Chinese '——' cleanly as 1 em-dash unit, plus any standalone '—'."""
    double_count = text.count("——")
    remainder = text.replace("——", "")
    single_count = remainder.count("—")
    return double_count + single_count


def count_informational_metrics(text: str) -> Dict[str, object]:
    em_dashes = count_em_dashes(text)
    semicolons = text.count("；") + text.count(";")
    phrase_counts = {p: text.count(p) for p in INFO_PHRASES if text.count(p) > 0}
    return {
        "char_count_no_ws": len(re.sub(r"\s+", "", text)),
        "em_dash_count": em_dashes,
        "semicolon_count": semicolons,
        "phrase_counts": phrase_counts,
    }


def compare_counters(orig: Counter, rev: Counter) -> Tuple[List[str], List[str]]:
    missing: List[str] = []
    added: List[str] = []
    all_keys: Set[str] = set(orig.keys()) | set(rev.keys())
    for k in sorted(all_keys):
        diff = rev.get(k, 0) - orig.get(k, 0)
        if diff < 0:
            missing.append(f"{k} (orig {orig[k]} -> rev {rev.get(k, 0)})")
        elif diff > 0:
            added.append(f"{k} (orig {orig.get(k, 0)} -> rev {rev[k]})")
    return missing, added


def run_text_comparison(orig_path: Path, rev_path: Path) -> int:
    orig_text = orig_path.read_text(encoding="utf-8")
    rev_text = rev_path.read_text(encoding="utf-8")

    orig_facts = extract_hard_facts(orig_text)
    rev_facts = extract_hard_facts(rev_text)

    orig_info = count_informational_metrics(orig_text)
    rev_info = count_informational_metrics(rev_text)

    print("=== Collaborative De-AI Fidelity Check / 协作式保真核查 ===")
    print(f"Original / 原文: {orig_path}")
    print(f"Revised  / 改写: {rev_path}")
    print()

    # 1. Hard-fact diff (standards, models, numbers/units)
    has_fact_diff = False
    label_map = {
        "standards": "Standards / 标准号",
        "models": "Models / 型号",
        "numbers_units": "Numbers & Units / 数字与单位",
    }
    print("[1] Hard-Fact Diff / 硬事实核对")
    for key in ("standards", "models", "numbers_units"):
        missing, added = compare_counters(orig_facts[key], rev_facts[key])
        if not missing and not added:
            print(f"  - {label_map[key]}: OK (exact match / 完全一致)")
        else:
            has_fact_diff = True
            print(f"  - {label_map[key]}: DIFF DETECTED / 发现差异")
            for item in missing:
                print(f"      MISSING / 缺失: {item}")
            for item in added:
                print(f"      ADDED   / 新增: {item}")
    print()

    # 2. Length drift warning (with short-text caveat)
    orig_len = int(orig_info["char_count_no_ws"])
    rev_len = int(rev_info["char_count_no_ws"])
    drift_pct = ((rev_len - orig_len) / orig_len * 100.0) if orig_len > 0 else 0.0
    print("[2] Length Drift / 篇幅变化提示")
    print(f"  - Non-whitespace chars / 去空白字符数: {orig_len} -> {rev_len} ({drift_pct:+.1f}%)")
    if orig_len < 300:
        print("  - Short-text caveat / 短文本提示: Source < 300 chars; percentage drift naturally fluctuates more on short passages.")
        print("    (原文不足 300 字，短文本删除少量套话即可引起较大比例波动，属正常现象。)")
    if abs(drift_pct) >= 20.0:
        print("  - WARNING / 提示: Length drift >= 20%. Double-check for accidental omission or filler.")
    print()

    # 3. Informational punctuation & phrase counts (NOT hard failures)
    print("[3] Informational Counts (Not Hard Failures) / 信息性计数（仅作参考，不判定失败）")
    print(f"  - Em-dash '——' units / 破折号处数: {orig_info['em_dash_count']} -> {rev_info['em_dash_count']} (note: '——' counted as 1 unit)")
    print(f"  - Semicolons / 分号数: {orig_info['semicolon_count']} -> {rev_info['semicolon_count']}")
    orig_phrases: Dict[str, int] = orig_info["phrase_counts"]  # type: ignore[assignment]
    rev_phrases: Dict[str, int] = rev_info["phrase_counts"]  # type: ignore[assignment]
    all_phrases = sorted(set(orig_phrases.keys()) | set(rev_phrases.keys()))
    if all_phrases:
        print("  - Notable phrase occurrences / 常见表达频次:")
        for p in all_phrases:
            print(f"      {p}: {orig_phrases.get(p, 0)} -> {rev_phrases.get(p, 0)}")
    else:
        print("  - Notable phrase occurrences / 常见表达频次: none / 无")
    print()

    if has_fact_diff:
        print("Result / 结论: Review hard-fact diffs above before finalizing. (请复核上述硬事实差异)")
        return 1
    print("Result / 结论: Hard facts match 100%. Informational counts are for editorial review only. (硬事实完全一致，信息性计数仅供审校参考)")
    return 0


def _local_tag(tag: str) -> str:
    return tag.split("}", 1)[1] if "}" in tag else tag


def _prefix_tag_counts(xml_bytes: bytes) -> Dict[str, int]:
    """Count protected XML nodes using namespace-independent local-name matching."""
    target_locals = {
        "w:drawing": "drawing",
        "w:pict": "pict",
        "v:imagedata": "imagedata",
        "m:oMathPara": "oMathPara",
        "m:oMath": "oMath",
        "w:rPr": "rPr",
    }
    counts = {k: 0 for k in target_locals}
    root = ET.fromstring(xml_bytes)
    for elem in root.iter():
        loc = _local_tag(elem.tag)
        for full_key, wanted_local in target_locals.items():
            if loc == wanted_local:
                counts[full_key] += 1
    return counts


def _extract_caption_like_texts(xml_bytes: bytes) -> List[str]:
    caption_re = re.compile(r"^(?:图|表|Figure|Fig\.|Table)\s*\d+", re.IGNORECASE)
    found: List[str] = []
    root = ET.fromstring(xml_bytes)
    for p in root.iter():
        if _local_tag(p.tag) != "p":
            continue
        texts = [t.text or "" for t in p.iter() if _local_tag(t.tag) == "t"]
        line = "".join(texts).strip()
        if line and caption_re.match(line):
            found.append(line)
    return found


def inspect_docx(docx_path: Path) -> int:
    if not docx_path.exists():
        print(f"ERROR / 错误: File not found: {docx_path}", file=sys.stderr)
        return 2
    if not zipfile.is_zipfile(docx_path):
        print(f"ERROR / 错误: Not a valid .docx zip archive: {docx_path}", file=sys.stderr)
        return 2

    print("=== .docx Protected Element Inspection / 非正文安全节点巡检 ===")
    print(f"File / 文件: {docx_path}")
    print()

    with zipfile.ZipFile(docx_path, "r") as zf:
        names = zf.namelist()
        header_files = sorted(n for n in names if re.match(r"^word/header\d*\.xml$", n))
        footer_files = sorted(n for n in names if re.match(r"^word/footer\d*\.xml$", n))
        doc_xml_name = "word/document.xml"

        if doc_xml_name not in names:
            print("ERROR / 错误: Missing word/document.xml", file=sys.stderr)
            return 2

        doc_bytes = zf.read(doc_xml_name)
        counts = _prefix_tag_counts(doc_bytes)
        captions = _extract_caption_like_texts(doc_bytes)

        print("[1] Protected Nodes in word/document.xml / 正文 XML 保护节点计数")
        for tag in DOCX_PROTECTED_TAGS:
            print(f"  - {tag}: {counts[tag]}")
        print(f"  - w:rPr (run-level formatting nodes / run 级格式节点): {counts['w:rPr']}")
        print()

        print(f"[2] Caption-like Paragraphs / 疑似图题表题 ({len(captions)})")
        if captions:
            for c in captions:
                print(f"  - {c}")
        else:
            print("  - (none detected / 未检测到)")
        print()

        print("[3] Headers & Footers / 页眉与页脚 XML")
        print(f"  - Headers / 页眉: {len(header_files)} ({', '.join(header_files) if header_files else 'none'})")
        print(f"  - Footers / 页脚: {len(footer_files)} ({', '.join(footer_files) if footer_files else 'none'})")
        print()

        print("Reminder / 提醒: Remember Plain-Text-First — iterate in plain text and back up before modifying any .docx.")
        print("(请坚持先纯文本迭代，确认终稿或获明令后再操作 Word，并在写入前做好备份。)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="verify_fidelity.py",
        description=(
            "Zero-dependency fidelity & .docx safety inspector for collaborative-de-ai-rewriting.\n"
            "协作式去 AI 改写：零依赖硬事实保真核对与 .docx 非正文保护节点巡检工具。"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples / 示例:\n"
            "  python3 scripts/verify_fidelity.py original.txt revised.txt\n"
            "  python3 scripts/verify_fidelity.py --inspect-docx draft.docx\n\n"
            "Note / 说明:\n"
            "  Hard-fact diffs (standards, models, numbers/units) return exit code 1 for manual review.\n"
            "  Punctuation (counting '——' as 1 unit) and phrase counts are informational only.\n"
            "  硬事实差异返回退出码 1 提示人工复核；标点（中文“——”按 1 处计）与词频仅作信息性参考。"
        ),
    )
    parser.add_argument(
        "original",
        nargs="?",
        help="Path to the original UTF-8 text file / 原文 UTF-8 文本路径",
    )
    parser.add_argument(
        "revised",
        nargs="?",
        help="Path to the revised UTF-8 text file / 改写稿 UTF-8 文本路径",
    )
    parser.add_argument(
        "--inspect-docx",
        dest="docx_path",
        help="Inspect protected non-body XML nodes in a .docx file / 巡检 .docx 文件中的非正文保护节点",
    )
    return parser


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.docx_path:
        return inspect_docx(Path(args.docx_path))

    if not args.original or not args.revised:
        parser.print_help()
        return 2

    orig_path = Path(args.original)
    rev_path = Path(args.revised)
    for p in (orig_path, rev_path):
        if not p.exists():
            print(f"ERROR / 错误: File not found: {p}", file=sys.stderr)
            return 2

    return run_text_comparison(orig_path, rev_path)


if __name__ == "__main__":
    raise SystemExit(main())
