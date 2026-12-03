# AI PN2 작업 안내

@AGENTS.md

마지막 갱신: 2026-12-03. 상세 이력은 `작업일지.md`에 있다. 이 파일은 짧게 유지한다.

> **공개(Public) 저장소다.** 실제 도면, 공사·발주처 정보, 단가, 산출서, 계정, 비밀번호, 개인정보를 커밋하지 않는다.

## 협업 규칙
- 사용자는 건축설비 자동산출 프로그램을 만들려는 **적산 엔지니어**다. 한국어로, 개발·Git 용어는 풀어서 설명한다. Claude는 30년 이상 경력의 최고 수준 개발자 역할을 한다.
- 의도가 온전히 전달되지 않으면 **해당 파이썬 코드를 보여주고**, **코드 예시 몇 가지로 상의한 뒤** 진행한다.
- 항상 **2번 이상 검토**하고, 확인하지 못한 것은 그렇게 말한다.
- GitHub에 꾸준히 저장하되 **커밋·푸시 전에 확인받는다.**
- 하루 작업을 마칠 때 `작업일지.md`에 날짜별로 추가한다.

## 프로젝트
급수 배관 DXF를 사람이 객체별로 확정하면 평면 길이를 관경별로 집계해 DXF·엑셀·JSON으로 내주는 Django 웹 프로그램.
- `takeoff/` 산출 엔진, `projects/` 웹과 작업자, `rules/` 산출 기준(업무 승인 기준 아님)
- `docs/` 요구사항·구조·로드맵. `index.html`은 별개 시안이므로 건드리지 않는다.

## 현재 상태
- 작업 브랜치는 **`windows-setup`**. `main`은 Windows에서 실행되지 않는다.
- Windows 실행, 로그인, 합성 도면 산출 확인. 테스트 59개 통과.
- 사용자는 아직 도면을 올려 산출해 보지 않았다.
- 로그인 실패 잠금은 배포 환경에서만 작동한다 (`LOGIN_LOCK_ENABLED`). 임시 결정이므로 배포 전에 다시 상의한다.
- 미확인: 데스크톱 실행, `Ctrl+C`, Linux 재실행, `serve.py`·`backup.py`·`browser_smoke.py`, 실제 도면 정확도.

## 남은 할 일
- [ ] 연습 도면을 직접 써 보고 불편한 점, 현재 업무 순서, 필요한 산출서 항목을 듣는다 → 코드 예시로 상의 후 개발
- [ ] 외부 접속 방법 선택: A 같은 와이파이 / B Tailscale / C Cloudflare 임시 터널 / D Render(유료, 권장안). 미정
  - `start.cmd`(디버그 켜짐, 잠금 없음)를 그대로 외부에 노출하지 않는다.
  - `render.yaml`은 `main`을 배포한다. 배포 데이터는 PC 데이터와 별개다.
- [ ] `windows-setup`을 `main`에 병합할지 결정
- [ ] 이후 단계는 `docs/roadmap.md` (실제 도면 비교, MQC 연결, 부속·보온·할증 등)

## 실행 (Windows)
- `start.cmd`: 프로그램 실행, http://127.0.0.1:8000 (실행 중인 PC에서만 열림). 이미 켜져 있으면 브라우저만 연다. 노트북 바탕 화면에 바로 가기 `설비 산출 작업실`이 있다.
- `reset-login.cmd`: 아이디·비밀번호 재설정 (프로젝트 유지)
- 파이썬 코드나 화면 파일을 고치면 프로그램을 다시 켜야 한다.
- 데이터는 저장소 밖 `..\ai-pn2-data`에 PC별로 있고 Git으로 옮겨지지 않는다.

```powershell
..\ai-pn2-venv\Scripts\python.exe manage.py test
```

연습 도면 만들기 (새 폴더 이름 사용). 객체 30=DN20, 31=DN25, 32=DN20 확정, 33 제외, mm·3자리·사사오입 → DN20 8.142 m, DN25 3.000 m.

```powershell
..\ai-pn2-venv\Scripts\python.exe -m takeoff.cli sample ..\연습도면
```

## 다른 PC에서 시작
Git과 Python(검증 3.14)을 설치한 뒤:

```powershell
git clone -b windows-setup https://github.com/dbalswns258-cyber/AI_PN2.git
```

```powershell
cd AI_PN2
git config user.name "dbalswns258-cyber"
git config user.email "290685046+dbalswns258-cyber@users.noreply.github.com"
```

`start.cmd`를 실행하고, Claude Code는 `AI_PN2` 폴더를 연다. 이미 받은 PC는 작업 전에 `git pull`.
