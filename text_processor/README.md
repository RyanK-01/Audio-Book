# Project-Hub: AI-Powered Podcast Script Generator

A Python tool that converts study materials (PDFs, Word documents, and text files) into engaging podcast dialogue scripts using Google's Gemini API.

## Overview

This project automates the creation of educational podcast scripts by:
1. **Extracting text** from multiple file formats (PDF, DOCX, TXT)
2. **Chunking** the text into manageable pieces
3. **Generating dialogue** between two characters (Alex and John) using Gemini AI
4. **Outputting JSON** formatted podcast scripts

## Project Structure

```
Project-Hub/
├── file_loader.py      # File parsing and text extraction
├── processer.py        # Text chunking and Gemini API integration
├── local.env           # API credentials (keep private)
├── README.md           # This file
└── Adobe_sample.pdf    # Sample input file
```

## Files Description

### `file_loader.py`
Handles file type detection and text extraction:

- **`detect_file_type(file_name)`**: Automatically detects file type and calls appropriate loader
- **`WordLoader`**: Extracts paragraphs from .docx files
- **`TxtLoader`**: Reads plain text files with encoding fallback
- **`WpdfLoader`**: Extracts text from wide-format PDFs (slides)
- **`HpdfLoader`**: Extracts text from tall-format PDFs (documents)

All loaders return: `[{'page': 'PageX', 'text': '...'}, ...]`

### `processer.py`
Core processing pipeline:

- **`TextProcessor.__init__()`**: Initializes Gemini client and text splitter
- **`get_chunk(full_text)`**: Splits text into 50KB chunks with 1KB overlap
- **`generate_script(chunks)`**: Generates podcast dialogue for each chunk using Gemini API

Output format:
```json
[
  {"speaker": "Alex", "text": "Question here?"},
  {"speaker": "John", "text": "Answer here..."}
]
```

## Setup Instructions

### 1. Install Dependencies
```bash
pip install google-genai python-dotenv PyPDF2 python-docx langchain-text-splitters
```

### 2. Configure API Key
Create `local.env` in the project root:
```
GEMINI_API_KEY=your_api_key_here
```

Add to `.gitignore` to prevent accidental commits:
```
local.env
.env
```

### 3. Run the Program
```bash
python processer.py
```

## How It Works

1. **File Loading**: `detect_file_type()` identifies the file format and extracts text
2. **Text Combination**: All extracted pages are joined into a single string
3. **Chunking**: Text is split into 50KB chunks (with 1KB overlap for context)
4. **Script Generation**: Each chunk is sent to Gemini with a system prompt defining:
   - Two characters: Alex (curious student) and John (knowledgeable expert)
   - Beginner-friendly dialogue
   - JSON output format
5. **Output**: JSON array of speaker/text pairs representing the podcast dialogue

## Key Features

- **Multi-format support**: Works with PDF, DOCX, and TXT files
- **Smart PDF detection**: Differentiates between slides and documents
- **Context preservation**: Passes previous dialogue to maintain conversation continuity
- **Error handling**: Skips corrupted pages and handles encoding issues
- **Configurable chunking**: Adjust chunk size and overlap in `TextProcessor`

## Example Usage

```python
from processer import TextProcessor
from file_loader import detect_file_type

# Load and process a file
processor = TextProcessor()
file_data = detect_file_type('your_document.pdf')

# Combine text
full_text = '\n'.join([item['text'] for item in file_data])

# Split into chunks
chunks = processor.get_chunk(full_text)

# Generate podcast script
script = processor.generate_script(chunks)

# Output as JSON
import json
print(json.dumps(script, indent=2))
```

## Dependencies

- `google-genai`: Gemini API client
- `python-dotenv`: Environment variable management
- `PyPDF2`: PDF text extraction
- `python-docx`: Word document parsing
- `langchain-text-splitters`: Text chunking utility

## Common Issues

| Issue | Solution |
|-------|----------|
| `429 RESOURCE_EXHAUSTED` | API quota exceeded; wait or switch to different model |
| `404 NOT_FOUND` | Model name incorrect; run `client.models.list()` to see available models |
| `FileNotFoundError` | Check file path and ensure file exists |
| API key missing | Ensure `GEMINI_API_KEY` is set in `local.env` |

## Future Improvements

- Add support for more file formats (PPT, HTML)
- Implement caching for repeated content
- Add audio generation from podcast script
- Support for multiple language outputs
- Custom character definitions
- Output to multiple formats (XML, CSV)