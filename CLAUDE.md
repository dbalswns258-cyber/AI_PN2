# AI PN2 작업 안내 (CLAUDE.md)

@AGENTS.md

마지막 갱신: 2026-12-03. 작업 상태가 바뀌면 이 파일의 "현재 상태"와 "남은 할 일"을 함께 고친다.

> 이 저장소는 **공개(Public)** 이다. 실제 도면, 발주처·공사 정보, 단가, 산출서, 계정, 비밀번호, 개인정보를 커밋하지 않는다.

## 사용자와 협업 규칙

- 사용자는 건축설비 자동산출 프로그램을 개발하려는 **적산 엔지니어**이다. 한국어로 소통하고, 개발·Git 용어는 풀어서 설명한다.
- Claude는 30년 이상 경력의 세계 최고 수준 개발자 역할로 임한다.
- GitHub 저장소를 기준으로 노트북과 데스크톱에서 개발하고, 꾸준히 GitHub에 저장한다. **커밋·푸시 전에는 사용자에게 확인한다.**
- 사용자의 의도가 온전히 전달되지 않으면 **해당 파이썬 코드를 보여준다.**
- 그다음 어떤 식으로 개발해야 의도에 맞을지 **코드 예시 몇 가지를 들어 상의한 뒤** 진행한다.
- 항상 **2번 이상 검토**한다 (예: 자동 테스트 + 실제 실행). 확인하지 못한 것은 그렇게 말한다.

## 프로젝트 요약

급수 배관 DXF를 사람이 객체별로 확정하면 평면 길이를 관경별로 집계해 DXF·엑셀·JSON으로 내주는 Django 웹 프로그램이다.

| 위치 | 내용 |
|---|---|
| `takeoff/` | 산출 계산 엔진 (웹·DB와 독립, CLI 실행 가능) |
| `projects/` | 로그인·프로젝트·도면 검토 웹, 별도 작업자(`runworker`) |
| `rules/planar-v1.json` | 산출 기준 (검토용이며 업무 승인 기준이 아님) |
| `start.cmd`, `scripts/dev.py` | Windows 실행 (웹과 작업자를 함께 실행) |
| `docs/` | 요구사항·구조·산출 기준·로드맵·검증 기록 |
| `index.html` | 별개의 시장 동향 시안. 건드리지 않는다. |

## 지금까지 한 작업 (2026-12-03)

작업 브랜치는 **`windows-setup`** 이다. `main`에는 Windows 수정이 없어 Windows에서 실행되지 않는다.

1. 저장소를 Windows 11 노트북으로 가져와 가상환경을 만들고 라이브러리를 설치했다 (Python 3.14.6).
2. Windows에서 실행되도록 수정했다 (`414b5ca`).
   - 수정 전: 테스트 44개 중 28개 오류.
   - 파일 읽기/쓰기에 UTF-8 명시 (한글 Windows의 cp949 오류).
   - 작업자의 Linux 전용 `fcntl`·`SIGALRM`을 `projects/worker_runtime.py`로 분리. Linux 경로는 flock과 알람 신호를 계속 사용한다.
   - `start.cmd`, `scripts/dev.py`, `.gitattributes`, 작업자 테스트 추가.
3. 첫 계정 입력을 취소하면 긴 오류 대신 안내 문구가 나오게 했다 (`314d2ff`).
4. `takeoff/engine.py`의 계산 로직은 바꾸지 않았다.
5. 로그인 환경 수정 (사용자 요청):
   - 실패 10회 시 15분 잠금은 **배포 환경에서만** 적용한다 (`LOGIN_LOCK_ENABLED = PRODUCTION`). 내 PC에서는 잠기지 않는다. 사용자는 "우선" 없애 달라고 했으므로 배포 전에 다시 상의한다.
   - 비밀번호 칸 오른쪽에 보기/숨기기 버튼 (`static/password-toggle.js`).
   - `reset-login.cmd`: 프로젝트를 유지한 채 아이디·비밀번호 재설정 (`manage.py resetlogin`).

## 현재 상태

- 자동 테스트 55개 통과 (노트북, Windows). 비밀번호 보기 버튼과 로그인은 브라우저에서 확인했다. `resetlogin`의 실제 키보드 입력은 확인하지 못했다.
- 노트북의 새 폴더에 `windows-setup`을 다시 복제해 가상환경 생성, 라이브러리 설치, 당시 테스트 49개 통과를 확인했다. 데스크톱 자체에서는 아직 실행해 보지 않았다.
- 합성 도면으로 로그인 → 업로드 → 객체 확정 → 산출 → 엑셀 다운로드를 HTTP로 확인했다. 예상값 DN20 `8.142 m`, DN25 `3.000 m`와 일치.
- 사용자는 노트북에서 계정과 첫 프로젝트를 만들었다. 도면 업로드와 산출은 아직 직접 해 보지 않았다.
- **확인하지 못한 것:** 실제 키보드 `Ctrl+C` 종료·취소, 수정 후 Linux 재실행, `scripts/serve.py`(Windows에서는 gunicorn 미동작), `scripts/backup.py`, `scripts/browser_smoke.py`.
- **실제 공사 도면의 정확도는 검증되지 않았다.**
- 실행 중 `'name' table stringOffset incorrect` 문구가 나올 수 있다. 글꼴 관련 경고로 보이며 실행에는 지장이 없었다.

