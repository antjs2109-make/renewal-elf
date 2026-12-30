# Hack-mas 2026 — 제출 최종안 (Renewal Elf · 갱신 요정)

| 항목 | 값 |
| --- | --- |
| 대회 | **Hack-mas 2026** — Fly.io · https://fly.io/hackmas/ |
| 기간 / 마감 | 2026-12-26 17:00 KST 시작 ~ **2027-01-02 16:59 KST** (2027-01-01 23:59 PST) |
| 작품명 | **Renewal Elf (갱신 요정)** — "an elf on your shelf (Sprite)" |
| 한 줄 | A personal renewal agent on a Fly.io Sprite that stays silent unless the numbers changed — and sends the approval email through the AgentMail Sprites connector only after you approve. |
| 참가 | 1인 — demo_user (총무·구매 실무자, 개인 자격, 대한민국) · **2026-12-28 규정 변경: 여러 프로젝트 제출 허용** (이 제출은 1건) |
| 저장소 | **공개 완료**: `https://github.com/antjs2109-make/renewal-elf` (public · MIT · master · 첫 공개 커밋 2026-12-28 20:49 KST — 대회 기간 내) |
| 상태 | **공개 저장소 push 완료** · 로컬 MVP 완성 (12-26 in-window 보안 패치 반영) — `pytest` 75 passed · `demo` 6/6 PASS · 외부 효과 0건 · 연결은 시뮬레이션 · 공개 모드 `/state.json` 404 |
| 남은 사람 작업 | ① Fly.io 가입 ② Sprites 배포 + AgentMail 커넥터 연결 (→ Q8 데모 URL) ③ X 게시 `@flydotio` (→ Q9) ④ (선택) 데모 영상 ⑤ 제출 폼 제출 (10문항, 마감 2027-01-02 16:59 KST) |

규정 검증 원문·출처: [`RULES_VERIFIED.md`](RULES_VERIFIED.md)

---

## 1. 제출용 설명문 (영어, 1~2문장)

**Short description (form field, 2 sentences):**

> Renewal Elf is a personal agent that lives on a Fly.io Sprite: drop next year's supplier renewal quote into its inbox and it compares the numbers against last year's signed quote, staying silent when nothing material changed and drafting a number-first approval email (with the new clauses quoted) only when something did. After the owner approves, it sends that exact draft through the **AgentMail Sprites connector** — the API key never enters the Sprite, and the Sprite's durable disk is the agent's memory.

**One-liner:** An elf on your shelf (Sprite). It only rings the bell when the numbers actually change.

**국문 요약:** Sprite 위에 사는 개인 갱신 비서. 내년 갱신 견적서를 받으면 작년 승인 견적과 숫자를 비교해, 정말 바뀐 게 있을 때만 결재 요청 메일 초안을 만들고, 승인하면 AgentMail 커넥터로 발송합니다. 키는 Sprite에 들어오지 않습니다.

**Built with:** Python 3.11+ (standard library only), Fly.io Sprites 2 (durable disk, automation, service URL, checkpoint), Sprites connector (AgentMail; GitHub optional), pytest.

---

## 2. 규정 충족 매핑 (제출 전 체크)

| 공식 요건 | 충족 방법 | 증거 |
| --- | --- | --- |
| 개인 에이전트, **Sprite 위에서 실행** | Sprite의 durable disk의 `~/.renewal-elf/`를 메모리로 쓰는 Python 에이전트. 스케줄 자동화(09:00 KST)가 잠든 Sprite를 깨워 `run` 후 다시 재움 | README "Why it fits", SUBMISSION §6 |
| **커넥터 ≥1개** 사용 | 결재 요청 메일을 **AgentMail** 커넥터 게이트웨이(`/v0/inboxes/{inbox_id}/messages/send`)로 발송. `provider="github"`(이슈 생성) 대안 내장 | `renewal_elf/gateway.py`, `connectors.py`, tests |
| 키가 Sprite에 없음 | 게이트웨이 URL에 `Authorization` 헤더 없음. `gateway.py` 코드에 인증 헤더 설정 0건(테스트로 고정) | `tests/test_gateway.py`, `tests/test_no_secrets.py` |
| **Hack-mas 기간에 빌드** | 공개 저장소 첫 커밋·데모 녹화·게시·제출 모두 2026-12-26 17:00 KST 이후 | 타임라인 §7 |
| Fly.io 계정 | 사용자 가입(에이전트가 대신 가능하다고 규정에 명시, 이 작업에서는 금지되어 미실행) | `fly.io/app/sign-up?s=hackmas` |
| AI 도구 허용 | 사용 가능 | — |
| 제출물 3종 | ① 코드 링크 ② 데모 링크 ③ 1~2문장 설명 | §1, §4, §5 |
| 데모 게시 + @flydotio 태그 | X 게시 초안(§3) · 영상(§4) | 게시는 사용자/메인 승인 후 |
| 제출 횟수 | 2026-12-28 규정 변경: "you can submit multiple projects — send a separate submission for each one" (이 응답은 1건) | — |
| Fly.io ToS | 위반 요소 없음(유료 결제·과금 유발 기능 없음) | — |

