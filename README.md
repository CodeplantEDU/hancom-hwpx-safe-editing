# Hancom HWPX Safe Editing

Windows에서 한글(HWPX) 문서를 직접 만들고, 수정하고, 실제 한글 프로그램에서 열리는지 확인하는 Codex 스킬입니다.

이 저장소에는 서로 다른 환경을 위한 두 개의 HWPX 스킬과 자체 작성한 Python 실행 도구가 들어 있습니다. 별도 HWPX 템플릿이나 외부 편집 코드를 포함하지 않습니다.

## 포함된 스킬

| 스킬 | 환경 | 용도 |
|---|---|---|
| `hancom-hwpx-safe-editing` | Windows + 한컴오피스 | 한컴 자동화를 이용한 생성·치환·실제 열기 검사 |
| [`hwpx-xml-safe-editing`](skills/hwpx-xml-safe-editing/SKILL.md) | Python 3.10+, 한컴 불필요 | HWPX 구조 검사·텍스트 추출·보수적인 XML 텍스트 치환 |

XML 스킬은 기존 외부 `hwpxskill` 코드를 복사하지 않고 표준 라이브러리로 독립 구현했습니다. 저작권과 출처 범위는 [`NOTICE.md`](NOTICE.md)와 [`references/attribution.md`](references/attribution.md)를 확인하세요.

## 지원 기능

- 새 `.hwpx` 문서 생성
- 기존 `.hwpx` 문서의 정확한 문구 일괄 치환
- HWPX 본문 텍스트 추출
- ZIP·XML 구조 검증
- 한글 프로그램 실제 열기 검사

## 설치

### 필요한 환경

- Windows 10 또는 11
- 한컴오피스 한글 설치본
- Python 3.10 이상
- Codex

### Codex 스킬로 설치

```powershell
git clone https://github.com/CodeplantEDU/hancom-hwpx-safe-editing.git
Copy-Item -LiteralPath .\hancom-hwpx-safe-editing -Destination "$HOME\.codex\skills\hancom-hwpx-safe-editing" -Recurse
```

Codex에서 새 작업을 시작하면 `$hancom-hwpx-safe-editing`을 사용할 수 있습니다.

XML 전용 스킬을 설치하려면 하위 폴더만 별도로 복사합니다.

```powershell
Copy-Item -LiteralPath .\hancom-hwpx-safe-editing\skills\hwpx-xml-safe-editing `
  -Destination "$HOME\.codex\skills\hwpx-xml-safe-editing" -Recurse
```

설치 후 `$hwpx-xml-safe-editing`으로 호출할 수 있습니다.

### 도구 설치 확인

```powershell
cd .\hancom-hwpx-safe-editing
python .\scripts\hwpx_native.py --help
```

외부 Python 패키지는 필요하지 않습니다. 자체 도구는 Python 표준 라이브러리와 설치된 한글의 Windows 자동화만 사용합니다.

## Codex에서 한글 문서 만들기

### 새 문서 만들기

```text
$hancom-hwpx-safe-editing 한글로 생성형 AI 교육 4차시 강의기획안을 만들어줘.
대상은 중학생, 수업은 실습 중심으로 하고 HWPX 파일로 줘.
```

```text
$hancom-hwpx-safe-editing 한글로 학교 제출용 AI 교육 제안서를 만들어줘.
목차, 교육목표, 차시 구성, 준비물, 평가 방법을 포함해줘.
```

양식이 없으면 새 `.hwpx` 문서를 생성합니다. 기본 산출물은 한글에서 바로 열리는 HWPX이며, 바이너리 `.hwp`가 아닙니다.

### 기존 양식에 내용 채우기

```text
$hancom-hwpx-safe-editing 이 HWPX 양식에 AI 교육 기획안을 작성해줘.
표, 글꼴, 이미지, 페이지 수는 유지하고 새 파일로 저장해줘.
```

```text
$hancom-hwpx-safe-editing 이 한글 문서의 3차시만 생성형 AI 프로젝트 수업으로 바꿔줘.
원본은 건드리지 말고 실제 한글에서 열리는지 확인해줘.
```

## 명령줄 사용법

### 새 HWPX 만들기

여러 문단은 `body.txt`를 UTF-8로 저장해 준비합니다.

```text
생성형 AI의 원리와 활용을 학습합니다.

1차시: AI 이해
2차시: 프롬프트 실습
```

```powershell
python .\scripts\hwpx_native.py create `
  --output .\AI교육_강의기획안.hwpx `
  --title "생성형 AI 교육 강의기획안" `
  --body-file .\body.txt

python .\scripts\hwpx_native.py open-test --input .\AI교육_강의기획안.hwpx
```

### 기존 HWPX의 문구 바꾸기

`replacements.json`을 UTF-8 JSON 파일로 저장합니다.

```json
{
  "라즈베리파이 기초": "생성형 AI 기초",
  "라즈베리파이 소개": "생성형 AI 소개"
}
```

```powershell
python .\scripts\hwpx_native.py replace `
  --input .\원본양식.hwpx `
  --output .\AI교육_수정본.hwpx `
  --replacements .\replacements.json

python .\scripts\hwpx_native.py validate --input .\AI교육_수정본.hwpx
python .\scripts\hwpx_native.py open-test --input .\AI교육_수정본.hwpx
```

### 내용 읽기와 검증

```powershell
python .\scripts\hwpx_native.py extract --input .\문서.hwpx
python .\scripts\hwpx_native.py validate --input .\문서.hwpx
python .\scripts\hwpx_native.py open-test --input .\문서.hwpx
```

## 안전 기준

1. 원본 HWPX는 절대 덮어쓰지 않고 새 파일로 저장합니다.
2. 문구 치환은 한글 프로그램이 직접 수행하고 HWPX로 다시 저장합니다.
3. 문서 전달 전 `validate`와 `open-test`를 모두 실행합니다.
4. 복잡한 표·도형·이미지 양식은 치환 후 한글에서 육안으로 한 번 확인합니다.
5. 기본 산출물은 `.hwpx`입니다. 꼭 `.hwp`가 필요하면 한글에서 다른 이름으로 저장해 변환합니다.

## 공개·저작권 정책

이 저장소는 외부 프로젝트의 코드, 템플릿, 이미지, 예제 문서를 포함하지 않습니다. 외부 프로젝트에서 배운 것은 HWPX를 안전하게 다루는 **작업 방식**뿐이며, 해당 출처는 `references/attribution.md`에 기록합니다.

외부 의존성이나 자산을 추가하려면 다음을 모두 충족해야 합니다.

1. 정확한 라이선스와 적용 범위를 확인합니다.
2. 재배포·수정·상업적 사용 조건이 현재 저장소의 목적과 호환되는지 확인합니다.
3. 필요한 LICENSE, NOTICE, 저작권 문구, 소스 URL과 버전을 함께 기록합니다.
4. 라이선스를 확인할 수 없으면 코드·템플릿·자산을 포함하지 않습니다.
5. 사용자가 제공한 문서와 기관 자료는 기본적으로 공개 저장소에 올리지 않습니다.

## 라이선스

이 저장소의 자체 작성 파일은 [MIT License](LICENSE)로 배포합니다.

자체 구현 파일과 제3자 참고 범위는 [저작권 및 출처 고지](NOTICE.md)에 구분해 기록합니다.

## 출처

참고한 프로젝트와 포함 범위는 [attribution 정책](references/attribution.md)을 확인하세요.
