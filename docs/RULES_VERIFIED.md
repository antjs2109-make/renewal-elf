# Hack-mas 2026 (Fly.io) — 공식 규정 검증 기록

- **검증 시각**: 2026-12-25 02:40–03:15 KST (UTC+9) · 읽기 전용 실측 (가입·로그인·결제·게시·제출 없음)
- **1차 출처**:
  - `https://fly.io/hackmas/` 및 그 마크다운판 `https://fly.io/hackmas.md` (현재 페이지)
  - `https://fly.io/pricing/` (요금·Free 플랜·카드 FAQ)
  - `https://fly.io/sprites` · `https://fly.io/connectors/` · `https://fly.io/sprites/ecosystem/`
  - `https://docs.fly.io/sprites/sprites-2/overview` · `/quickstart` · `/automations` · `/connectors`
  - `https://docs.fly.io/sprites/concepts/connectors` (커넥터 게이트웨이·접근 정책)
  - `https://docs.fly.io/flyctl/cmd/fly_sprites_checkpoint_create` · `/fly_sprites_connectors_find`
  - AgentMail API ref `https://docs.agentmail.to/api-reference/inboxes/messages/send` (커넥터 뒤 경로)
  - Fly.io community thread 29187 (2026-11-27, AgentMail 커넥터 제약 → 2026-12-01 수정 공지)

---

## 1. 핵심 5줄 요약

1. **무엇**: Fly.io **Hack-mas 2026** — "개인 AI 에이전트"를 **Sprite**(하드웨어 격리된 Linux 컴퓨터) 위에 올리고, **Sprites connector ≥1개**를 쓰는 해커톤. 기간 2026-12-26(토) ~ 2027-01-01(금) PST.
2. **자격**: "Developers everywhere are welcome, and you can submit **multiple projects**" (2026-12-28 규정 변경 확인 — 이전 "submit 1 entry"에서 바뀜, 프로젝트별 별도 제출) — 개인·비학생·한국 모두 가능(제외 지역 목록에 한국 없음). **Fly.io 계정 1개 필수**("Create it yourself or ask a coding agent to do it for you"). AI 도구 사용 허용. **프로젝트는 Hack-mas 기간 안에 빌드**(`Your project must be built during Hack-mas`).
3. **카드/비용**: 규정상 요구는 **계정**까지 — 카드는 필수 아님. Free 플랜은 첫 가입 시 **카드 없이 $1 웰컴 크레딧**, 카드를 넣으면 매월 **$5 Free 플랜 크레딧**(`Card required for the monthly $5`). Hack-mas 문구: `your hackathon compute is on us with Fly's Free plan`. Free 한도: **Sprite 3개 · Machine 3개 · 사용자 1명**.
4. **제출 방법**: ① Sprite 위 에이전트 + 커넥터 1개 이상으로 빌드 → ② **X · Bluesky · LinkedIn · Reddit 중 한 곳**에 짧은 데모와 함께 게시하며 **@flydotio 태그**(영상 데모는 "bonus points", 점수에는 영향 없다고 명시) → ③ **12/26부터** 코드 링크 + 데모 링크 + 1~2문장 설명을 제출. 마감 **2027-01-01 23:59 PST = 2027-01-02 16:59 KST**. 수상은 **1/4~1/7 이메일** 발표.
5. **상금**: Grand **$2,500** · Second **$1,500** · **Ugliest Sweater $1,000**(interface·design·concept이 가장 멋지게 촌스러운 에이전트) + 파트너상 **Box $1,500** · Pinecone AirPods Pro 3 · WorkOS M5Stack StopWatch · Deepgram Startup Program 합격 + 상위 100팀 스티커. 매일 새 파트너·챌린지가 12/26부터 공개.

---

## 2. 원문 인용 (규칙·FAQ)

| 항목 | 원문 |
| --- | --- |
| 기간 | "Hack-mas runs from Saturday, December 26 through Friday, January 1. Submissions close before midnight PST on January 1." |
| 빌드 시점 | "Your project must be built during Hack-mas." |
| 기술 요건 | "Your project must be an agent that runs on Fly.io Sprites using at least one connector." |
| 계정 | "You need a Fly.io account to enter. Create it yourself or ask a coding agent to do it for you." |
| AI 도구 | "Use any AI tools you like to help you build." |
| 제출물 | "Each submission needs a link to your code, a demo, and a short description of what your agent does." |
| 인원/횟수 | **2026-12-28 현재**(fly.io/hackmas.md 재확인): "Developers everywhere are welcome, and you can submit multiple projects." / FAQ "Can I submit more than one project? Yes. You can submit multiple projects to Hack-mas. Send a separate submission for each one." (12/26 이전 원문: "submit 1 entry" / "Everyone can submit just one entry to Hack-mas. Otherwise, coal for you!") |
| 약관 | "Projects have to follow the Fly.io terms of service." |
| 데모 게시 | "Post your agent on X, Bluesky, LinkedIn, or Reddit with a short demo, and tag us @flydotio. (Video demos always earn “bonus points,” but won’t actually affect your score.)" |
| 제출 | "Starting Dec 26th, send us a link to your code and your demo, along with a sentence or two about what your agent does, before midnight PST on Friday, January 1." |
| 문의 | `customer-success@email.fly.io` |
| 국가 제외 | Cuba, Iran, **North Korea**, Syria, Russia, Belarus, Venezuela, Ukraine 일부 지역, Afghanistan, Iraq, Libya, Somalia, Sudan, South Sudan, Yemen, Central African Republic, Mali, Nicaragua, Burma — **한국은 목록에 없음** |
| 매일 챌린지 | "Meet a new partner every day of Hack-mas, starting December 26. We'll introduce new challenges every day, with a featured partner." / "Special challenge winners get credits and more." |

