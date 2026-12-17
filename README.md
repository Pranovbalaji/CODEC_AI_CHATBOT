# AI-Powered Student Support Chatbot

An NLP-based student support chatbot developed using Python, Flask, NLTK, Scikit-learn, and SQLite. The application identifies user questions, provides relevant predefined responses, handles basic contextual follow-ups, and stores conversation history.

## Features

- **Natural Language Processing:** Text preprocessing using NLTK tokenization and stemming.
- **Intent Recognition:** TF-IDF vectorization and cosine similarity to identify user intents.
- **Contextual Responses:** Understands selected follow-up questions using the previous conversation topic.
- **Conversation History:** Stores user messages and chatbot responses in SQLite.
- **Web Interface:** Responsive chatbot interface built with HTML, CSS, and JavaScript.
- **REST API:** Flask endpoints for messaging, health checks, history retrieval, and history deletion.
- **Input Validation:** Handles empty, invalid, and oversized messages.
- **Session Isolation:** Separates conversations by browser session.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| Flask | Backend web framework |
| NLTK | Tokenization and stemming |
| Scikit-learn | TF-IDF and cosine similarity |
| SQLite | Conversation storage |
| HTML | Webpage structure |
| CSS | Interface styling |
| JavaScript | Chat functionality |

## Project Structure

```text
CODEC_AI_CHATBOT/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── chatbot/
│   ├── __init__.py
│   ├── nlp_engine.py
│   └── database.py
│
├── data/
│   └── intents.json
│
├── database/
│   └── chatbot.db
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── chat.js
│
└── tests/
    └── test_app.py
```

The SQLite database is generated automatically when the application starts.

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CODEC_AI_CHATBOT
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

### 6. Open the chatbot

Visit:

```text
http://127.0.0.1:5000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Check backend status |
| POST | `/api/chat` | Send a message |
| GET | `/api/history` | Retrieve conversation history |
| DELETE | `/api/history` | Clear conversation history |

### Example Chat API Request

```json
{
    "message": "What is Python?"
}
```

### Example Response

```json
{
    "success": true,
    "intent": "python",
    "confidence": 1.0,
    "reply": "Python is a high-level, interpreted programming language known for its readable syntax and extensive libraries."
}
```

## NLP Workflow

1. Receive user input.
2. Convert text to lowercase and tokenize it.
3. Remove selected stop words.
4. Apply stemming using NLTK.
5. Convert the text into TF-IDF vectors.
6. Calculate cosine similarity against predefined training patterns.
7. Identify the closest matching intent.
8. Generate a corresponding chatbot response.
9. Store the conversation in SQLite.

For selected follow-up questions, the chatbot also uses the previous conversation intent to provide contextual responses.

## Database

The application uses SQLite to maintain conversation records.

Stored information includes:

- Message ID
- Session ID
- Message role (user or assistant)
- Message content
- Detected intent
- Confidence score
- Message timestamp

## Running Automated Tests

Execute:

```bash
python -m unittest discover -s tests -v
```

The current test suite contains 12 tests covering:

- Backend health endpoint
- Python question recognition
- NLP question recognition
- Flask question recognition
- Project recommendation intent
- Unknown question handling
- Contextual follow-ups
- Conversation history
- Empty input validation
- Invalid input types
- Message length validation
- Session isolation

**Verified result:** 12 tests passed.

## Project Limitations

- Responses are selected from a predefined knowledge base.
- The chatbot does not generate unrestricted answers using a large language model.
- Contextual understanding is limited to selected follow-up phrases.
- The application is currently designed for local development and requires production deployment configuration before public hosting.

## Future Enhancements

- Expand the chatbot knowledge base.
- Add more advanced semantic understanding.
- Integrate a transformer-based language model.
- Add administrator controls for managing FAQ data.
- Implement user feedback and response evaluation.
- Deploy the application to a production hosting platform.

## Author

**Name:** Thangaprabu .S

**Internship:** Python Developer Intern

**Organization:** Codec Technologies

**Project:** AI-Powered Chatbot

---

Developed as part of the Codec Technologies Python Developer Internship.