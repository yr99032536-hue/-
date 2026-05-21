---
name: paper-translate
description: 논문 PDF를 번역하고, 결과 마크다운을 1. 논문/trn에 만든다. 완료 후 원본 PDF와 소스 노트는 자동 삭제된다.
---

# Paper Translate

학술 논문 PDF를 한국어 Obsidian 노트로 재구성한다. 이 플러그인은 Obsidian 볼트 안의 `1. 논문` 작업 폴더를 기준으로 동작한다.

## 기본 폴더 구조

```text
1. 논문/
  pdf/
  trn/
```

- `1. 논문/pdf`: 번역 대기 PDF 입력 폴더
- `1. 논문/trn`: 번역 마크다운 출력 폴더

필요하면 `scripts/setup_workspace.py` 로 폴더를 생성한다.

## 설치 규칙

플러그인 설치 또는 초기 준비 요청을 받으면 아래 명령을 사용한다. Windows, Linux, macOS 모두 동일하다.

```bash
python plugins/paper-translate/scripts/install.py
```

볼트 경로가 자동 감지되지 않으면 명시적으로 지정한다.

```bash
python plugins/paper-translate/scripts/install.py --vault "<vault>"
```

가상환경 경로를 바꾸고 싶으면 `PAPER_TRANSLATE_VENV=/custom/path` 환경변수를 사용할 수 있다.

이 설치 스크립트는 로컬 가상환경 생성, Python 의존성 설치, Java 확인, 레거시 `thesis/` 마이그레이션, `논문` 폴더 생성을 처리한다.

## 언제 사용하나

- 사용자가 `/trans`를 입력했을 때
- 사용자가 `논문` 폴더 안의 논문들을 번역하라고 요청했을 때

## `/trans` 처리 규칙

`/trans` 요청을 받으면 아래 순서를 따른다.

1. 볼트 루트에 `1. 논문/pdf`, `1. 논문/trn`이 없으면 생성한다.
2. `1. 논문/pdf` 안의 PDF 파일 목록을 확인한다.
3. PDF가 여러 개면 전부 순서대로 처리한다.
4. 각 PDF마다:
   - `python plugins/paper-translate/scripts/trans.py prepare --vault "<vault>" --pdf "<pdf>"` 로 추출한다
   - 생성된 manifest를 읽는다
   - manifest의 `sections` 배열에서 섹션 목록을 확인한다
   - manifest의 `title` 필드에서 논문 제목을 확인한다
   - **섹션별 번역**: source 노트에서 각 섹션을 순서대로 읽고 번역하여 `1. 논문/trn/{논문 제목}.md`에 append 한다
   - 번역이 중간에 실패하면, 이미 번역된 섹션은 건너뛰고 다음 섹션부터 이어서 번역한다
   - 전체 섹션 번역이 완료되면 `python plugins/paper-translate/scripts/trans.py finish --vault "<vault>" --manifest "<manifest>"` 로 원본 PDF와 소스 노트를 삭제한다
   - **위키링크 삽입**: 번역 완료 후 `python plugins/paper-translate/scripts/link_terms.py --note "1. 논문/trn/{논문 제목}.md" --dict "1. 논문/논문 개념 사전.md" --vault "<vault>"` 로 개념 사전 용어에 위키링크를 자동 삽입한다

## 전제 조건

- `java -version` 이 정상 동작해야 한다
- `pip show opendataloader-pdf` 로 패키지가 설치되어 있어야 한다
- GUI가 없는 환경에서는 `JAVA_TOOL_OPTIONS='-Djava.awt.headless=true'` 를 붙여 추출한다

## 번역 규칙

- 논문 제목도 번역하고, 원어는 괄호로 병기한다. 예: `3D 정보 추출 (3D Information Extraction)`
- 섹션 제목과 소제목도 번역 후 영어 원문을 병기한다. 예: `## III. 방법 (Methods)`, `### A. 3D 정보 추출 (3D Information Extraction)`
- 중요 전문 용어는 처음 등장할 때 괄호로 원어를 병기한다. 예: `합성곱(Convolution)`, `주의(Attention)`
- 수식과 참고문헌은 원문 유지
- 수식은 항상 `$$ ... $$` 블록 수식으로 작성한다
- 알고리즘과 의사코드는 fenced code block으로 쓰지 말고, 일반 마크다운 문단/번호 목록 형식으로 작성한다
- 복합 그림은 개별 조각 대신 통합 crop 사용