### 상금 표 (원문 그대로)

| 상 | 금액/상품 | 비고 |
| --- | --- | --- |
| The Grand Prize | $2,500 | 최고작 |
| Second Place | $1,500 | |
| The Ugliest Sweater Award | $1,000 | "most gloriously tacky agent anyone builds: interface, design, concept" |
| Partner — Box | $1,500 | |
| Partner — Pinecone | Apple AirPods Pro 3 | |
| Partner — WorkOS | M5Stack StopWatch | |
| Partner — Deepgram | Deepgram Startup Program | 입학 허가(acceptance) |
| 상위 100팀 | 한정판 스티커 | "Special challenge winners get credits and more." |

> 참고: 본문 표기의 "$2,500/$1,500/$1,000 + Box $1,500"는 공식 페이지와 일치한다. 상금 지급 방식·세금은 페이지에 미기재.

---

## 3. 계정·카드·요금 (fly.io/pricing 실측, 2026-12-25)

| 항목 | 사실 |
| --- | --- |
| Free 플랜 | `$0/mo`, "includes $5 of usage", **3 Machines · 3 Sprites · 1 user**, "Card required for the monthly $5." |
| 카드 없이 시작 | FAQ: "Not to start: you get **$1 of welcome credit** without one. The Free plan's $5 every month starts once you add a card, and one card can put one organization on Free." |
| $5 소진 시 | "you move to Developer and keep running" (Developer: $0/mo + 사용량 과금, 상한 없음) |
| Sprites 과금 | CPU 누적 $0.0385/CPU-hour · 메모리 실사용 $0.021875/GiB-hour · hot storage $0.000683/GiB-hour($0.50/GiB-월, 깨어 있을 때) · cold storage $0.000027/GiB-hour($0.02/GiB-월, 삭제 전까지) |
| 크기 | 기본 8 vCPU · 8 GB RAM · 100 GB 디스크, 최대 16 vCPU · 32 GB RAM · durable root disk 최대 1 TB |
| Free 한도 | Sprite **3개**(실행 여부 무관) · create 10/분 · running Sprite 100(Developer) |
| 비용 예시 | 5 GiB Sprite가 한 달 내내 잠들어 있으면 cold storage만 **$0.10** — 하루 한 번 잠깐 깨서 도는 개인 에이전트는 **$1 웰컴 크레딧으로도 충분할 가능성이 높다**(계산 근거, 실측 아님) |

**판단**: 규정상 필요한 것은 Fly.io **계정**뿐이고, 가입 자체는 카드 없이 가능. 다만 매월 $5 Free 크레딧을 쓰려면 카드 등록이 필요하며, 그 결정(카드 등록)은 사용자 몫으로 남긴다.

---

## 4. Sprite · 커넥터 · 배포 메커니즘 (docs.fly.io 실측)

- **Sprite**: "hardware-isolated Linux computer"; 디스크는 sleep·restart 후에도 남고 다음 명령·HTTP 요청에 파일 그대로 깨어난다. `destroy`하면 사라진다.
- **Sprites 2**(현행): Sprites 미사용 조직은 자동으로 Sprites 2. **리전은 버지니아(iad) 한 곳**. per-service URL, 자동화(cron), 체크포인트/포크, scoped token, egress policy 제공. flyctl **v0.5.34+** 필요.
- **사전 설치 코딩 에이전트 9종**: Claude Code, Codex, Gemini CLI, Antigravity, Cursor, Copilot, Grok, Muse, Pi (모델 구독은 지참).
- **커넥터 게이트웨이** (핵심):
  - Sprites 2: `http://sprite.internal/v1/gateway/<provider>/<connection_id>/<path>`
  - Sprites 1: `https://api.sprites.dev/v1/gateway/<provider>/<connection_id>/<path>`
  - **`Authorization` 헤더 없음** — 게이트웨이가 호출한 Sprite 신원을 확인하고 저장된 자격증명을 대신 붙인다.
  - **Sprite 안에서만 호출 가능** ("Gateway calls must originate from inside a running Sprite, not from your laptop or CI" → 401).
  - 접근 정책은 기본 거부(deny-by-default): name prefix / Sprite label / allow-all, 경로 allow·block 목록(API 전용).
  - 발견: `GET http://sprite.internal/v1/gateway/list` 또는 `sprite-env connectors find <provider>` / `fly sprites connectors find <provider> -s <sprite> --json`.