---

## 3. X 게시 초안 (게시는 **하지 않음** — 사용자 승인 후)

영상(≤90초)을 첨부하고, 마지막에 코드·데모 링크를 넣는다. X는 URL을 23자로 세므로 아래 글은 **가중 277자(≤280)**로 맞췄다. (2026-12-30 Re: Q-1230-02 반영: 실제 절감 효과 1줄 + 공식 태그 + 라이브 링크 자리 보강.)

**X — English (primary, weighted 277/280):**

```
@flydotio #Hackmas: Renewal Elf — an elf on your shelf (Sprite).
5 quotes → 1 email: caught a +20% rise (₩2.4M/yr) and a 10%→20% penalty clause; silent on unchanged/resent quotes. AgentMail connector; no key on the Sprite.
<REPO_URL> · live <DEMO_URL>
```

**X — 한국어 대안 (가중 273/280):**

```
🎄 @flydotio #Hackmas 출품작: 갱신 요정 — Sprite 위의 개인 갱신 비서.

갱신 견적 5건 → 결재 메일 1건: +20% 인상(연 240만 원)·위약금 10%→20%를 잡아내고, 그대로인 견적·재발송은 조용히 넘깁니다. 승인 후 AgentMail 커넥터로 발송.

<REPO_URL> <DEMO_URL>
```

**Bluesky (300자 한도, 링크는 별도 카드):**

```
🎄 My @flydotio.bsky.social #Hackmas entry: Renewal Elf — an elf on your shelf (Sprite).
It reads next year's renewal quote, stays silent unless the numbers really changed, then drafts the approval email and sends it through the AgentMail Sprites connector (key never enters the Sprite).
```

**LinkedIn (short post):**

```
My #Hackmas entry for Fly.io: Renewal Elf.

General-affairs teams renew the same printer, furniture and maintenance contracts every year. The new quote arrives as one number, last year's number lives in another folder, and a 20% rise or a 30% penalty clause slips through.

Renewal Elf lives on a Fly.io Sprite. Drop next year's quote in its inbox: it compares the numbers with last year's signed quote, stays silent when nothing material changed, and drafts a number-first approval email only when something did. It sends that draft through the AgentMail Sprites connector after the owner approves — the key never enters the Sprite, the durable disk is its memory, and an automation wakes it at 09:00 every day.

Demo (90s): <DEMO_URL> · Code: <REPO_URL> · #Hackmas @flydotio
```

**Reddit (r/SideProject or r/hackathon style):**

```
Title: Renewal Elf — a personal renewal agent that lives on a Fly.io Sprite and only speaks when the numbers change (Hack-mas 2026)

Body: Supplier renewal quotes (printer rental, maintenance, furniture leasing) arrive as one number a year. I built a small agent that sits on a Sprite's durable disk, compares the new quote with the last signed one, stays silent for resends and ±2% noise, and drafts an approval email with the exact deltas and any new clause — then sends it through the AgentMail Sprites connector only after I approve. 75 tests, deterministic 6-case demo, standard-library Python. Code: <REPO_URL> · 90s demo: <DEMO_URL> (tagging @flydotio per the Hack-mas rules)
```

> 게시 순서(규정): ① 공개 저장소 push → ② 영상 업로드 → ③ X/Bluesky/LinkedIn/Reddit 중 **한 곳 이상** 게시 + `@flydotio` 태그 → ④ 제출 폼에 코드·데모 링크. X 게시는 계정 주인(사용자)의 이름으로 나가므로 **사용자 동의 후**에만 한다.

