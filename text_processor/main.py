import os
import asyncio
import edge_tts
import google.generativeai as genai
from PyPDF2 import PdfReader
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def extract_text(pdf_path):
    reader = PdfReader(pdf_path)
    return "".join([page.extract_text() for page in reader.pages])

def generate_script(text):
    model = genai.GenerativeModel('gemini-2.5-flash')
    prompt = (
        "Convert these notes into a natural 2-person dialogue. "
        "IMPORTANT: Only use the labels ALEX: and SAM: to show who is speaking. "
        "Do not include stage directions or intros. Just the conversation.\n\n" + text[:15000]
    )
    return model.generate_content(prompt).text

async def create_podcast_audio(script_text):
    lines = script_text.strip().split('\n')

    # High-quality Neural voices
    VOICE_ALEX = "en-US-AndrewNeural" # Male, natural
    VOICE_SAM = "en-US-AvaNeural"     # Female, natural

    combined_tasks = []

    # Process lines and strip labels
    for i, line in enumerate(lines):
        if not line.strip(): continue

        if line.startswith("ALEX:"):
            # Clean the text so the AI doesn't SAY "Alex"
            clean_text = line.replace("ALEX:", "").strip()
            voice = VOICE_ALEX
        elif line.startswith("SAM:"):
            clean_text = line.replace("SAM:", "").strip()
            voice = VOICE_SAM
        else:
            continue

        # Create a temp file for each line to preserve the dialogue flow
        filename = f"part_{i:03d}.mp3"
        communicate = edge_tts.Communicate(clean_text, voice)
        combined_tasks.append(communicate.save(filename))

    print(f"Generating {len(combined_tasks)} high-quality audio segments...")
    await asyncio.gather(*combined_tasks)

    # Combine them (simple way using shell command)
    os.system("cat part_*.mp3 > final_podcast.mp3")
    # Cleanup temp files
    os.system("rm part_*.mp3")
    print("Success! 'final_podcast.mp3' is ready and sounds much more human.")

if __name__ == "__main__":
    # PDF_NAME = "content/notes.pdf"
    # raw_content = extract_text(PDF_NAME)
    # script = generate_script(raw_content)

    content = ''

    name = 'Chapter-5.1-counting methods.mp3_script'
    with open(f'text_processor/outputs/{name}.txt', 'r') as file:
        content = file.read()

    # Run the async audio generator
    asyncio.run(create_podcast_audio(content))