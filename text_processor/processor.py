import os
import asyncio
import edge_tts
from google import genai
from google.genai import types
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Using the prompts you preferred
SYSTEM_PROMPT = (
    "Convert these notes into a natural 2-person dialogue. "
    "IMPORTANT: Only use the labels ALEX: and SAM: to show who is speaking. "
    "Do not include stage directions or intros. Just the conversation."
)

class PodcastEngine:
    def __init__(self):
        load_dotenv()
        # Initializing client with your preferred SDK structure
        self.client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=15000,
            chunk_overlap=1000,
            length_function=len
        )

    def get_chunks(self, full_text):
        """Splits text using your LangChain settings."""
        return self.text_splitter.split_text(full_text)

    def generate_script(self, chunks):
        """Generates a plain text script with ALEX: and SAM: labels."""
        full_script_text = ""

        for chunk in chunks:
            # Passing instructions as system_instruction for better model following
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT
                ),
                contents=chunk
            )
            full_script_text += response.text + "\n"

        return full_script_text

    async def create_audio(self, script_text, output_path):
        """Processes plain text line-by-line to generate audio."""
        lines = script_text.strip().split('\n')

        # High-quality Neural voices
        VOICE_ALEX = "en-US-AndrewNeural"
        VOICE_SAM = "en-US-AvaNeural"

        combined_tasks = []
        temp_files = []

        # Process lines and strip labels
        for i, line in enumerate(lines):
            line = line.strip()
            if not line: continue

            if line.startswith("ALEX:"):
                clean_text = line.replace("ALEX:", "").strip()
                voice = VOICE_ALEX
            elif line.startswith("SAM:"):
                clean_text = line.replace("SAM:", "").strip()
                voice = VOICE_SAM
            else:
                # If a line doesn't have a label, we skip it to prevent mono-voice errors
                continue

            filename = os.path.join(output_path, f'part_{i:03d}.mp3')
            temp_files.append(filename)

            communicate = edge_tts.Communicate(clean_text, voice)
            combined_tasks.append(communicate.save(filename))

        print(f"[AUDIO] Generating {len(combined_tasks)} segments...", flush=True)
        await asyncio.gather(*combined_tasks)

        final_mp3 = os.path.join(output_path, 'audio.mp3')
        with open(final_mp3, 'wb') as outfile:
            for f in temp_files:
                with open(f, 'rb') as infile:
                    outfile.write(infile.read())

        # Combine them using the shell command as requested
        # Wrapped output_name in quotes to handle spaces
        # os.system(f'cat {os.path.join(output_path, 'part_*.mp3')} > "{os.path.join(output_path, 'audio.mp3')}"')

        # Cleanup temp files
        for f in temp_files:
            if os.path.exists(f):
                os.remove(f)

        print(f"[SUCCESS] Podcast ready at: {output_path}", flush=True)