# Hack-mas 2026 — 제출 최종안 (Renewal Elf · 갱신 요정)

| 항목 | 값 |
| --- | --- |
| 대회 | **Hack-mas 2026** — Fly.io · https://fly.io/hackmas/ |
| 기간 / 마감 | 2026-12-26 17:00 KST 시작 ~ **2027-01-02 16:59 KST** (2027-01-01 23:59 PST) |
| 작품명 | **Renewal Elf (갱신 요정)** — "an elf on your shelf (Sprite)" |
| 한 줄 | An elf on your shelf (Sprite). It only rings the bell when the numbers actually change. |
| 참가 | 1인 — 개인 자격(총무·구매 실무, 대한민국) · **2026-12-28 규정 변경: 여러 프로젝트 제출 허용** (이 제출은 1건) |
| 저장소 | **공개**: https://github.com/antjs2109-make/renewal-elf (public · MIT · `master` · 첫 공개 커밋 2026-12-28 20:49 KST — 대회 기간 내) |
| 라이브 데모 | **https://renewal-elf-caxbc.sprites.app** (Fly.io Sprite `renewal-elf` · 2027-01-01 배포 · 공개 안전 모드 `RENEWAL_ELF_PUBLIC=1`: `/` 200 · `/healthz` 200 · `/state.json` 404) |
| 영상 | **없음** — 데모 링크는 라이브 대시보드 URL 하나만 쓴다 (영상은 규정상 bonus, 제출물 아님) |
| 상태 | 코드·테스트 완료 (`pytest` 75 passed · `demo` 6/6 PASS · 외부 효과 0건) · **Fly.io Sprite 라이브 배포 완료(2027-01-01)** · **Sprites 커넥터 라이브 호출은 아직 미실행**(커넥터 미연결 — 게이트웨이 경로는 로컬 시뮬레이션 테스트로만 검증) · 공개 모드 `/state.json` 404 |
| 남은 작업 | ① Fly.io 대시보드에서 GitHub 커넥터 연결 → `approve --gateway live` 1회(→ Q6) ② X 등에 `@flydotio` 태그 게시(→ Q9) ③ 제출 폼 제출(10문항, 마감 2027-01-02 16:59 KST) |

규정 검증 원문·출처: [`RULES_VERIFIED.md`](RULES_VERIFIED.md)

---

## 1. 제출용 설명문 (영어, 1~2문장)

**Short description (form field, 2 sentences — 커넥터 중립, 500자):**

> Renewal Elf is a personal renewal agent that runs on a Fly.io Sprite: drop next year's supplier renewal quote into its inbox and it compares the numbers against last year's signed quote, staying silent when nothing material changed and drafting a number-first approval email (with the new clauses quoted) only when something did. After the owner approves that exact draft, it delivers it through a Sprites connector — the API key never enters the Sprite — and the Sprite's durable disk is its memory.

**One-liner:** An elf on your shelf (Sprite). It only rings the bell when the numbers actually change.

**국문 요약:** Sprite 위에 사는 개인 갱신 비서. 내년 갱신 견적서를 받으면 작년 승인 견적과 숫자를 비교해, 정말 바뀐 게 있을 때만 결재 요청 메일 초안을 만들고, 승인하면 Sprites 커넥터로 전달합니다. API 키는 Sprite에 들어오지 않습니다.

**Built with:** Python 3.11+ (standard library only) · Fly.io Sprites 2 (durable disk, http service URL; 09:00 KST automation은 `scripts/sprite_setup.sh`에 준비) · Sprites connector through the Sprites gateway (GitHub or AgentMail; no key stored on the Sprite) · pytest.

---

## 2. 규정 충족 매핑 (제출 전 체크)