## 개념 사전 연결 규칙

번역 전에 반드시 `1. 논문/논문 개념 사전.md`를 읽는다:

- 번역 중에는 용어 파악만 하고 위키링크 삽입은 하지 않는다
- 번역 완료 후 `link_terms.py` 스크립트로 개념 사전 용어에 위키링크를 자동 삽입한다
- 개념 사전에 **없는 용어** 중 논문의 핵심 개념이면, 번역 완료 후 `1. 논문/논문 개념 사전.md`에 항목을 추가한다
  - 추가 형식: `## N. 용어 (English)`, 항목 사이 `---` 구분
  - 번역본에도 위키링크를 건다

## 이미지 가로 배치 규칙

논문에서 여러 이미지가 한 행에 가로로 배치되는 경우(예: (a), (b), (c), (d) 라벨이 있는 서브피겨), Obsidian에서 세로로 나열되지 않도록 **마크다운 테이블**을 사용하여 가로로 배치한다.

**감지 규칙:**
- `prepare` 단계에서 PDF 추출 JSON의 `bounding box` 와 `page number` 를 사용해 같은 페이지의 같은 가로 행(subfigure row)에 있는 이미지들을 자동 감지한다.
- source 노트에서 연속된 이미지(`![image N](...)`)가 있고, bbox 기준으로 같은 행으로 판정되면 마크다운 테이블로 변환한다.
- 이미지 아래에 `(a) ... (b) ...` 형태의 라벨이 있으면 각 라벨이 해당 이미지의 캡션이다.
- `(a) ... (b) ...` 라벨의 개수가 같은 행의 이미지 개수와 일치하면 각 이미지의 캡션으로 매핑한다.

**출력 형식:**
2개 이미지:
```markdown
| ![image 5](...) | ![image 6](...) |
|:---:|:---:|
| (a) 오버헤드 카메라 | (b) 테이블 카메라 |
```

3개 이미지:
```markdown
| ![image 41](...) | ![image 42](...) | ![image 43](...) |
|:---:|:---:|:---:|
| (a) 실제 RGB | (b) TRELLIS | (c) 정답 YCB |
```

4개 이미지:
```markdown
| ![image 17](...) | ![image 18](...) | ![image 19](...) | ![image 20](...) |
|:---:|:---:|:---:|:---:|
| (a) 실제 RGB | (b) 렌더링 RGB | (c) 학습 메시 | (d) 정답 YCB |
```

여러 행의 그리드(예: 4열 × 6행)는 bbox 기준으로 각 행을 별도 테이블로 작성하고, 그림 캡션은 마지막 테이블 아래에 배치한다.

**예외:** 단일 이미지는 테이블 없이 일반 마크다운 이미지로 출력한다.

## 복합 그림 처리

같은 페이지에서 작은 `image` 요소가 여러 개 격자 형태로 밀집해 있으면 복합 그림 후보로 본다. 이 경우 `scripts/composite_figure_crop.py` 로:

- 이미지 묶음의 bounding box를 합치고
- 상단/좌측 라벨 텍스트를 포함하도록 영역을 넓히고
- PDF에서 통째로 crop한 PNG를 만든다

노트에는 개별 이미지 여러 장 대신 이 통합 이미지 한 장만 넣는다.

## 참고 스크립트

설치 및 환경 준비:

```bash
python plugins/paper-translate/scripts/install.py \
  --vault "/path/to/Obsidian Vault"
```

환경 점검:

```bash
python3 plugins/paper-translate/scripts/check_environment.py \
  --vault "/path/to/Obsidian Vault"
```

PDF 파싱 준비:

```bash
python3 plugins/paper-translate/scripts/trans.py prepare \
  --vault "/path/to/Obsidian Vault"
```

완료 PDF 정리:

```bash
python3 plugins/paper-translate/scripts/trans.py finish \
  --vault "/path/to/Obsidian Vault" \
  --manifest "/path/to/Obsidian Vault/1. 논문/trn/.paper-translate/paper.json"
```

복합 그림 crop:

```bash
python3 plugins/paper-translate/scripts/composite_figure_crop.py \
  --pdf "/path/to/paper.pdf" \
  --json "/tmp/paper-123/paper.json" \
  --out-dir "/path/to/vault/_attachments/paper/composite"
```
