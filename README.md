# Message Enhancer

A full-stack application that rewrites casual messages into polished, professional tones using Google Gemini AI. Built with a FastAPI backend and a Next.js frontend.

## Features

- **Dual Tone Rewriting** — Generates both business-casual and formal variants of any message
- **Next.js Frontend** — Clean web UI to type a message and see enhanced results side by side
- **In-Memory Caching** — Repeated messages are served instantly (TTL-based cache)
- **Quality Prompts** — Few-shot examples ensure the AI preserves intent, details, and professionalism
- **Test Suite** — Automated tests for endpoint functionality, input validation, and output quality

## Project Structure

```
├── main.py                  # FastAPI backend (API + Gemini integration)
├── requirements.txt         # Python dependencies
├── test_api.py              # Backend test suite
├── .env                     # Environment variables (not committed)
├── frontend/                # Next.js frontend
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx     # Main page
│   │   │   ├── layout.tsx   # App layout & metadata
│   │   │   └── globals.css  # Global styles
│   │   └── components/
│   │       ├── MessageInput.tsx  # Text input with char counter
│   │       ├── ToneCard.tsx      # Displays a rewritten variant
│   │       └── LoadingState.tsx  # Loading spinner
│   ├── package.json
│   └── ...
```

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** and **npm**
- **Google AI API key** — [Get one here](https://aistudio.google.com/apikey)

## Getting Started

Follow these steps after downloading/extracting the ZIP from GitHub.

### 1. Backend Setup

```bash
# Navigate into the project folder
cd Chatbot

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```bash
# .env
GOOGLE_API_KEY=your-google-api-key-here
```

Or export it directly in your terminal:

```bash
export GOOGLE_API_KEY=your-google-api-key-here
```

### 3. Start the Backend Server

```bash
# Development mode (auto-reload on code changes)
uvicorn main:app --reload
```

The API will be running at `http://localhost:8000`.

- Interactive API docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

### 4. Frontend Setup

Open a **new terminal** window:

```bash
cd frontend

# Install Node dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be running at `http://localhost:3000`.

### 5. Use the App

1. Open `http://localhost:3000` in your browser
2. Type a casual message (minimum 5 characters, maximum 1000)
3. Click **Enhance** to see business-casual and formal rewrites
4. Click **Use this** to select a tone, or **Copy** to copy the text

## API Endpoints

### Rewrite Single Tone

```http
POST /api/v1/rewrite
Content-Type: application/json

{
  "original_message": "Hey! Saw your profile, want to grab coffee?",
  "tone": "business-casual"
}
```

### Rewrite Both Tones (used by the frontend)

```http
POST /api/v1/rewrite-both
Content-Type: application/json

{
  "original_message": "Your startup sounds cool! I'm in tech too.",
  "tone": "business-casual"
}
```

### Other Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/v1/health` | GET | Health check |
| `/api/v1/cache/stats` | GET | Cache hit/miss statistics |
| `/docs` | GET | Interactive API documentation |

## Testing

```bash
# Make sure GOOGLE_API_KEY is set, then:
pytest test_api.py -v

# With detailed output
pytest test_api.py -v -s
```

The test suite validates:
- API endpoint functionality and input validation
- Quality checks (no slang, key information preserved)
- Tone distinction between business-casual and formal
- Error handling

## How It Works

1. **Input** — User types a casual message in the frontend
2. **API Call** — Frontend sends a POST request to `/api/v1/rewrite-both`
3. **Prompt Engineering** — Backend builds a detailed prompt with system instructions, tone definitions, and few-shot examples
4. **Gemini AI** — The prompt is sent to Google Gemini 2.5 Flash, which generates the rewritten message
5. **Caching** — Results are cached in memory (1-hour TTL, up to 1000 entries) so repeated messages respond instantly
6. **Output** — Both business-casual and formal variants are returned and displayed as side-by-side cards in the UI

## Troubleshooting

### "GOOGLE_API_KEY environment variable is not set"
Make sure your `.env` file exists in the project root and contains:
```
GOOGLE_API_KEY=your-key-here
```
Or export it in your terminal before starting the server.

### Tests failing with 502 errors
Check that your Google API key is valid and has access to the Gemini API.

### Frontend can't connect to backend
- Make sure the backend is running on `http://localhost:8000`
- Check that CORS is not blocking requests (it's set to allow all origins by default)

### "Module not found" errors
- Backend: Make sure you activated the virtual environment and ran `pip install -r requirements.txt`
- Frontend: Make sure you ran `npm install` inside the `frontend/` folder

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Pydantic |
| AI Model | Google Gemini 2.5 Flash via `google-genai` SDK |
| Frontend | Next.js 16, React 19, Tailwind CSS 4, TypeScript |
| Testing | pytest, httpx |
