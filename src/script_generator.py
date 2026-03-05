import os
from datetime import datetime

from google import genai
from google.genai import types


def generate_podcast_script(articles: list[dict]) -> str:
    today = datetime.now().strftime("%Y년 %m월 %d일")

    articles_text = ""
    for i, article in enumerate(articles, 1):
        articles_text += (
            f"{i}. 제목: {article['title']}\n"
            f"   설명: {article['description']}\n"
            f"   포인트: {article['points']}\n"
            f"   링크: {article['link']}\n"
        )
        if article.get("content"):
            articles_text += f"   원문 내용:\n{article['content']}\n"
        articles_text += "\n"

    prompt = f"""당신은 IT/기술 뉴스 팟캐스트 진행자입니다.
아래 GeekNews 기사 목록을 바탕으로 한국어 팟캐스트 스크립트를 작성해 주세요.

오늘 날짜: {today}

기사 목록:
{articles_text}

스크립트 작성 규칙:
- 간단한 인사와 오늘 날짜 소개로 시작
- 각 뉴스는 2~3문장으로 핵심만 전달
- 원문 내용이 제공된 경우, 핵심 내용을 반영하여 더 깊이 있는 설명을 제공
- 뉴스 간 자연스러운 전환 멘트
- 마지막에 짧은 마무리 인사
- 전체 분량: 읽는 데 3~5분 정도
"""

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.7),
    )

    return response.text
