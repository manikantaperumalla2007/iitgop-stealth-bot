# Knowledge Base

Drop your study material files here. The bot will search through them when it
can't answer a question directly from the screenshot.

## Supported file types
- `.txt`  — plain text notes
- `.md`   — markdown notes
- `.pdf`  — PDF documents (text-based, not scanned images)

## How it works
1. You press **Alt + S** on a question.
2. The AI tries to answer it directly from the screenshot.
3. If it returns `NO_QUESTION` (can't figure it out), the bot extracts keywords
   from the question text, searches all files in this folder for relevant chunks,
   and feeds that context back to the AI for a second attempt.

## Tips
- Name files descriptively: `C_programming.txt`, `OS_concepts.md`, etc.
- Keep one topic per file for cleaner search results.
- More detail = better answers. Paste full chapter notes, not just headings.