| 공식 요건 | 충족 방법 | 증거 |
| --- | --- | --- |
| 개인 에이전트, **Sprite 위에서 실행** | Sprite의 durable disk(`/home/sprite/.renewal-elf/`)를 메모리로 쓰는 Python 에이전트. `fly sprites create` → tar push → `init` → `demo` 6/6 PASS로 `renewal-elf` Sprite에 배포(2027-01-01) | 라이브 https://renewal-elf-caxbc.sprites.app · README "Why it fits" |
| **커넥터 ≥1개** 사용 | 결재 초안을 **Sprites 커넥터 게이트웨이**(`sprite.internal/v1/gateway/...`)로 전달한다. `provider="github"`(승인 이슈 생성) 또는 `provider="agentmail"`(메일 발송) 구현. ⚠️ **라이브 커넥터 호출은 아직 미실행**(커넥터 미연결): 게이트웨이 경로는 로컬 시뮬레이션 게이트웨이 테스트로만 검증됨 | `renewal_elf/gateway.py`, `connectors.py`, tests |
| 키가 Sprite에 없음 | 게이트웨이 URL에 `Authorization` 헤더 없음. `gateway.py` 코드에 인증 헤더 설정 0건(테스트로 고정) | `tests/test_gateway.py`, `tests/test_no_secrets.py` |
| **Hack-mas 기간에 빌드** | 공개 저장소 첫 커밋 2026-12-28, 라이브 Sprite 배포 2027-01-01 — 둘 다 2026-12-26 17:00 KST ~ 2027-01-02 16:59 KST 안 | 타임라인 §7 |
| Fly.io 계정 | Fly.io 계정으로 로그인해 Sprite 배포·공개 URL 등록 완료(2027-01-01) | https://renewal-elf-caxbc.sprites.app |
| AI 도구 허용 | 사용 가능 | — |
| 제출물 3종 | ① 코드 링크 ② 데모 링크(라이브 대시보드 URL) ③ 1~2문장 설명 | §1, §4, §5 |
| 데모 게시 + @flydotio 태그 | X 게시 초안(§3) — 게시는 참가자 승인 후 | — |
| 제출 횟수 | 2026-12-28 규정 변경: "you can submit multiple projects — send a separate submission for each one" (이 응답은 1건) | — |
| Fly.io ToS | 위반 요소 없음(유료 결제·과금 유발 기능 없음) | — |

---

## 3. X 게시 초안 (게시는 **하지 않음** — 참가자 승인 후, G3 커넥터 실호출 뒤에 게시)

> ⚠️ 게시문의 커넥터 문구는 실제 라이브 호출에 성공한 커넥터와 일치해야 한다. 아래 초안은 GitHub 커넥터 기준이며, GitHub 커넥터 라이브 호출(G3)이 끝난 뒤에만 게시한다. 게시 후 URL이 제출 폼 Q9 값이 된다.

**X — English (primary, weighted 279/280):**

```
@flydotio #Hackmas: Renewal Elf — an elf on your shelf (Sprite).
5 quotes → 1 draft: caught a +20% rise (₩2.4M/yr) and a 10%→20% penalty clause; silent on unchanged/resent quotes. GitHub connector; no token on the Sprite.
https://github.com/antjs2109-make/renewal-elf · live https://renewal-elf-caxbc.sprites.app
```

**X — 한국어 대안 (weighted 278/280):**

```
🎄 @flydotio #Hackmas 출품작: 갱신 요정 — Sprite 위의 개인 갱신 비서.

갱신 견적 5건 → 결재 초안 1건: +20% 인상(연 240만 원)·위약금 10%→20%를 잡아내고, 그대로인 견적·재발송은 조용히 넘깁니다. GitHub 커넥터, 토큰은 Sprite에 없음.
https://github.com/antjs2109-make/renewal-elf https://renewal-elf-caxbc.sprites.app
```

**Bluesky (300자 한도, 링크는 별도 카드 — 링크를 넣으면 `@flydotio`는 `@flydotio.bsky.social`):**

```
🎄 My @flydotio.bsky.social #Hackmas entry: Renewal Elf — an elf on your shelf (Sprite).
It reads next year's renewal quote, stays silent unless the numbers really changed, then drafts the approval email and delivers it through the Sprites connector (key never enters the Sprite).
```

**LinkedIn (short post):**

```
My #Hackmas entry for Fly.io: Renewal Elf.

General-affairs teams renew the same printer, furniture and maintenance contracts every year. The new quote arrives as one number, last year's number lives in another folder, and a 20% rise or a 30% penalty clause slips through.

Renewal Elf lives on a Fly.io Sprite. Drop next year's quote in its inbox: it compares the numbers with last year's signed quote, stays silent when nothing material changed, and drafts a number-first approval email only when something did. It delivers that draft through a Sprites connector after the owner approves — the key never enters the Sprite, and the durable disk is its memory.

Live demo: https://renewal-elf-caxbc.sprites.app · Code: https://github.com/antjs2109-make/renewal-elf · #Hackmas @flydotio
```

**Reddit (r/SideProject or r/hackathon style):**

