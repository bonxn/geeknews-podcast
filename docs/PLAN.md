# GeekNews Daily Podcast Bot — 구현 계획

## Context

GeekNews(news.hada.io)의 인기 상위 5개 기술 뉴스를 매일 아침 한국어 팟캐스트로 만들어 텔레그램으로 전송하는 개인용 서비스. 브레인스토밍에서 확정된 요구사항을 바탕으로 구현한다.

## 프로젝트 위치

`/Users/jaybong/Desktop/Claude Code/geeknews-podcast/`

## 파일 구조

```
geeknews-podcast/
├── .github/
│   └── workflows/
│       └── daily_podcast.yml    # GitHub Actions cron (08:00 KST)
├── src/
│   ├── __init__.py
│   ├── scraper.py               # GeekNews HTML 스크래핑
│   ├── script_generator.py      # Gemini로 팟캐스트 스크립트 생성
│   ├── tts.py                   # Edge TTS → MP3 변환
│   └── telegram_sender.py       # 텔레그램 오디오 전송
├── main.py                      # 오케스트레이터
├── requirements.txt
├── .env.example                 # 환경변수 템플릿
└── .gitignore
```

## 구현 단계

### Step 1: 프로젝트 초기화
- 디렉토리 생성
- `requirements.txt` 작성
- `.gitignore` 작성
- `.env.example` 작성

### Step 2: `src/scraper.py` — GeekNews 스크래핑

**핵심 로직:**
- `requests.get("https://news.hada.io/")` → HTML 파싱
- RSS에는 포인트 데이터가 없으므로 HTML 직접 스크래핑
- 테이블 기반 레이아웃에서 각 아티클 추출
- 프론트 페이지는 이미 랭킹 알고리즘으로 정렬되어 있으므로 상위 5개를 그대로 사용
- 반환: `list[dict]` (title, description, points, link)

### Step 3: `src/script_generator.py` — 팟캐스트 스크립트 생성

**핵심 로직:**
- `google-genai` 패키지 사용 (구 `google-generativeai`는 deprecated)
- 모델: `gemini-2.5-flash` (무료 티어: 10 RPM, 250 RPD)
- 프롬프트: 5개 아티클 데이터를 주고 팟캐스트 진행자 스타일의 한국어 스크립트 생성
- 인트로 → 각 뉴스 핵심 요약 → 아웃트로 구성
- temperature: 0.7 (자연스러운 톤)

### Step 4: `src/tts.py` — Edge TTS 음성 합성

**핵심 로직:**
- `edge-tts` 패키지 (무료, API 키 불필요)
- 음성: `ko-KR-SunHiNeural` (한국어 여성, 자연스러운 톤)
- rate: `-5%` (약간 느리게, 팟캐스트 느낌)
- async 필수 (`edge_tts.Communicate.save()`)
- 출력: MP3 파일

### Step 5: `src/telegram_sender.py` — 텔레그램 전송

**핵심 로직:**
- `python-telegram-bot` v21+ (async)
- `bot.send_audio()` 사용 (음악 플레이어 UI로 표시)
- title: "GeekNews 데일리 팟캐스트 - {날짜}"
- caption: 아티클 목록 + 링크 (텍스트로 함께 전송)
- 오디오 파일 + 텍스트 캡션 동시 전송

### Step 6: `main.py` — 오케스트레이터

```python
async def main():
    articles = scrape_geeknews(top_n=5)
    script = generate_podcast_script(articles)
    await generate_audio(script, "podcast.mp3")
    await send_to_telegram("podcast.mp3", articles)
```

- 전체 파이프라인을 `asyncio.run()`으로 실행
- 환경변수: `GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`

### Step 7: `.github/workflows/daily_podcast.yml` — 자동화

- cron: `0 23 * * *` (UTC 23:00 = KST 08:00)
- `workflow_dispatch` 추가 (수동 테스트용)
- Python 3.12 + pip install
- Secrets: `GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`

## 기술적 주의사항

1. **`google-genai` 사용** — `google-generativeai`는 deprecated
2. **`gemini-2.5-flash` 모델** — `gemini-2.0-flash`는 2026.03.03 retired
3. **edge-tts, python-telegram-bot 모두 async** — `asyncio.run()` 필수
4. **텔레그램 오디오 파일 50MB 제한** — 3~5분 MP3라면 문제없음
5. **GitHub Actions cron 지연** — 최대 15~30분 지연 가능, 일일 작업이라 무관

## 예상 비용: $0/월

| 구성 요소 | 비용 |
|----------|------|
| Gemini 2.5 Flash (1회/일) | 무료 |
| Edge TTS | 무료 |
| Telegram Bot API | 무료 |
| GitHub Actions (public repo) | 무료 |

## 검증 계획

1. **로컬 테스트**: `python main.py`로 전체 파이프라인 실행 (환경변수를 `.env`에 설정)
2. **단계별 확인**:
   - scraper: 5개 아티클이 정상 추출되는지
   - script_generator: 한국어 스크립트가 자연스러운지
   - tts: MP3 파일이 정상 생성되고 재생 가능한지
   - telegram: 텔레그램으로 오디오 + 캡션이 도착하는지
3. **GitHub Actions**: `workflow_dispatch`로 수동 트리거하여 클라우드 환경에서 정상 동작 확인
