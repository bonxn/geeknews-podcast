import os
from datetime import datetime

from telegram import Bot


async def send_to_telegram(audio_path: str, articles: list[dict]) -> None:
    bot = Bot(token=os.environ["TELEGRAM_BOT_TOKEN"])
    chat_id = os.environ["TELEGRAM_CHAT_ID"]

    today = datetime.now().strftime("%Y.%m.%d")
    title = f"GeekNews 데일리 팟캐스트 - {today}"
    caption = _build_caption(articles)

    with open(audio_path, "rb") as audio:
        await bot.send_audio(
            chat_id=chat_id,
            audio=audio,
            title=title,
            caption=caption,
        )


def _build_caption(articles: list[dict]) -> str:
    max_len = 1024
    lines: list[str] = []

    for i, article in enumerate(articles, start=1):
        line = f"{i}. {article['title']}\n{article['link']}"
        candidate = "\n".join(lines + [line])
        if len(candidate) > max_len:
            # 잘린 경우 말줄임 표시 추가
            remaining = len(articles) - len(lines)
            if remaining > 0:
                suffix = f"\n... 외 {remaining}개"
                if len("\n".join(lines) + suffix) <= max_len:
                    lines.append(suffix.lstrip("\n"))
            break
        lines.append(line)

    return "\n".join(lines)
