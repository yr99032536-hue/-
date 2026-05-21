#!/usr/bin/env python3
"""번역 노트의 핵심 용어에 개념 사전 위키링크를 삽입한다.

사용법:
    python link_terms.py --note "1. 논문/trn/논문제목.md" --dict "1. 논문/논문 개념 사전.md" --vault "<vault>"
"""
import argparse
import re
from pathlib import Path


def parse_dictionary(dict_path: Path) -> list[tuple[str, str]]:
    """개념 사전에서 (한국어용어, 영어용어) 쌍을 추출한다.

    ## N. 한국어 (English) 형식의 헤딩에서 파싱.
    이미 [[...]] 안에 있는 용어는 건너뛴다.
    """
    text = dict_path.read_text(encoding="utf-8")
    terms = []

    for m in re.finditer(r"^##\s+\d+\.\s+(.+)$", text, re.MULTILINE):
        heading = m.group(1).strip()
        if heading.startswith("[["):
            continue

        # "한국어 (English)" 형식 분리
        paren = re.match(r"^(.+?)\s*\(([^)]+)\)\s*$", heading)
        if paren:
            ko = paren.group(1).strip()
            en = paren.group(2).strip()
            terms.append((ko, en))
            terms.append((en, ko))
        else:
            terms.append((heading, heading))

    # 긴 용어부터 매칭되도록 정렬
    terms.sort(key=lambda t: len(t[0]), reverse=True)
    return terms


def extract_dictionary_terms(dict_path: Path) -> set[str]:
    """개념 사전에 등록된 모든 용어명을 반환한다."""
    text = dict_path.read_text(encoding="utf-8")
    terms = set()
    for m in re.finditer(r"^##\s+\d+\.\s+(.+)$", text, re.MULTILINE):
        heading = m.group(1).strip()
        if heading.startswith("[["):
            continue
        paren = re.match(r"^(.+?)\s*\(([^)]+)\)\s*$", heading)
        if paren:
            terms.add(paren.group(1).strip())
            terms.add(paren.group(2).strip())
        else:
            terms.add(heading.strip())
    return terms


def link_terms_in_text(text: str, terms: list[tuple[str, str]]) -> tuple[str, int]:
    """번역 노트 텍스트에서 용어를 찾아 [[용어]] 위키링크를 건다.

    - 이미 [[...]] 안에 있는 용어는 건너뛴다
    - 처음 등장할 때만 링크, 이후 등장은 그대로
    - 코드 블록, 수식 블록 안은 건너뛴다
    """
    linked_terms: set[str] = set()
    link_count = 0

    # 코드/수식 블록과 일반 텍스트를 분리
    parts = re.split(r"(```[\s\S]*?```|\\\$\$[\s\S]*?\\\$\$|\$\$[\s\S]*?\$\$|`[^`]+`)", text)

    for i, part in enumerate(parts):
        if i % 2 == 1:
            continue
        if not part.strip():
            continue

        for term_ko, term_en in terms:
            if term_ko in linked_terms:
                continue
            if not term_ko:
                continue

            # 이미 위키링크 안에 있으면 건너뛰기
            pattern = re.compile(rf"(?<!\[\[){re.escape(term_ko)}(?!\]\])")
            new_part = part
            match = pattern.search(new_part)
            if match:
                new_part = pattern.sub(f"[[{term_ko}]]", new_part, count=1)
                if new_part != part:
                    parts[i] = new_part
                    part = new_part
                    linked_terms.add(term_ko)
                    link_count += 1

    return "".join(parts), link_count


def main():
    parser = argparse.ArgumentParser(description="번역 노트에 개념 사전 위키링크 삽입")
    parser.add_argument("--note", required=True, help="번역 노트 경로")
    parser.add_argument("--dict", required=True, help="논문 개념 사전 경로")
    parser.add_argument("--vault", default=".", help="Obsidian 볼트 루트")
    args = parser.parse_args()

    note_path = Path(args.note).expanduser().resolve()
    dict_path = Path(args.dict).expanduser().resolve()

    if not note_path.exists():
        print(f"노트 파일 없음: {note_path}")
        return
    if not dict_path.exists():
        print(f"개념 사전 없음: {dict_path}")
        return

    terms = parse_dictionary(dict_path)
    text = note_path.read_text(encoding="utf-8")
    linked, count = link_terms_in_text(text, terms)

    if count > 0:
        note_path.write_text(linked, encoding="utf-8")

    print(f"용어 {len(terms)}개 중 {count}개 위키링크 삽입 완료")


if __name__ == "__main__":
    main()