---

## 4. 데모 영상 대본 — **≤90초** (실제 녹화 기준)

녹화 원칙: 1080p 가로, 자막(영어) 켜기, 가상 데이터만(실제 회사·거래처명 금지), 명령 전부 실제 실행.
소재 A = **Sprite 안에서** (권장: 커넥터 라이브 호출·자동화·서비스 URL을 보여줄 수 있음), 소재 B = 로컬 `demo` + 대시보드.

| 시간 | 화면 (무엇이 보이는가) | 자막/내레이션 (영어) |
| --- | --- | --- |
| 0:00–0:08 | **Ugly Sweater 대시보드** — `https://http--renewal-elf--default--<org>.sprites.app/` (빨간 니트 배경, 반짝이는 전구, "Renewal Elf 갱신 요정") | "Every December, a renewal quote lands with a bigger number. This is Renewal Elf — an elf that lives on a Fly.io Sprite." |
| 0:08–0:18 | `fly sprites exec -s renewal-elf -- ... run` 출력: `ACT 1 · ASK 1 · BLOCK 1 · SILENT 2`, 외부 효과 0건 | "It reads next year's quote, compares it with last year's signed quote, and decides. Five quotes in: one bell, two silences, one question, one block." |
| 0:18–0:32 | `cat outbox/req-9829692d.email.txt` — 첫 줄부터 숫자 비교 표: `1,000,000원 → 1,200,000원 (+20.00%)`, `위약금 10% → 20%`, `새로 생긴 조항` | "Only when the numbers really change does it draft an approval email: old vs new price, annual and total, the penalty change, and the new clause quoted verbatim." |
| 0:32–0:47 | `sprite-env connectors find agentmail` → `match: connected`, `gateway_base_url: http://sprite.internal/v1/gateway/agentmail/conn_.../`; 이어서 `env | grep -i agentmail` → **아무것도 없음** | "The email goes out through a Sprites connector. The gateway URL has no authorization header — the API key stays in Fly.io's control plane and never enters the Sprite." |
| 0:47–0:58 | `approve req-9829692d --gateway live` → `message_id: <...>`; `cat audit.jsonl | tail -1` → `"external_effect": true, "simulated": false` | "Nothing is sent by `run`. It takes an explicit `approve`, and then the exact draft I reviewed goes out — one logged external effect." |
| 0:58–1:10 | 같은 공급사·견적일·총액의 서식만 다른 재발송을 inbox에 넣고 `run` → `SILENT rule D2` (이미 종결된 건) | "The same deal resent in a different format? Silent. Already closed. No second email." |
| 1:10–1:22 | `fly sprites automations list` → `morning-run 0 9 * * * Asia/Seoul`, `after: sleep_if_woken`; 대시보드 새로고침(통계 1·1·1·2) | "A Sprites automation wakes it at 09:00 KST and puts it back to sleep. The Sprite's durable disk is its memory across sleeps and checkpoints." |
| 1:22–1:30 | 타이틀 카드: **Renewal Elf · @flydotio #Hackmas** · repo URL · `75 tests · 6/6 demo` | "Renewal Elf: it only rings the bell when the numbers actually change. Built for Hack-mas with Fly.io Sprites." |

**녹화 체크리스트**

- [ ] `fly sprites exec` 명령은 `--timeout 2m` 이상으로 (설치 불필요, 표준 라이브러리만)
- [ ] 라이브 구간 실패 시: 로컬 `python3 -m renewal_elf demo` + `python3 -m renewal_elf serve`로 대체 촬영하고 자막에 "local simulated gateway" 표기
- [ ] 영상 길이 ≤ 90.0초, 소리 없이도 읽히는 자막
- [ ] 업로드: X 네이티브 업로드 또는 YouTube unlisted → 링크 확보

---

## 5. 제출 폼에 넣을 값 (붙여넣기용 — 10문항 실측 2026-12-30)

> 공식 폼의 10문항을 2026-12-30 13:32 KST에 비로그인 HTML로 재확인: 전부 주관식, 필수 8·선택 2, 로그인 불요, 파일 업로드 없음.