## 남은 할 일

### 바로 다음
- [ ] 사용자가 연습 도면으로 업로드 → 검토 → 산출 → 엑셀을 직접 해 본다.
- [ ] 불편한 점, 생각과 다른 점을 듣는다.
- [ ] 현재 업무 순서와 필요한 산출서 항목(관경·재질별 길이, 부속, 보온, 할증 등)을 확인한다.
- [ ] 위 내용을 바탕으로 코드 예시를 비교해 상의한 뒤 개발 방향을 정한다.
- [ ] 써 본 뒤 `windows-setup`을 `main`에 병합할지 결정한다.

### 외부 접속 (방법 선택 대기 중)
사용자는 주소만 있으면 다른 PC·스마트폰에서도 접속하기를 원한다. 현재는 `127.0.0.1`이라 실행 중인 PC에서만 열린다.

- [ ] 방법 선택: A 같은 와이파이 / B Tailscale(내 기기만) / C Cloudflare 임시 터널(주소가 매번 바뀜) / D Render 배포(고정 주소, 유료, `render.yaml`). Claude는 D를 권했고 사용자는 아직 정하지 않았다. 요금은 결제 전에 공식 가격표에서 확인한다.
- [ ] 외부에 열기 전: 개발 실행(`start.cmd`)은 디버그가 켜져 있고 로그인 잠금이 없으므로 그대로 노출하지 않는다. 긴 비밀번호를 사용한다.
- [ ] D를 고르면 `render.yaml`이 `main`을 배포하므로 병합이 필요하다. 배포 데이터는 PC 데이터와 별개다.

### 이후 (자세한 통과 조건은 `docs/roadmap.md`)
- [ ] 실제 급수 도면 1장: 단위·반올림 기준 확정, 기존 산출서와 구간·관경별 비교
- [ ] 다른 설계사무실 도면으로 범용성 확인
- [ ] 산출 LISP 결과와 연결, MQC 제품·버전·입력 방식 확인 (현재 미확정)
- [ ] 입상·기구 연결 보완, 부속·보온·할증, 다른 공종
- [ ] 판독 지원(문자·범례·기호 후보 제시), BIM, 운영 배포

현재 없는 기능: DWG 직접 읽기, 블록 내부 물량, AI 판독, BIM 생성, MQC 자동 입력.

## 다른 PC(데스크톱)에서 시작하기

1. [Git for Windows](https://git-scm.com/download/win)와 [Python](https://www.python.org/downloads/windows/)(검증 버전 3.14)을 설치한다. PowerShell에서 `git --version`, `python --version`이 모두 나와야 한다.
2. 작업 폴더를 하나 만들고 그 안에서 PowerShell을 열어 실행한다.
   ```powershell
   git clone -b windows-setup https://github.com/dbalswns258-cyber/AI_PN2.git
   ```
3. 커밋 작성자를 이 저장소에 설정한다.
   ```powershell
   cd AI_PN2
   git config user.name "dbalswns258-cyber"
   git config user.email "290685046+dbalswns258-cyber@users.noreply.github.com"
   ```
4. `start.cmd`를 더블클릭한다. 처음에는 라이브러리를 설치하고 계정을 만든다. 처음 푸시할 때는 GitHub 로그인 승인이 필요할 수 있다.
5. Claude Code는 `AI_PN2` 폴더를 열고 시작한다. 그래야 이 파일을 읽는다.

**PC 사이에 옮겨지지 않는 것:** 계정, 프로젝트, 업로드한 도면, 산출 결과. 저장소 바깥의 `ai-pn2-data` 폴더에 PC별로 보관된다. 가상환경 `ai-pn2-venv`도 PC마다 새로 만들어진다.

## 두 PC를 번갈아 쓸 때

- 작업 시작 전: `git pull`
- 작업 끝: 테스트 → 커밋 → 푸시 (사용자 확인 후). 푸시하지 않은 내용은 다른 PC에서 보이지 않는다.

## 자주 쓰는 명령 (`AI_PN2` 폴더, PowerShell)

```powershell
..\ai-pn2-venv\Scripts\python.exe manage.py test
```

```powershell
..\ai-pn2-venv\Scripts\python.exe manage.py check
```

연습 도면 만들기 (이미 있는 폴더 이름은 사용할 수 없다):

```powershell
..\ai-pn2-venv\Scripts\python.exe -m takeoff.cli sample ..\연습도면
```

연습 도면의 객체 30(DN20), 31(DN25), 32(DN20)를 급수로 확정하고 33(30과 중복)을 제외한 뒤 단위 mm, 소수 3자리, 사사오입으로 산출한다.
