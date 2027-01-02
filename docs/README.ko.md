<div align="center">

<img src="assets/logo.svg" width="120" alt="GitTimeline 로고">

# GitTimeline

**나의 프로젝트, 나의 발전 과정, 하나의 타임라인.**

프로젝트별 개발 기간과 주간 커밋 수, 릴리스 기록을 매일 갱신되는 SVG 한 장으로 GitHub 프로필에 표시하세요.

[![Stars](https://img.shields.io/github/stars/gunmin20/git-timeline?style=flat-square&logo=github)](https://github.com/gunmin20/git-timeline/stargazers)
[![Release](https://img.shields.io/github/v/release/gunmin20/git-timeline?style=flat-square)](https://github.com/gunmin20/git-timeline/releases/latest)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](../LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](guide.md#run-locally)

[English](../README.md) · **한국어**

[![Get started](https://img.shields.io/badge/Get%20started-238636?style=for-the-badge)](https://gunmin20.github.io/git-timeline/)
<a href="guide.md"><img alt="Documentation" src="https://img.shields.io/badge/Documentation-30363D?style=for-the-badge"></a>
<a href="https://github.com/gunmin20/git-timeline/issues"><img alt="Report an issue" src="https://img.shields.io/badge/Report%20an%20issue-30363D?style=for-the-badge&logo=github"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/timeline-dark.svg?v=15">
  <source media="(prefers-color-scheme: light)" srcset="assets/timeline-light.svg?v=15">
  <img src="assets/timeline-dark.svg?v=15" width="820" alt="Orbit Engine의 릴리스, 비공개 프로젝트, Pixel Atlas의 커밋 공백을 보여주는 타임라인">
</picture>

<sub>활동과 릴리스 표시 옵션을 켠 가상 프로젝트 예시입니다.</sub>

</div>

## 빠른 시작

공개 저장소만 표시한다면 브라우저에서 바로 설정할 수 있습니다. 저장소를 포크하거나 Python을 설치할 필요가 없고 개인 액세스 토큰도 필요하지 않습니다.

1. GitHub 사용자 이름과 같은 이름의 공개 프로필 저장소를 준비하세요. 사용자 이름이 `alice`라면 `alice/alice`입니다.
2. [웹 설정 도구](https://gunmin20.github.io/git-timeline/)에 사용자 이름을 입력하고 **Load public repositories**를 누르세요. 표시할 프로젝트와 기간, 테마를 선택하세요.
3. **Load activity details**를 누르면 공개 저장소의 릴리스와 커밋 활동을 미리 볼 수 있습니다. **Download workflow YAML**과 **Download config.json**으로 파일을 받고 **Copy profile Markdown**으로 이미지 한 줄을 복사하세요.
4. 프로필 저장소의 `main` 브랜치에 다음 세 파일을 커밋하세요.

   | 파일 | 저장할 내용 |
   | --- | --- |
   | `README.md` | 타임라인을 넣을 위치에 복사한 Markdown 한 줄을 붙여 넣으세요. 끝의 `<!-- gittimeline -->` 주석도 같은 줄에 유지하세요. |
   | `config.json` | 내려받은 설정 파일을 저장소 최상위에 두세요. |
   | `.github/workflows/gittimeline.yml` | 내려받은 워크플로 파일을 이 경로에 저장하세요. |

5. **Actions → Update GitTimeline → Run workflow**를 실행하세요. 완료되면 프로필에서 타임라인을 확인할 수 있습니다. 이후 매일 한국 시간 오후 12시 17분(03:17 UTC)에 자동 실행되도록 설정되어 있습니다.

비공개 프로젝트도 표시하려면 처음 실행하기 전에 [Actions 비밀값 두 개를 설정하세요](guide.md#selected-private-projects). 비공개 저장소 목록이 담긴 JSON은 공개 파일에 넣지 마세요.

## [v1.5.0](https://github.com/gunmin20/git-timeline/releases/tag/v1.5.0)으로 업그레이드하기

기존 설정은 유지하고 워크플로의 액션 버전을 `gunmin20/git-timeline@v1.5.0`으로 바꾸세요. 이미지 주소도 자동으로 갱신하려면 [예제 워크플로](../examples/use-gittimeline.example.yml)의 마지막 커밋 단계까지 반영하고 기존 이미지 줄을 웹 설정 도구에서 복사한 줄로 교체하세요. 직접 추가한 입력값과 비밀값 설정은 유지하세요.

**다음 버전을 미리 사용하려면** 기존 설정을 백업하고 [후보 버전 워크플로](guide.md#keep-earlier-projects)를 적용하세요. 기본 연간 차트는 전년도 활동과 직접 지정한 프로젝트를 유지합니다. 기존처럼 표시 기간에 해당하는 프로젝트만 보려면 `keep_past_projects`를 `false`로 설정하세요. 업그레이드 전에 [로컬에서 설정을 검사](guide.md#validate-a-configuration-locally-development-version)할 수 있습니다.

## 타임라인 읽는 법

기본 설정은 본인이 소유한 공개 저장소 중 포크와 빈 저장소를 제외하고 표시합니다. 막대는 저장소 생성일부터 마지막 푸시일까지 이어집니다. 단색 막대만으로는 커밋이 얼마나 자주 있었는지 알 수 없습니다.

| 표시 | 의미 |
| --- | --- |
| 왼쪽 삼각형 | 표시 기간 전에 시작한 프로젝트입니다. 집계된 커밋 공백이 시작일을 가로지르면 삼각형에도 빗금이 이어집니다. |
| 빗금 | 기본 브랜치에서 확인한 두 커밋 날짜의 간격이 기본 30일 이상인 구간입니다. `inactivity_days`로 기준을 바꿀 수 있습니다. |
| 파란색 농도 | 공개 저장소 기본 브랜치의 주간 커밋 수입니다. 월요일부터 일요일까지 UTC 기준으로 1~5개, 6~15개, 16~30개, 31~50개, 51개 이상을 구분합니다. 0개인 주는 가장 연하게 표시합니다. |
| 빈 마름모와 금색 마름모 | 메이저 릴리스 강조를 켜면 `v2.0.0` 같은 정식 메이저 버전은 금색으로, 나머지는 빈 마름모로 표시합니다. 날짜가 가까운 릴리스는 한 마커로 묶일 수 있습니다. |
| 이름 아래 버전 정보 | 메이저 릴리스 강조와 버전 표시를 함께 켜면 해당 기간의 최신 태그와 릴리스 수가 나타납니다. 얇은 지시선이 버전과 마커를 연결합니다. |
| 자물쇠와 상자 | 자물쇠는 비공개 저장소의 별칭, 상자는 보관된 프로젝트를 뜻합니다. 두 아이콘이 함께 표시될 수도 있습니다. |

맨 위 예시의 Orbit Engine은 릴리스가 4개인데 막대에 버전은 3개만 보입니다. 7월의 `v1.3.0`은 빈 마름모로만 표시됩니다. 최신 버전과 메이저 버전에만 이름을 붙이고 전체 릴리스 수는 프로젝트 이름 아래에 표시합니다.

## 활동 시각화

위 예시처럼 표시하려면 기존 `config.json`에 아래 옵션을 추가하세요. 프로젝트 선택과 기간 설정은 그대로 두세요. 네 가지 표시 옵션은 기본적으로 꺼져 있습니다.

```json
{
  "show_commit_density": true,
  "density_style": "balanced",
  "highlight_major_releases": true,
  "show_archived": true,
  "show_private_badge": true
}
```

`density_style`은 `soft`(45~100%), `balanced`(30~100%), `strong`(15~100%) 중 선택하세요. 빗금은 농도와 별도로 설정할 수 있습니다.

**비공개 프로젝트** — `show_private_badge`를 켜면 어떤 별칭이 비공개 저장소인지 공개됩니다. 자물쇠를 꺼도 선택한 프로젝트의 별칭과 날짜는 공개됩니다. 비공개 커밋과 릴리스 내역은 조회하지 않습니다.

## 타임라인 기간

> **개발 버전 기능** — v1.5.0에서는 `keep_past_projects` 설정이 적용되지 않습니다. 연도가 바뀌어도 프로젝트 이름을 유지하려면 [워크플로 버전과 설정을 함께 변경하세요](guide.md#keep-earlier-projects).

**Annual**은 기본적으로 현재 UTC 연도를 표시하며 특정 연도를 선택할 수도 있습니다. **Multi-year**는 시작 연도와 종료 연도를 모두 포함합니다. **All-time**은 선택한 프로젝트의 전체 기간과 현재 UTC 연도를 포함합니다.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/timeline-multi-year-light.svg">
  <img src="assets/timeline-multi-year-dark.svg" width="820" alt="2023년부터 2025년까지의 다중 연도 예시">
</picture>

[기간 설정 방법](guide.md#timeline-periods)

## 테마

동일한 프로젝트 데이터를 다크 및 라이트 테마로 표시할 수 있습니다.

| 다크 테마 | 라이트 테마 |
| --- | --- |
| ![다크 테마](assets/timeline-dark.svg?v=15) | ![라이트 테마](assets/timeline-light.svg?v=15) |

## 웹 설정 도구

브라우저에서 타임라인의 디자인을 설정하고 결과를 미리 확인하세요.

[![웹 설정 도구 화면](assets/configurator-example.png)](https://gunmin20.github.io/git-timeline/)

## 적용 사례

[gunmin20의 GitHub 프로필](https://github.com/gunmin20)에 적용된 타임라인입니다.

[![GitHub 프로필 적용 화면](assets/profile.png)](https://github.com/gunmin20)

## 로컬 실행

Python 3.10 이상에서 실행하세요. 렌더러는 표준 라이브러리만 사용합니다.

```bash
git clone --branch v1.5.0 https://github.com/gunmin20/git-timeline.git
cd git-timeline
python timeline.py YOUR_USERNAME --output timeline.svg --releases
```

## 문서

- [프로필 연동](guide.md#profile-integration)
- [설정 옵션](guide.md#configuration)
- [릴리스 표시 및 자동화](guide.md#release-markers-and-automation)
- [재사용 가능한 GitHub Action](guide.md#reusable-github-action)
- [선택한 비공개 프로젝트 및 보안](guide.md#selected-private-projects)
- [프로젝트 날짜 직접 설정](guide.md#manual-project-dates)
- [개발 및 테스트](guide.md#tests)

## 자주 묻는 질문 (FAQ)

**이전 이미지가 계속 보이나요?**

최근 Actions 실행 결과와 저장소의 `timeline.svg`를 확인하세요. 파일이 최신이라면 최상위 README의 이미지 줄에 `<!-- gittimeline -->` 주석이 남아 있는지 확인하세요. 워크플로는 해당 줄을 SVG가 저장된 커밋 주소로 갱신합니다. 주석이 없는 줄과 다른 저장소의 링크는 기존 브랜치 주소를 유지합니다.

**미리보기에 릴리스나 그라데이션이 빠졌나요?**

기간을 바꾼 뒤 **Load activity details**를 다시 누르세요. 비공개 프로젝트는 미리보기에 예시 날짜를 사용합니다. 공개 데이터 조회에는 GitHub API 요청 제한이 적용됩니다.

**워크플로가 이미지를 저장하지 못했나요?**

저장소에서 Actions가 활성화되어 있는지, 워크플로에 `contents: write` 권한이 있는지 확인하세요.

## 기여

[기여 가이드](../CONTRIBUTING.md)에서 로컬 테스트와 PR 작성 방법을 확인하세요. [버그 신고와 기능 제안](https://github.com/gunmin20/git-timeline/issues/new/choose)은 한국어로도 작성할 수 있습니다. 보안 문제는 [보안 정책](../SECURITY.md)에 따라 비공개로 제보해 주세요. 버전별 변경 사항은 [변경 기록](../CHANGELOG.md)에서 확인하세요.

## 라이선스

GitTimeline은 [MIT 라이선스](../LICENSE)로 배포되는 무료 오픈소스 소프트웨어입니다.

다음과 같은 사용이 가능합니다.

- 개인 및 상업적 프로젝트에서 GitTimeline 사용
- 소프트웨어 복제, 수정 및 자신의 프로젝트에 통합
- 소프트웨어 복제본의 공개, 배포, 재라이선스 및 판매

소프트웨어의 모든 복제본 또는 상당 부분에는 원래의 저작권 및 라이선스 고지를 포함해야 합니다. 소프트웨어는 어떠한 보증도 없이 **있는 그대로** 제공되며, 저작자와 저작권자는 사용으로 인해 발생하는 청구, 손해 또는 기타 책임을 부담하지 않습니다.

Copyright © 2026 gunmin20.

법적으로 적용되는 조건은 [MIT 라이선스 전문](../LICENSE)을 참고하세요.