- **커넥터 목록(일부)**: GitHub(OAuth) · OpenRouter(BYOK 또는 managed) · **AgentMail**(API key · BYOK, "Send and receive email from a Sprite without exposing your AgentMail key") · Box(OAuth) · Airtable · Slack 등. 문서: "You now have 45 more to pick from" (뉴스레터 인용).
  - AgentMail 경로: `POST /v0/inboxes/{inbox_id}/messages/send`, `GET /v0/inboxes/{inbox_id}/messages?limit=N`. 커뮤니티 제보(11/27)에서 webhook·`=` 포함 id·첨부가 막혔다가 12/01 수정됨. webhook은 단일 inbox에 한해 POST 허용.
- **자동화(Automations, Sprites 2)**: cron + 타임존; 잠든 Sprite를 깨워 명령 실행 후 `--after sleep_if_woken`으로 다시 재움. 예:
  `fly sprites automations create -o <org> <sprite> <name> --cron '0 9 * * *' --timezone Asia/Seoul --exec --after sleep_if_woken --timeout 5m -- /bin/sh -c '...'`
  즉시 시험: `fly sprites automations run -o <org> <sprite> <name>` (202 = 시작됨, 결과는 get으로 확인).
- **서비스 URL**: `fly sprites services register -o <org> -s <sprite> http --port 8080 -- <cmd>` → `https://http--<sprite>--default--<org>.sprites.app/`. 기본 비공개(조직 관리자), 공개는 `fly sprites config update -o <org> <sprite> --url-auth public`.
- **체크포인트**: `fly sprites checkpoint create -o <org> -s <sprite> --comment "..."` → `fly sprites restore -o <org> -s <sprite> v1`. 파일시스템 전체 스냅샷(프로세스는 아님). 한도: 체크포인트·복원·포크 30회/분, 체크포인트 100개 보관.
- **파일 전송**: `fly sprites file push -o <org> -s <sprite> ./x.tar /tmp/x.tar` — flyctl/HTTP API로 올린 파일은 **root 소유**가 되므로 `sudo chown -R sprite:sprite` 필요.
- **exec 시간 제한**: SSH/HTTP API는 기본 30초(최대 600초), flyctl은 `--timeout` 지정 가능.

---

## 5. 마감 시각 환산 (PST = UTC-8, KST = UTC+9)

| 시점 | PST | KST |
| --- | --- | --- |
| Hack-mas 시작 | 2026-12-26 00:00 | **2026-12-26 17:00** |
| 제출 마감 | 2027-01-01 23:59 | **2027-01-02 16:59** (≈17:00) |
| 수상 발표 | 2027-01-04 ~ 01-07 (이메일) | 동일 |

→ "built during Hack-mas"를 지키려면 **공개 저장소 첫 커밋·데모 영상 녹화·공개 게시·제출 모두 2026-12-26 17:00 KST 이후**에 한다. (이 작업의 로컬 스캐폴드는 그 전 준비물이며 공개하지 않는다.)

---

## 6. 아직 확정되지 않은 것 (재확인 필요)

1. **제출 폼 링크**: 2026-12-25 03:00 KST 현재 `fly.io/hackmas/`·`hackmas.md`에 폼 URL이 없다("Starting Dec 26th, send us a link...", 가입 링크 `fly.io/app/sign-up?s=hackmas`만 존재). 뉴스레터 문구는 "The Hack-mas page has the rules and the submission link" → **12/26에 페이지 재확인**.
2. **매일 새 파트너·챌린지**: 12/26부터 매일 공개. Box($1,500)·Pinecone·WorkOS·Deepgram 챌린지의 세부 조건은 공개 시점에 확인.
3. **심사 기준/가중치**: 공개된 바 없음. 영상 데모는 "bonus points"이며 "실제 점수에는 영향 없다"고 명시.
4. **Free 플랜에서 managed OpenRouter 커넥터 사용 가능 여부**, **AgentMail 커넥터의 조직별 롤아웃 여부**("Available providers can vary by organization during rollout").
5. **게이트웨이 list 응답의 정확한 JSON 스키마**: 문서에 `connections` / `restricted` / `available`, `gateway_base_url`·`usage_snippet`·`setup_url`·`request_scopes_url` 언급. 필드명은 문서 기반으로 방어적으로 파싱한다.
6. 상금 지급 방식·세무 처리(페이지 미기재).

---

## 7. 재검증 방법 (읽기 전용)

```bash
curl -sL https://fly.io/hackmas.md | sed -n '1,200p'        # 규칙·상금·FAQ 원문
curl -sL https://fly.io/pricing/ | grep -i -A3 "Free plan\|credit card"   # 카드·크레딧
# 12/26 이후: page HTML에서 submit 링크/폼 확인
curl -sL https://fly.io/hackmas/ | grep -oE 'href="[^"]+"' | sort -u
```