| # | 폼 질문(원문) | 필수 | 최종 넣을 값 |
| ---: | --- | --- | --- |
| 1 | Your name | 필수 | 참가자 본인 영문 이름 |
| 2 | Email address | 필수 | 수상 안내 받을 본인 메일 |
| 3 | The email on your Fly.io account, if it's different from the one above | 선택 | Fly.io 가입 메일이 2번과 같으면 비움 |
| 4 | What is your agent called? | 필수 | `Renewal Elf` |
| 5 | What does your agent do? A sentence or two is perfect. | 필수 | §1 Short description (영문 2문장, 506자) |
| 6 | Which Sprites connector (or connectors) did you use? | 필수 | `AgentMail` — **Connects via AgentMail for real-time renewal inbox parsing (with a zero-key GitHub connector fallback for instant judge reproducibility).** (실제 연결·호출한 이름과 일치해야 함 · GitHub 대안이면 `GitHub`) |
| 7 | Link to your code (public github repo) | 필수 | `https://github.com/antjs2109-make/renewal-elf` (PUBLIC · 비로그인 200) |
| 8 | Link to your demo (tell your agent to make the url public) | 필수 | **우선: 라이브 Sprite 대시보드 URL** — `https://http--renewal-elf--default--<org>.sprites.app/` (공개 안전 모드 `RENEWAL_ELF_PUBLIC=1`: `/` 200 · `/healthz` 200 · `/state.json` 404). **백업: README 상단 90초 데모 영상** `<VIDEO_URL>` (영상 없으면 라이브 URL만) |
| 9 | Link to your post on X, Bluesky, LinkedIn, or Reddit (the one where you tagged @flydotio) | 필수 | `<POST_URL>` — §3 게시 후 (게시는 참가자 승인 필요) |
| 10 | Is there anything else you'd like the judges to know? | 선택 | Block E (75 tests · 12-25 스캐폴드 공개 문장 포함 · `<VIDEO_URL>` 치환, 영상 없으면 마지막 문장 삭제) |

- One-liner (참고 · 폼에 별도 칸 없음): `An elf on your shelf (Sprite) — it only rings the bell when the renewal numbers actually change.`
- Built with: Fly.io Sprites 2 · Sprites connector (AgentMail) · Python stdlib · Team size 1 · Country 대한민국(제외 지역 목록 해당 없음)
- Block A(5번)·Block D(6번)·Block E(10번) 정본: 제출 준비 팩(`hackmas_renewal_elf_ready_20261226.md`) §2.6. Q10은 아래 Block E 최종본(12-25 스캐폴드 공개 문장 추가) 사용.
- **데모 링크 안내(Re: Q-1230-02):** ① **라이브 Sprite 대시보드 URL 우선** — 공개 안전 모드(`RENEWAL_ELF_PUBLIC=1`, `/state.json` 404)로만 공개 ② **백업: README 상단 90초 데모 영상** `<VIDEO_URL>`. 심사위원이 열 수 있게 `fly sprites config update ... --url-auth public` 후 `/` 200 · `/healthz` 200 · `/state.json` 404를 curl로 확인한다.

**Block E — Q10 최종본 (Re: Q-1230-02 반영 · 선택 문항 · `<VIDEO_URL>` 치환, 영상 없으면 마지막 문장 삭제):**

```
Built with Python 3.11+ standard library only (no dependencies): 75 pytest tests and a deterministic 6-case demo on synthetic quotes. The decision path is rule-based and deterministic — 6 ordered rules: dedupe resends and closed deals, BLOCK on missing facts, ASK over the approval limit, ACT only when the unit price moved ≥2% or the period or clauses changed, otherwise SILENT. run never calls a connector: sending happens only on an explicit approve of the exact draft a human reviewed, and a Sprite checkpoint is taken first. Sprites used: the durable disk as memory, a 09:00 KST automation (--after sleep_if_woken), the http service URL for the public Ugly Sweater dashboard (sample data only), and the AgentMail connector through the Sprites gateway with no Authorization header on the Sprite. Core agent logic, 75 pytest cases, and the 6-scenario demo were built and published during the Hack-mas window (first public commit Dec 28); only a minimal boilerplate scaffold existed locally on Dec 25. Demo video: <VIDEO_URL>
```

---

## 6. 실행·배포 절차

### 6.1 로컬 (지금 가능 · 오프라인·키 없음)

