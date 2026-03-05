import asyncio
import os
import tempfile

from src.scraper import scrape_geeknews
from src.script_generator import generate_podcast_script
from src.tts import generate_audio
from src.telegram_sender import send_to_telegram


async def main():
    audio_path = os.path.join(tempfile.gettempdir(), "geeknews_podcast.mp3")

    try:
        print("1/4 GeekNews 스크래핑...")
        articles = scrape_geeknews(top_n=5)
        if not articles:
            print("경고: 스크래핑 결과가 0건입니다. 종료합니다.")
            return
        for i, a in enumerate(articles, 1):
            print(f"  {i}. {a['title']} ({a['points']}p)")

        print("2/4 팟캐스트 스크립트 생성...")
        script = generate_podcast_script(articles)
        print(f"  스크립트 길이: {len(script)}자")

        print("3/4 음성 합성...")
        await generate_audio(script, audio_path)
        size_mb = os.path.getsize(audio_path) / (1024 * 1024)
        print(f"  파일 크기: {size_mb:.1f}MB")

        print("4/4 텔레그램 전송...")
        await send_to_telegram(audio_path, articles)
        print("완료!")
    except Exception as e:
        print(f"오류 발생: {e}")
        raise
    finally:
        if os.path.exists(audio_path):
            os.remove(audio_path)


if __name__ == "__main__":
    asyncio.run(main())
