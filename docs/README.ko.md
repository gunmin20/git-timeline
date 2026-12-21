<div align="center">

<img src="assets/logo.svg" width="120" alt="GitTimeline 로고">

# GitTimeline

**프로젝트의 개발 기록을 하나의 타임라인으로.**

[English](../README.md) · **한국어**

[![시작하기](https://img.shields.io/badge/Get%20started-238636?style=for-the-badge)](https://gunmin20.github.io/git-timeline/)
[![MIT](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](../LICENSE)

<img src="../timeline.svg" width="820" alt="GitTimeline 타임라인 예시">

</div>

## 소개

GitTimeline은 GitHub 저장소의 개발 기간과 릴리스 기록을 SVG 이미지로 시각화하는 오픈소스 도구입니다. GitHub 프로필이나 포트폴리오에 적용할 수 있으며 GitHub Actions를 통해 자동 갱신할 수 있습니다.

## 주요 기능

- 연간 프로젝트 개발 기간 및 릴리스 표시
- 공개 저장소 선택 및 비공개 저장소 별칭 표시
- 기본 브랜치의 관측된 커밋 사이 활동 공백 표시
- 프로젝트 이름, 날짜 및 다크·라이트 테마 설정
- 웹 설정 도구와 자동 갱신

## 시작하기

1. 자신의 GitHub 사용자 이름과 동일한 공개 프로필 저장소를 준비합니다.
2. [웹 설정 도구](https://gunmin20.github.io/git-timeline/)에 접속하여 자신의 사용자 이름을 입력합니다.
3. 저장소를 불러오고 표시할 프로젝트와 디자인을 설정합니다.
4. 생성된 config.json은 저장소 최상위에, gittimeline.yml은 .github/workflows/에 저장하고 커밋합니다.
5. Actions → Update GitTimeline → Run workflow를 실행합니다.
6. 생성된 Markdown을 프로필 README.md에 붙여 넣습니다.

공개 저장소만 사용하는 경우 별도의 개인 액세스 토큰이나 포크는 필요하지 않습니다. 자동 갱신은 매일 실행됩니다.

## 참고 사항

타임라인 막대는 저장소의 생성일부터 마지막 push까지의 기간을 기본으로 표시하며, 지속적인 개발 활동을 의미하지는 않습니다. 비공개 저장소는 기본적으로 제외됩니다. 선택적으로 표시하면 별칭과 날짜가 공개 SVG에 포함되므로 민감한 정보를 등록하지 마세요.

## 상세 문서

[설정 및 개발자 가이드 (영어)](guide.md)에서 로컬 실행, 설정 옵션, 비공개 저장소 보안, GitHub Action 및 테스트 방법을 확인할 수 있습니다.

## 기여

[버그 제보 및 기능 제안](https://github.com/gunmin20/git-timeline/issues) · [Pull requests](https://github.com/gunmin20/git-timeline/pulls)

## 라이선스

[MIT License](../LICENSE) — 개인 및 상업적 사용, 수정, 재배포가 가능합니다. 소프트웨어의 복제본 또는 상당 부분에는 기존 저작권 및 라이선스 고지를 포함해야 합니다. 소프트웨어는 보증 없이 제공됩니다.

Copyright © 2026 gunmin20.
