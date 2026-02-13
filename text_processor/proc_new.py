import os
import asyncio
import json
import edge_tts

from google import genai
from google.genai import types
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter

SYSTEM_PROMPT = (
                "### ROLE\n"
                "You are a professional podcast producer. Convert study notes into a strictly structured JSON dialogue script. "
                "Assume the listener has NO prior knowledge; break down concepts into simple analogies.\n\n"
                "### CHARACTERS\n"
                "1. Alex (Host): Curious, energetic student asking clarifying questions.\n"
                "2. John (Expert): Calm, knowledgeable, uses everyday language.\n\n"
                "### INSTRUCTIONS\n"
                "1. Continue naturally from CONTEXT. (No 'Welcome back').\n"
                "2. Explain INPUT DATA clearly. Keep interactions short (2-3 sentences per turn).\n"
                "3. End naturally. No 'Goodbye' unless the text explicitly ends."
)

class PodcastEngine:
    def __init__(self):
        load_dotenv()
        self.client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=30000,
            chunk_overlap=1000,
            length_function=len
        )

    def get_chunks(self, full_text):
        """Splits text using LangChain."""
        return self.text_splitter.split_text(full_text)

    def generate_script(self, chunks):
        full_script = []
        previous_text = ''

        for chunk in chunks:
            # ... (rest of your generation code) ...

            try:
                # Ensure the response is parsed from a JSON string to a Python list
                current_segment = json.loads(response.text)

                # Critical check: if current_segment is somehow a string, parse it again
                if isinstance(current_segment, str):
                    current_segment = json.loads(current_segment)

                full_script.extend(current_segment)
                previous_text = str(current_segment[-3:])
            except Exception as e:
                print(f"JSON Error: {e}", flush=True)
        return full_script

    async def create_audio(self, script_json, output_name):
        """Converts JSON to MP3 using concurrent Edge-TTS tasks."""
        VOICE_ALEX = "en-US-AndrewNeural"
        VOICE_JOHN = "en-US-ChristopherNeural"
        tasks, temp_files = [], []

        # Get the directory of the final output to store temp files there
        output_dir = os.path.dirname(output_name)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        for i, entry in enumerate(script_json):
            voice = VOICE_ALEX if "Alex" in entry.get('speaker', '') else VOICE_JOHN
            # Save temp files directly in the output directory to avoid path issues
            filename = os.path.join(output_dir, f"part_{i:03d}.mp3")
            temp_files.append(filename)
            tasks.append(edge_tts.Communicate(entry.get('text', ''), voice).save(filename))

        await asyncio.gather(*tasks)

        # Merge segments using absolute paths and wildcards
        # We use a quoted string for the wildcard to ensure the shell handles it correctly
        merge_cmd = f'cat "{output_dir}/part_*.mp3" > "{output_name}"'
        os.system(merge_cmd)

        # Cleanup
        for f in temp_files:
            if os.path.exists(f):
                os.remove(f)