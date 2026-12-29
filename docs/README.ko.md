<div align="center">

<img src="assets/logo.svg" width="120" alt="GitTimeline 로고">

# GitTimeline

**나의 프로젝트, 나의 발전 과정, 하나의 타임라인.**

자동으로 갱신되는 맞춤형 SVG 타임라인으로 GitHub 개발 기록을 시각화하세요.

[![Stars](https://img.shields.io/github/stars/gunmin20/git-timeline?style=flat-square&logo=github)](https://github.com/gunmin20/git-timeline/stargazers)
[![Release](https://img.shields.io/github/v/release/gunmin20/git-timeline?style=flat-square)](https://github.com/gunmin20/git-timeline/releases/latest)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](../LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](guide.md#run-locally)

[English](../README.md) · **한국어**

[![Get started](https://img.shields.io/badge/Get%20started-238636?style=for-the-badge)](https://gunmin20.github.io/git-timeline/)
<a href="guide.md"><img alt="Documentation" src="https://img.shields.io/badge/Documentation-30363D?style=for-the-badge"></a>
<a href="https://github.com/gunmin20/git-timeline/issues"><img alt="Report an issue" src="https://img.shields.io/badge/Report%20an%20issue-30363D?style=for-the-badge&logo=github"></a>

<br>

<img src="assets/timeline-dark.svg?v=15" alt="프로젝트 개발 기간과 릴리스 표시를 보여주는 GitTimeline 예시" width="820">

<sub>가상의 프로젝트 데이터를 사용한 SVG 타임라인 예시.</sub>

</div>

## GitTimeline이란?

GitHub 기여 그래프는 언제 기여했는지 보여줍니다. GitTimeline은 저장소 생성부터 마지막 푸시까지 각 프로젝트의 이력과 릴리스 시점을 보여줍니다. 활동 공백도 선택해 표시할 수 있습니다.

GitHub 프로필, 포트폴리오 웹사이트 및 프로젝트 문서에 사용할 수 있는 독립적인 SVG 이미지를 생성합니다. 외부 Python 패키지나 호스팅 이미지 서비스가 필요하지 않습니다.

## 주요 기능

| 기능 | 설명 |
| --- | --- |
| 프로젝트 타임라인 | 단일 연도, 다중 연도 또는 전체 기간의 프로젝트 이력을 표시합니다. |
| 릴리스 기록 | 공개된 릴리스 태그를 마름모 표시로 나타냅니다. |
| 활동 공백 | 기본 브랜치에서 관측된 커밋 사이의 공백을 강조합니다. |
| 사용자 설정 | 프로젝트 선택, 이름 변경, 날짜 재설정 및 다크·라이트 테마를 지원합니다. |
| 비공개 프로젝트 | 선택한 비공개 프로젝트를 공개용 별칭으로 표시할 수 있습니다. |
| 자동 갱신 | GitHub Actions를 통해 매일 SVG를 다시 생성합니다. |
| 웹 설정 도구 | Python을 설치하지 않고 미리보기를 확인하고 설정 파일을 내보낼 수 있습니다. |

## 테마

동일한 프로젝트 데이터를 다크 및 라이트 테마로 표시할 수 있습니다.

| 다크 테마 | 라이트 테마 |
| --- | --- |
| ![다크 테마](assets/timeline-dark.svg?v=15) | ![라이트 테마](assets/timeline-light.svg?v=15) |

## 타임라인 기간

GitTimeline v1.5.0에서는 **Period**에서 세 가지 표시 방식을 선택할 수 있습니다. **단일 연도(Annual)**는 기본적으로 현재 UTC 연도를 표시하며 원하는 연도를 지정할 수도 있습니다. **다중 연도(Multi-year)**는 시작 연도와 종료 연도를 모두 포함합니다. **전체 기간(All-time)**은 선택한 프로젝트의 날짜와 현재 UTC 연도를 모두 포함합니다.

![가상 프로젝트를 사용한 다중 연도 타임라인](assets/timeline-multi-year-dark.svg)

[라이트 테마 예시](assets/timeline-multi-year-light.svg) · [기간 설정 방법](guide.md#timeline-periods)

위 예시는 가상의 프로젝트를 사용합니다. 내보낸 워크플로는 `gunmin20/git-timeline@v1.5.0`을 사용하며 `config.json`에서 선택한 기간을 읽습니다. 기간과 연도를 지정하지 않은 기존 설정은 이전과 같이 현재 UTC 연도를 표시합니다.

## 활동 시각화

커밋 공백이 차트 시작일을 가로지르면 연결 삼각형에도 빗금이 표시됩니다. 다음 `config.json` 옵션의 기본값은 모두 `false`입니다. 웹 설정에서 **Load activity details**를 누르면 공개 저장소의 활동을 미리 볼 수 있습니다.

- `show_commit_density`로 주간 커밋 밀도를 켭니다. `density_style`은 `soft`(45~100%), `balanced`(기본, 30~100%), `strong`(15~100%) 중 선택합니다. 공개 저장소 기본 브랜치에서 표시 기간에 포함된 월요일~일요일(UTC)의 커밋 수를 1~5개, 6~15개, 16~30개, 31~50개, 51개 이상으로 나누고 농도를 부드럽게 연결합니다. 커밋이 없는 주는 최소 농도로 표시하며 빗금은 별도로 설정합니다. 비공개 커밋 내역은 조회하지 않습니다.
- `show_private_badge`를 켜면 표시 중인 비공개 프로젝트의 별칭 옆에 자물쇠가 생기고 범례에 Private이 추가됩니다. 기본값은 꺼짐입니다. 활성화하면 비공개 여부가 공개되며 이름은 별칭으로 유지됩니다.
- `show_archived`는 보관된 프로젝트 이름 옆에 상자 아이콘을 표시합니다.
- `highlight_major_releases`는 릴리스 마커가 켜져 있을 때 v2.0.0이나 2.0.0 같은 정식 메이저 릴리스를 큰 금색 마름모로 표시합니다.

## 웹 설정 도구

브라우저에서 타임라인의 디자인을 설정하고 결과를 미리 확인하세요.

[![웹 설정 도구 화면](assets/configurator-example.png)](https://gunmin20.github.io/git-timeline/)

## 적용 사례

[gunmin20의 GitHub 프로필](https://github.com/gunmin20)에 적용된 타임라인입니다.

[![GitHub 프로필 적용 화면](assets/profile.png)](https://github.com/gunmin20)

## 빠른 시작 — 로컬 설치 불필요

1. 아직 프로필 저장소가 없다면 자신의 GitHub 사용자 이름과 정확히 동일한 이름의 공개 저장소를 생성합니다 (예: `alice/alice`).
2. [GitTimeline 웹 설정 도구](https://gunmin20.github.io/git-timeline/)에 접속하여 개발자의 사용자 이름이 아닌 **자신의 GitHub 사용자 이름**을 입력합니다.
3. 저장소를 불러오고 표시할 프로젝트를 선택한 뒤 디자인을 설정합니다.
4. 설정 및 워크플로 파일을 내보내고 다음 경로에 맞게 프로필 저장소에 업로드합니다.

   ```text
   YOUR_USERNAME/
   ├── README.md
   ├── config.json
   └── .github/
       └── workflows/
           └── gittimeline.yml
   ```

5. 자신의 저장소에서 **Actions → Update GitTimeline → Run workflow**를 실행합니다. 워크플로가 완료되어 SVG가 생성될 때까지 기다립니다.
6. 웹 설정 도구에서 제공하는 Markdown을 프로필 README에 붙여 넣습니다.

이미지와 `<!-- gittimeline -->` 주석을 같은 줄에 유지하세요. 같은 저장소에서 실행되는 워크플로는 다음 실행부터 해당 링크를 최신 SVG가 담긴 커밋 주소로 갱신합니다. 별도 이미지 저장소를 사용하면 브랜치 주소가 유지됩니다.

이후 타임라인은 매일 자동으로 갱신됩니다. 공개 저장소를 사용하는 경우 이 저장소를 포크하거나 개인 액세스 토큰을 생성할 필요가 없습니다.

> 워크플로가 SVG를 커밋하지 못한다면 GitHub Actions가 활성화되어 있는지, 워크플로에 `contents: write` 권한이 있는지 확인하세요. SVG를 별도의 공개 저장소에 보관한다면 설정 및 워크플로 파일도 해당 저장소에 업로드하세요.

## 작동 원리

```text
GitHub API → GitTimeline (Python) → SVG → Profile README
                   ↑
          GitHub Actions / config.json
```

기본 연간 타임라인에는 비어 있지 않고 포크가 아닌 공개 저장소가 포함됩니다. 막대는 저장소의 존속 기간을 나타내며, 중단 없는 개발 활동을 의미하지 않습니다. 날짜 및 표시 규칙은 [타임라인 가이드](guide.md#how-the-timeline-works)를 참고하세요.

## 다른 사용 방법

**로컬 실행** (Python 3.10 이상):

```bash
git clone https://github.com/gunmin20/git-timeline.git
cd git-timeline
python timeline.py YOUR_USERNAME --output timeline.svg --releases
```

**GitHub Action:** [예제 워크플로](../examples/use-gittimeline.example.yml)와 함께 `gunmin20/git-timeline@v1.5.0`을 사용하세요.

## 문서

- [프로필 연동](guide.md#profile-integration)
- [설정 옵션](guide.md#configuration)
- [릴리스 표시 및 자동화](guide.md#release-markers-and-automation)
- [재사용 가능한 GitHub Action](guide.md#reusable-github-action)
- [선택한 비공개 프로젝트 및 보안](guide.md#selected-private-projects)
- [프로젝트 날짜 직접 설정](guide.md#manual-project-dates)
- [개발 및 테스트](guide.md#tests)

## 자주 묻는 질문 (FAQ)

**이 저장소를 포크해야 하나요?** 아니요. 웹 설정 도구에서 자신의 저장소에 사용할 파일을 내보낼 수 있습니다.

**개인 액세스 토큰이 필요한가요?** 일반적인 공개 저장소 워크플로에는 필요하지 않습니다. 선택한 비공개 프로젝트에는 추가 인증 정보가 필요합니다.

**타임라인이 자동으로 갱신되나요?** 네. 생성된 워크플로는 매일 실행되며 수동으로도 실행할 수 있습니다.

**비공개 프로젝트 정보가 공개되나요?** 공개 SVG에는 선택한 별칭과 날짜가 표시됩니다. 기밀 메타데이터를 공개하지 마세요. 기능을 활성화하기 전에 [비공개 프로젝트 가이드](guide.md#selected-private-projects)를 읽어 주세요.

## 기여

버그 제보, 기능 제안 및 Pull Request를 환영합니다. [GitHub Issues](https://github.com/gunmin20/git-timeline/issues)를 통해 의견을 공유하거나 [Pull Request](https://github.com/gunmin20/git-timeline/pulls)를 제출할 수 있습니다. 코드 변경 사항을 제출하기 전에 [테스트](guide.md#tests)를 실행해 주세요.

## 라이선스

GitTimeline은 [MIT 라이선스](../LICENSE)로 배포되는 무료 오픈소스 소프트웨어입니다.

다음과 같은 사용이 가능합니다.

- 개인 및 상업적 프로젝트에서 GitTimeline 사용
- 소프트웨어 복제, 수정 및 자신의 프로젝트에 통합
- 소프트웨어 복제본의 공개, 배포, 재라이선스 및 판매

소프트웨어의 모든 복제본 또는 상당 부분에는 원래의 저작권 및 라이선스 고지를 포함해야 합니다. 소프트웨어는 어떠한 보증도 없이 **있는 그대로** 제공되며, 저작자와 저작권자는 사용으로 인해 발생하는 청구, 손해 또는 기타 책임을 부담하지 않습니다.

Copyright © 2026 gunmin20.

법적으로 적용되는 조건은 [MIT 라이선스 전문](../LICENSE)을 참고하세요.