```
Title: Renewal Elf — a personal renewal agent that lives on a Fly.io Sprite and only speaks when the numbers change (Hack-mas 2026)

Body: Supplier renewal quotes (printer rental, maintenance, furniture leasing) arrive as one number a year. I built a small agent that sits on a Sprite's durable disk, compares the new quote with the last signed one, stays silent for resends and ±2% noise, and drafts an approval email with the exact deltas and any new clause — then delivers it through a Sprites connector only after I approve. 75 tests, deterministic 6-case demo, standard-library Python. Code: https://github.com/antjs2109-make/renewal-elf · live demo: https://renewal-elf-caxbc.sprites.app (tagging @flydotio per the Hack-mas rules)
```

> 게시 순서(규정): ① 공개 저장소 push(완료) → ② GitHub 커넥터 라이브 호출(G3) → ③ X/Bluesky/LinkedIn/Reddit 중 **한 곳 이상** 게시 + `@flydotio` 태그 → ④ 제출 폼에 코드·데모 링크(§5). 게시는 계정 주인의 이름으로 나가므로 **참가자 동의 후**에만 한다.

---

## 4. 라이브 데모 (영상 없음)

제출 폼 Q8의 데모 링크는 **https://renewal-elf-caxbc.sprites.app** 하나다. 90초 데모 영상은 없다(규정상 영상은 "bonus points"이며 필수 제출물이 아니다).

- 공개 안전 모드(`RENEWAL_ELF_PUBLIC=1`)로만 공개한다: `GET /` → 200 (Ugly Sweater 대시보드, "SAMPLE DATA ONLY — public demo" 표기) · `GET /healthz` → 200 · `GET /state.json` → **404**.
- 대시보드에는 합성 샘플 데이터만 올라간다(실제 회사·거래처명 없음).
- 2027-01-01 기준 위 3개 응답 코드를 실제로 확인했다.

---

## 5. 제출 폼에 넣을 값 (붙여넣기용 — 10문항 실측 2026-12-30)

> 공식 폼의 10문항을 2026-12-30 13:32 KST에 비로그인 HTML로 재확인: 전부 주관식, 필수 8·선택 2, 로그인 불요, 파일 업로드 없음. 2027-01-01 19:05 KST 재확인에서도 문항·요건 변동 없음.
> 폼: https://docs.google.com/forms/d/e/1FAIpQLSfyfa0GMCBakU0rt54H54aFKYaVroS7R0yL96fNtbItREuRxg/viewform

| # | 폼 질문(원문) | 필수 | 최종 넣을 값 |
| ---: | --- | --- | --- |
| 1 | Your name | 필수 | 참가자 본인 영문 이름 (비공개 폼 입력 — 공개 문서에는 적지 않음) |
| 2 | Email address | 필수 | 수상 안내 받을 본인 메일 (비공개 폼 입력) |
| 3 | The email on your Fly.io account, if it's different from the one above | 선택 | Fly.io 계정 메일이 2번과 같으면 **비움** |
| 4 | What is your agent called? | 필수 | `Renewal Elf` |
| 5 | What does your agent do? A sentence or two is perfect. | 필수 | §1 Short description (영문 2문장, 500자 — 커넥터 중립) |
| 6 | Which Sprites connector (or connectors) did you use? | 필수 | **G3 실호출 후 확정** — GitHub 커넥터를 라이브 호출했으면 `GitHub — connects through the Sprites gateway (no token stored on the Sprite) to open a number-first approval issue only when renewal unit price moves >=2% or terms change, staying silent otherwise.` ⚠️ 실호출 전에는 기재 금지(현재 미실행) |
| 7 | Link to your code (public github repo) | 필수 | `https://github.com/antjs2109-make/renewal-elf` (PUBLIC · 비로그인 200) |
| 8 | Link to your demo (tell your agent to make the url public) | 필수 | `https://renewal-elf-caxbc.sprites.app` (공개 안전 모드: `/` 200 · `/healthz` 200 · `/state.json` 404 — 2027-01-01 확인) |
| 9 | Link to your post on X, Bluesky, LinkedIn, or Reddit (the one where you tagged @flydotio) | 필수 | **게시 후 URL** — §3 게시문 (게시는 참가자 승인 후) |
| 10 | Is there anything else you'd like the judges to know? | 선택 | Block E (아래 최종본) |

- One-liner (참고 · 폼에 별도 칸 없음): `An elf on your shelf (Sprite) — it only rings the bell when the renewal numbers actually change.`
- Built with: Fly.io Sprites 2 · Sprites connector (GitHub) · Python stdlib · Team size 1 · Country 대한민국(제외 지역 목록 해당 없음)

