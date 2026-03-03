import edge_tts

VOICE = "ko-KR-SunHiNeural"
RATE = "-5%"


async def generate_audio(text: str, output_path: str) -> None:
    """Convert Korean text to an MP3 file using edge-tts."""
    communicate = edge_tts.Communicate(text, VOICE, rate=RATE)
    await communicate.save(output_path)
