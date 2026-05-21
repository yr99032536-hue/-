#!/usr/bin/env python3
import argparse
import json
import shutil
from pathlib import Path


WORKSPACE_NAME = "1. 논문"
LEGACY_WORKSPACE_NAME = "논문"
SUBDIRS = ("pdf", "trn")


def migrate_legacy_workspace(vault: Path):
    legacy = vault / LEGACY_WORKSPACE_NAME
    target = vault / WORKSPACE_NAME
    migrated = []

    if legacy.exists() and not target.exists():
        legacy.rename(target)
        return {"migrated": True, "from": str(legacy), "to": str(target), "items": ["entire_workspace"]}

    if legacy.exists() and target.exists():
        for name in SUBDIRS:
            source = legacy / name
            destination = target / name
            if source.exists() and not destination.exists():
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(source), str(destination))
                migrated.append(name)
        remaining = list(legacy.iterdir()) if legacy.exists() else []
        if legacy.exists() and not remaining:
            legacy.rmdir()
        return {"migrated": bool(migrated), "from": str(legacy), "to": str(target), "items": migrated}

    return {"migrated": False, "from": str(legacy), "to": str(target), "items": []}


def ensure_workspace(vault: Path):
    workspace = vault / WORKSPACE_NAME
    created = []
    for name in SUBDIRS:
        path = workspace / name
        if not path.exists():
            created.append(str(path))
        path.mkdir(parents=True, exist_ok=True)
    return workspace, created


DICT_TEMPLATE = """---
title: 논문 개념 사전
tags:
  - paper-translate/dictionary
---

# 논문 개념 사전

번역하면서 등장하는 핵심 개념을 정리하는 사전이다.
각 항목은 `## N. 용어 (English)` 형식으로 추가하고, 항목 사이는 `---`로 구분한다.

---

## 1. Flow Matching

확률 분포 사이의 변환을 학습하는 생성 모델 기법. Diffusion과 달리 ODE 기반으로 직접 경로를 학습한다.

---

## 2. VLA (Vision-Language-Action)

비전, 언어, 행동을 통합하는 로봇 정책 모델 아키텍처.
"""


def ensure_dictionary(workspace: Path):
    dict_path = workspace / "논문 개념 사전.md"
    if not dict_path.exists():
        dict_path.write_text(DICT_TEMPLATE, encoding="utf-8")
        return str(dict_path)
    return None


def main():
    parser = argparse.ArgumentParser(description="Create the paper translation workspace folders in an Obsidian vault.")
    parser.add_argument("--vault", required=True, help="Path to the Obsidian vault root")
    args = parser.parse_args()

    vault = Path(args.vault).expanduser().resolve()
    migration = migrate_legacy_workspace(vault)
    workspace, created = ensure_workspace(vault)
    dict_created = ensure_dictionary(workspace)

    payload = {
        "workspace": str(workspace),
        "created": created,
        "migration": migration,
    }
    if dict_created:
        payload["dictionary_created"] = dict_created
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