**Block E — Q10 최종본 (선택 문항 · 영상 없음 · GitHub 커넥터 라이브 호출(G3) 후 제출):**

```
Built with Python 3.11+ standard library only (no dependencies): 75 pytest tests and a deterministic 6-case demo on synthetic quotes. The decision path is rule-based and deterministic — 6 ordered rules: dedupe resends and closed deals, BLOCK on missing facts, ASK over the approval limit, ACT only when the unit price moved ≥2% or the period or clauses changed, otherwise SILENT. run never calls a connector: delivery happens only on an explicit approve of the exact draft a human reviewed. It runs on a Fly.io Sprite: the durable disk is its memory, the http service URL serves the public Ugly Sweater dashboard in public-safe mode (sample data only, /state.json returns 404), and the GitHub connector delivers the approved draft through the Sprites gateway with no token stored on the Sprite.
```

- G3를 실행하지 못한 채 제출해야 하는 상황이라면 위 마지막 절(`and the GitHub connector delivers ...`)을 `the GitHub connector path through the Sprites gateway (no token stored on the Sprite) is implemented and covered by simulated-gateway tests, but the live connector call has not been executed yet.`로 바꾸고, Q6에는 실호출한 커넥터가 없다는 사실만 적는다. 이 경우 필수 요건(커넥터 ≥1) 미충족이므로 **제출 보류**가 원칙이다.

---

## 6. 배포·실행 상태 (2027-01-01 실측)

| 단계 | 결과 |
| --- | --- |
| Fly.io 계정·로그인 | 완료 — `flyctl v0.5.46`, org `personal` |
| Sprite 생성·코드 push·`init --with-samples`·`demo` | 완료 — Sprite `renewal-elf` · `demo` **RESULT: 6/6 PASS** |
| http 서비스 등록(포트 8080, `RENEWAL_ELF_PUBLIC=1`) + `--url-auth public` | 완료 — https://renewal-elf-caxbc.sprites.app · `/` 200 · `/healthz` 200 · `/state.json` 404 |
| GitHub 커넥터 연결 + 라이브 1회 호출(`approve --gateway live`) | **미실행** — 커넥터 미연결, `audit.jsonl` 라이브 기록 없음 |
| 09:00 KST 자동화(`morning-run`, `--after sleep_if_woken`) | **미등록** — 명령은 `scripts/sprite_setup.sh`에 있음 |
| 체크포인트 | **미생성** — `scripts/sprite_setup.sh`가 첫 라이브 승인 전 생성을 안내 |
| 데모 영상 | 없음 |

### 6.1 로컬 (오프라인·키 없음)

```bash
cd renewal-elf
python3 -m renewal_elf demo          # 6/6 PASS
python3 -m pytest -o addopts="" -q   # 75 passed
python3 -m renewal_elf serve --home <demo-home>   # 대시보드 → http://127.0.0.1:8080/
```

### 6.2 남은 배포 명령 (GitHub 커넥터 연결 후)

```bash
# 1) Fly.io 대시보드 → Sprites → renewal-elf → Connectors → Add connector → GitHub
#    → Authorize → 접근 정책(name prefix) renewal-elf → Save

# 2) profile을 GitHub 커넥터로 전환 (토큰 없음 — 게이트웨이가 자격증명을 붙임)
fly sprites exec -o personal -s renewal-elf --timeout 2m -- sh -lc '
  P=/home/sprite/.renewal-elf/profile.toml
  sed -i "s/^provider *=.*/provider = \"github\"/" $P
  grep -qE "^github_repo" $P && sed -i "s|^github_repo *=.*|github_repo = \"antjs2109-make/renewal-elf\"|" $P || sed -i "/^provider *=/a github_repo = \"antjs2109-make/renewal-elf\"" $P
  cat $P'

# 3) 초안 생성(외부 효과 0) → 라이브 승인 1회(이슈 1건 생성)
fly sprites exec -o personal -s renewal-elf --timeout 2m -- sh -lc \
  'PYTHONPATH=/home/sprite/renewal-elf python3 -m renewal_elf --home /home/sprite/.renewal-elf run'
fly sprites checkpoint create -o personal -s renewal-elf --comment "before first live approve"
fly sprites exec -o personal -s renewal-elf --timeout 2m -- sh -lc \
  'PYTHONPATH=/home/sprite/renewal-elf python3 -m renewal_elf --home /home/sprite/.renewal-elf approve req-9829692d --gateway live'

# 4) 매일 09:00 KST 자동 실행 (잠든 Sprite를 깨웠다가 다시 재움)
fly sprites automations create -o personal renewal-elf morning-run \
  --cron '0 9 * * *' --timezone Asia/Seoul --exec --after sleep_if_woken --timeout 5m \
  -- /bin/sh -c 'PYTHONPATH=/home/sprite/renewal-elf python3 -m renewal_elf --home /home/sprite/.renewal-elf run >> /home/sprite/.renewal-elf/cron.log 2>&1'
```