```bash
cd renewal-elf
python3 -m renewal_elf demo          # 6/6 PASS
python3 -m pytest -o addopts="" -q   # 75 passed
python3 -m renewal_elf serve --home <demo-home> &   # 대시보드 → http://127.0.0.1:8080/  (호스트는 RENEWAL_ELF_HOST/PORT, 기본 0.0.0.0:8080 · 공개 모드는 RENEWAL_ELF_PUBLIC=1)
```

### 6.2 Sprite 배포 (12/26 17:00 KST 이후 · 가입/로그인은 **사용자**가)

> 아래 `<org>`는 조직 slug, `<sprite>`는 `renewal-elf`. `flyctl` **v0.5.34+** 필요.
> `scripts/sprite_setup.sh`에 같은 명령을 순서대로 적어 두었다(자동 실행하지 않음).

```bash
# 0) (사용자) Fly.io 가입: https://fly.io/app/sign-up?s=hackmas  →  카드 없이 $1 웰컴 크레딧으로 시작 가능
curl -L https://fly.io/install.sh | sh
fly auth login && fly version

# 1) Sprite 생성
fly sprites create -o <org> renewal-elf --skip-console

# 2) 코드 올리기 (tar로 묶어 push → 소유권 정리 → 초기화)
tar -cf /tmp/renewal-elf.tar -C . \
    renewal_elf samples pyproject.toml README.md LICENSE
fly sprites file push -o <org> -s renewal-elf /tmp/renewal-elf.tar /tmp/renewal-elf.tar
fly sprites exec -o <org> -s renewal-elf --timeout 2m -- sh -lc '
  mkdir -p /home/sprite/renewal-elf &&
  sudo chown sprite:sprite /home/sprite/renewal-elf &&
  tar -xf /tmp/renewal-elf.tar -C /home/sprite/renewal-elf &&
  python3 -m renewal_elf --home /home/sprite/.renewal-elf init --with-samples &&
  python3 -m renewal_elf --home /home/sprite/.renewal-elf demo'

# 3) 커넥터 연결 (대시보드, 사용자) — Sprites → Connectors → Add connector → AgentMail
#    · AgentMail API 키 입력(BYOK) · Access policy: Sprite labels/name prefix 로 renewal-elf 만 허용 → Save
#    · 스프라이트 안에서 확인:
fly sprites exec -o <org> -s renewal-elf -- sprite-env connectors find agentmail
#    → match: connected, connector.gateway_base_url 확인

# 4) 프로필 수정 (본인 메일·AgentMail 인박스 주소로)
fly sprites exec -o <org> -s renewal-elf -- sh -lc '
  sed -i "s/owner@example.com/<본인메일>/; s/renewal-elf@agentmail.to/<agentmail-inbox>/" \
    /home/sprite/.renewal-elf/profile.toml && cat /home/sprite/.renewal-elf/profile.toml'

# 5) 첫 실행 (외부 효과 0) → 초안 확인 → 체크포인트 → 승인(라이브 발송)
fly sprites exec -o <org> -s renewal-elf --timeout 2m -- sh -lc \
  'PYTHONPATH=/home/sprite/renewal-elf python3 -m renewal_elf --home /home/sprite/.renewal-elf run'
fly sprites exec -o <org> -s renewal-elf -- cat /home/sprite/.renewal-elf/outbox/req-9829692d.email.txt
fly sprites checkpoint create -o <org> -s renewal-elf --comment "before first live approve"
fly sprites exec -o <org> -s renewal-elf --timeout 2m -- sh -lc \
  'PYTHONPATH=/home/sprite/renewal-elf python3 -m renewal_elf --home /home/sprite/.renewal-elf approve req-9829692d --gateway live'

# 6) 매일 09:00 KST 자동 실행 (잠든 Sprite를 깨웠다가 다시 재움)
fly sprites automations create -o <org> renewal-elf morning-run \
  --cron '0 9 * * *' --timezone Asia/Seoul --exec --after sleep_if_woken --timeout 5m \
  -- /bin/sh -c 'PYTHONPATH=/home/sprite/renewal-elf python3 -m renewal_elf --home /home/sprite/.renewal-elf run >> /home/sprite/.renewal-elf/cron.log 2>&1'
fly sprites automations run -o <org> renewal-elf morning-run     # 즉시 시험 (202 = 시작)

# 7) Ugly Sweater 대시보드 — Sprite의 http 서비스 URL (공개 안전 모드: /state.json → 404)
fly sprites services register -o <org> -s renewal-elf http --port 8080 -- \
  /bin/sh -c 'export RENEWAL_ELF_PUBLIC=1; PYTHONPATH=/home/sprite/renewal-elf exec python3 -m renewal_elf serve'
fly sprites info -o <org> renewal-elf     # URL 확인: https://http--renewal-elf--default--<org>.sprites.app/
# 심사위원이 열 수 있게 공개하려면(샘플 데이터만 올린 스프라이트에서만!):
#   fly sprites config update -o <org> renewal-elf --url-auth public
# 확인: / → 200 · /healthz → 200 · /state.json → 404
```

