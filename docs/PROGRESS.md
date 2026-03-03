# GeekNews Daily Podcast Bot — 진행 상황

## Step 1: 프로젝트 초기화 ✅
- [x] 디렉토리 구조 생성
- [x] `requirements.txt` 작성
- [x] `.gitignore` 작성
- [x] `.env.example` 작성
- [x] `src/__init__.py` 작성

## Step 2: `src/scraper.py` — GeekNews 스크래핑 ✅
- [x] GeekNews HTML 구조 분석 (`div.topic_row` 기반 테이블)
- [x] 스크래퍼 구현 (제목, 설명, 포인트, 링크 추출)

## Step 3: `src/script_generator.py` — 팟캐스트 스크립트 생성 ✅
- [x] google-genai API 연동 (`genai.Client` + `generate_content`)
- [x] 프롬프트 설계 및 구현 (gemini-2.5-flash, temperature=0.7)

## Step 4: `src/tts.py` — Edge TTS 음성 합성 ✅
- [x] Edge TTS 연동 (`ko-KR-SunHiNeural`, rate `-5%`)
- [x] MP3 생성 로직 (async)

## Step 5: `src/telegram_sender.py` — 텔레그램 전송 ✅
- [x] python-telegram-bot 연동 (`bot.send_audio`)
- [x] 오디오 + 캡션 전송 (1024자 제한 처리)

## Step 6: `main.py` — 오케스트레이터 ✅
- [x] 파이프라인 통합 (scrape → script → tts → telegram)

## Step 7: GitHub Actions 워크플로우 ✅
- [x] `daily_podcast.yml` 작성 (UTC 23:00 = KST 08:00, workflow_dispatch)

## 다음 단계
- [ ] `.env` 파일에 실제 API 키 설정 후 `python main.py`로 로컬 테스트
- [ ] GitHub repo 생성 → Secrets 설정 → workflow_dispatch로 클라우드 테스트