**주의**

- `file push`로 올린 파일은 root 소유 → `sudo chown -R sprite:sprite /home/sprite/renewal-elf` 필요.
- 게이트웨이는 **Sprite 안에서만** 동작(노트북에서 호출하면 401). `--gateway auto`는 게이트웨이가 응답할 때만 live로 간다.
- `RENEWAL_ELF_PUBLIC=1`(public-safe 모드)에서는 `/` 대시보드·`/healthz`는 그대로 200이고 `/state.json`은 **404**로 막힌다(대시보드 하단에 "SAMPLE DATA ONLY — public demo" 표기). 공개 URL은 **샘플 데이터만** 있는 이 Sprite에서만 연다.
- Sprite 3개 한도(Free) — 이 데모는 1개만 쓴다. 자동화 `--after sleep_if_woken`으로 켜져 있는 시간을 하루 수 초로 줄여 $1 크레딧 안에 들도록 한다.

---

## 7. 타임라인 (KST)

| 시각 | 일 | 상태 |
| --- | --- | --- |
| 12-25 | 로컬 스캐폴드 작성(대회 기간 전 — README에 공개) | 완료 |
| 12-26 17:00 ~ | Hack-mas 2026 기간 시작 | — |
| 12-28 20:49 | 공개 저장소 첫 커밋 (`301a84f`) — 대회 기간 내 | 완료 |
| 12-30 15:13 | 규정·폼 재확인 문서 커밋 (`355bf74`) | 완료 |
| 2027-01-01 | Fly.io 가입 · `fly sprites create` · 코드 push · `demo` 6/6 · http 서비스 공개 → https://renewal-elf-caxbc.sprites.app | 완료 |
| 2027-01-01~02 | GitHub 커넥터 연결 → `approve --gateway live` 1회 → 09:00 자동화 등록 | 남음 |
| 2027-01-01~02 | `@flydotio` 태그 게시 (X/Bluesky/LinkedIn/Reddit 중 1곳) | 남음 (참가자 승인 후) |
| ~2027-01-02 16:00 | 제출 폼 작성·제출 (마감 16:59 KST) | 남음 |

---

## 8. 남은 블로커 / 미확정

1. **제출 폼(2027-01-01 19:05 KST 재확인 · 응답 접수 중)**: https://docs.google.com/forms/d/e/1FAIpQLSfyfa0GMCBakU0rt54H54aFKYaVroS7R0yL96fNtbItREuRxg/viewform — 10문항(필수 8·선택 2, 전부 주관식), 로그인 불요, 파일 업로드 없음(§5 표). 문의: `customer-success@email.fly.io`.
2. **Sprites 커넥터 라이브 호출(G3) 미실행** — Fly.io 대시보드에서 GitHub 커넥터를 `renewal-elf`에 연결한 뒤 `approve --gateway live` 1회로 승인 이슈 1건을 실제로 만들어야 한다. 그때 Q6·Q10의 커넥터 문장이 확정된다. 실호출 전에는 어느 문서에도 "커넥터를 호출했다"고 쓰지 않는다.
3. **`@flydotio` 태그 게시(G5)** — Q9 필수. 계정 주인의 공개 게시이므로 참가자 동의 후 §3 게시문으로 올리고 URL을 회수한다.
4. **09:00 KST 자동화·체크포인트 미등록** — 명령은 `scripts/sprite_setup.sh`와 §6.2에 있다. 등록 전에는 "자동화가 깨운다"는 서술을 라이브 사실로 쓰지 않는다.
5. **영상 없음** — 데모 링크는 라이브 대시보드 URL 하나(백업 영상 없음).
6. **규정 변경(2026-12-28)**: "you can submit multiple projects — send a separate submission for each one" (1인 1작품 제한 해제).