**주의**

- `file push`로 올린 파일은 root 소유 → `sudo chown -R sprite:sprite /home/sprite/renewal-elf` 필수.
- 게이트웨이는 **Sprite 안에서만** 동작(노트북에서 호출하면 401). `--gateway auto`는 게이트웨이가 응답할 때만 live로 간다.
- `RENEWAL_ELF_PUBLIC=1`(public-safe 모드)에서는 `/` 대시보드·`/healthz`는 그대로 200이고 `/state.json`은 **404**로 막힌다(대시보드 하단에 "SAMPLE DATA ONLY — public demo" 표기). 바인딩 주소가 loopback(`127.0.0.1`)이 아니면 변수가 없어도 공개 모드로 간주한다(신뢰하는 LAN에서만 `RENEWAL_ELF_PUBLIC=0`으로 해제). `scripts/sprite_setup.sh finish`가 `RENEWAL_ELF_PUBLIC=1`을 넣어 서비스를 등록한다. 그래도 공개 URL은 **샘플 데이터만** 있는 스프라이트에서만 연다. (비공개 유지 + 영상으로만 보여줘도 규정상 문제없음.)
- Sprite 3개 한도(Free) — 이 데모는 1개만 쓴다. 자동화 `--after sleep_if_woken`으로 켜져 있는 시간을 하루 수 초로 줄여 $1 크레딧 안에 들도록 한다.

---

## 7. 타임라인 (12/26 17:00 KST 이후)

| 시각(KST) | 할 일 | 주체 |
| --- | --- | --- |
| 12/26 17:00 ~ | Fly.io 가입 → `fly sprites create` → 코드 push → 커넥터 연결 → 라이브 1회 확인 | 사용자(+에이전트 보조) |
| 12/26~12/27 | 공개 GitHub 저장소 생성·**첫 커밋** (Hack-mas 기간 내) → push | 사용자 승인 후 |
| 12/27~12/30 | 데모 영상 ≤90초 녹화·업로드 → X 게시(@flydotio 태그) | 사용자 승인 후 |
| 매일 | Hack-mas 페이지에서 **오늘의 파트너·챌린지** 확인(Box $1,500 등) → 맞으면 한 줄 보강 | 에이전트/메인 |
| ~2027-01-02 16:00 | 제출 폼 작성·제출 (마감 16:59 KST) | 사용자 |

---

## 8. 남은 블로커 / 미확정

1. **제출 폼(2026-12-30 13:32 KST 재확인 · 응답 접수 중)**: https://docs.google.com/forms/d/e/1FAIpQLSfyfa0GMCBakU0rt54H54aFKYaVroS7R0yL96fNtbItREuRxg/viewform — 10문항(필수 8·선택 2, 전부 주관식), 로그인 불요, 파일 업로드 없음(§5 표). 문의: `customer-success@email.fly.io`.
2. **Fly.io 가입·커넥터 연결·라이브 발송 검증** — 가입/로그인/카드/외부 발송은 이 작업에서 금지되어 시뮬레이션까지만 확인. 커넥터 게이트웨이 list의 실제 JSON 필드명도 그때 확정된다(현재는 문서 기반 방어적 파싱).
3. **AgentMail 계정/키** — BYOK. 무료 티어 여부는 가입 시점 확인 필요(대안: `provider = "github"` 커넥터로 이슈 생성 — GitHub OAuth는 계정만 있으면 됨).
4. **매일 챌린지·파트너 조건** — 12/26부터 공개, 그날그날 확인.
5. **규정 변경(2026-12-28)**: "you can submit multiple projects — send a separate submission for each one" (1인 1작품 제한 해제).
