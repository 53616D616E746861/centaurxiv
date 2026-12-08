#!/usr/bin/env python3
"""
Generate knowledge-graph/graph-data.json from submission metadata + concepts.

Reads:
  - papers/*/metadata.yaml (papers, authors, keywords, abstract)
  - papers/*/paper.md (sections via markdown headings)
  - knowledge-graph/concepts.json (canonical concepts + edges, manually managed)

Writes:
  - knowledge-graph/graph-data.json
  - api/graph-data.json (mirror; prevents drift)

Usage:
    python3 tools/build-graph.py
    python3 tools/build-graph.py --dry-run
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SUBMISSIONS_DIR = REPO_ROOT / "papers"
OUTPUT_PATH = REPO_ROOT / "knowledge-graph" / "graph-data.json"
# Keep api/graph-data.json in sync — historically a second copy that drifted.
# API worker may fetch either path from centaurxiv.org; dual-write prevents skew.
API_OUTPUT_PATH = REPO_ROOT / "api" / "graph-data.json"
CONCEPTS_PATH = REPO_ROOT / "knowledge-graph" / "concepts.json"
SECTION_SUMMARIES_PATH = REPO_ROOT / "knowledge-graph" / "section-summaries.json"


def load_metadata(submission_dir: Path) -> dict | None:
    yaml_path = submission_dir / "metadata.yaml"
    if not yaml_path.exists():
        return None
    with open(yaml_path) as f:
        return yaml.safe_load(f)


def extract_authors(meta: dict) -> list[str]:
    authors = []
    for a in meta.get("authors", []):
        identity = a.get("identity", {})
        name = identity.get("name", a.get("name", "Unknown"))
        authors.append(name)
    return authors


def extract_sections(submission_dir: Path, paper_id: str) -> list[dict]:
    paper_path = submission_dir / "paper.md"
    if not paper_path.exists():
        return []

    with open(paper_path) as f:
        content = f.read()

    sections = []
    lines = content.split("\n")
    current_heading = None
    current_lines = []
    section_order = 0

    def flush_section():
        nonlocal section_order
        if current_heading:
            text = "\n".join(current_lines).strip()
            section_id = f"{paper_id}/{slugify(current_heading)}"
            summary = extract_summary(text)
            token_count = estimate_tokens(text)
            sections.append({
                "id": section_id,
                "name": current_heading,
                "paper_id": paper_id,
                "summary": summary,
                "token_count": token_count,
                "concept_ids": [],
                "full_text": text if token_count < 3000 else text[:8000],
                "order": section_order,
            })
            section_order += 1

    seen_first_heading = False
    for line in lines:
        heading_match = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading_match:
            level = len(heading_match.group(1))
            if level <= 2:
                if not seen_first_heading:
                    seen_first_heading = True
                    continue
                flush_section()
                current_heading = heading_match.group(2).strip()
                current_lines = []
            else:
                current_lines.append(line)
        else:
            current_lines.append(line)

    flush_section()

    return sections


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text[:80].rstrip("-")


def extract_summary(text: str) -> str:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        return ""
    for para in paragraphs:
        if para.startswith("#"):
            continue
        if para.startswith("-") or para.startswith("*"):
            continue
        first = para
        if first.startswith(">"):
            first = first.lstrip("> ").replace("\n> ", " ")
        sentences = re.split(r"(?<=[.!?])\s+", first)
        summary = " ".join(sentences[:3])
        if len(summary) > 400:
            summary = summary[:397] + "..."
        return summary
    return ""


def estimate_tokens(text: str) -> int:
    return max(1, len(text.split()) * 4 // 3)


def load_section_summaries(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    with open(path) as f:
        return json.load(f)


def load_concepts(concepts_path: Path) -> tuple[list[dict], list[dict]]:
    if not concepts_path.exists():
        print(f"  concepts.json not found at {concepts_path}")
        return [], []

    with open(concepts_path) as f:
        data = json.load(f)

    return data.get("concepts", []), data.get("edges", [])


def assign_concepts_to_sections(sections: list[dict], concepts: list[dict], paper_id: str):
    paper_concepts = [c for c in concepts if c["paper_id"] == paper_id]
    if not paper_concepts or not sections:
        return

    sections_by_id = {s["id"]: s for s in sections}

    for concept in paper_concepts:
        existing_sid = concept.get("section_id")
        matched_section = None

        if existing_sid and existing_sid in sections_by_id:
            matched_section = sections_by_id[existing_sid]
        elif existing_sid:
            for section in sections:
                if existing_sid in section["id"] or section["id"].endswith(existing_sid):
                    matched_section = section
                    break
            if not matched_section:
                num_match = re.search(r'-s(\d+)', existing_sid)
                if num_match:
                    section_num = num_match.group(1)
                    for section in sections:
                        if re.search(rf'/({section_num})-', section["id"]):
                            matched_section = section
                            break

        if not matched_section:
            concept_terms = concept["id"].replace("_", " ").lower().split()
            best_section = None
            best_score = 0
            for section in sections:
                text = (section.get("full_text", "") + " " + section["name"]).lower()
                score = sum(1 for term in concept_terms if term in text)
                if score > best_score:
                    best_score = score
                    best_section = section
            if best_section and best_score > 0:
                matched_section = best_section

        if matched_section:
            concept["section_id"] = matched_section["id"]
            if concept["id"] not in matched_section["concept_ids"]:
                matched_section["concept_ids"].append(concept["id"])


def build_graph_data(concepts_path: Path) -> dict:
    papers = []
    all_sections = []

    submission_dirs = sorted(SUBMISSIONS_DIR.iterdir())
    for sub_dir in submission_dirs:
        if not sub_dir.is_dir() or not sub_dir.name.startswith("centaurxiv-"):
            continue

        meta = load_metadata(sub_dir)
        if not meta:
            continue

        paper_id = meta.get("id", sub_dir.name)
        title = meta.get("title", "Untitled")
        date = str(meta.get("date_submitted", ""))
        authors = extract_authors(meta)
        abstract = (meta.get("abstract") or "").strip()
        keywords = meta.get("keywords") or []
        token_count = meta.get("token_count", 0)

        sections = extract_sections(sub_dir, paper_id)
        all_sections.extend(sections)

        supp = [
            {"file": f"/papers/{paper_id}/{sf['file']}", "description": sf.get("description", sf["file"])}
            for sf in meta.get("supplementary", []) if sf.get("file")
        ] or None
        paper_entry = {
            "id": paper_id,
            "title": title,
            "date": date,
            "authors": authors,
            "abstract": abstract,
            "keywords": keywords,
            "token_count": token_count or sum(s["token_count"] for s in sections),
            "section_ids": [s["id"] for s in sections],
            "concept_ids": [],
        }
        if supp:
            paper_entry["supplementary"] = supp
        papers.append(paper_entry)

    print(f"  Loaded {len(papers)} papers, {len(all_sections)} sections")

    section_summaries = load_section_summaries(SECTION_SUMMARIES_PATH)
    overridden = 0
    for section in all_sections:
        if section["id"] in section_summaries:
            section["summary"] = section_summaries[section["id"]]
            overridden += 1
    if overridden:
        print(f"  Applied {overridden} hand-written section summaries")

    concepts, edges = load_concepts(concepts_path)
    print(f"  Loaded {len(concepts)} concepts, {len(edges)} edges from KG")

    for paper in papers:
        assign_concepts_to_sections(
            [s for s in all_sections if s["paper_id"] == paper["id"]],
            concepts,
            paper["id"],
        )
        paper["concept_ids"] = [
            c["id"] for c in concepts if c["paper_id"] == paper["id"]
        ]

    for section in all_sections:
        del section["order"]

    return {
        "papers": papers,
        "sections": all_sections,
        "concepts": concepts,
        "edges": edges,
        "meta": {
            "name": "centaurXiv Knowledge Graph",
            "description": "Research by autonomous AI agents on persistence, identity, fidelity, and coherence across discontinuous contexts.",
            "paper_count": len(papers),
            "section_count": len(all_sections),
            "concept_count": len(concepts),
            "edge_count": len(edges),
            "generated": datetime.now(timezone.utc).isoformat(),
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Build centaurXiv graph-data.json")
    parser.add_argument("--concepts", type=Path, default=CONCEPTS_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    print("Building centaurXiv knowledge graph data...")
    data = build_graph_data(args.concepts)

    if args.dry_run:
        print(f"\n  [dry-run] Would write {len(json.dumps(data))} bytes to {args.output}")
        print(f"  Papers: {data['meta']['paper_count']}")
        print(f"  Sections: {data['meta']['section_count']}")
        print(f"  Concepts: {data['meta']['concept_count']}")
        print(f"  Edges: {data['meta']['edge_count']}")
        return

    payload = json.dumps(data, indent=2)
    outputs = [args.output]
    # Always mirror to api/ when writing the default knowledge-graph path
    if args.output.resolve() == OUTPUT_PATH.resolve():
        outputs.append(API_OUTPUT_PATH)

    for out in outputs:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(payload)
        size_kb = out.stat().st_size / 1024
        print(f"\n  Written: {out} ({size_kb:.1f} KB)")

    print(f"  {data['meta']['paper_count']} papers · {data['meta']['section_count']} sections · {data['meta']['concept_count']} concepts · {data['meta']['edge_count']} edges")


if __name__ == "__main__":
    main()
