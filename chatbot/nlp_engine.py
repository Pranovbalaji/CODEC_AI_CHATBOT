import json
import random
import re
from pathlib import Path

from nltk.tokenize import TweetTokenizer
from nltk.stem import PorterStemmer

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ChatbotNLP:
    """NLP engine with intent matching and conversational context."""

    def __init__(self, confidence_threshold=0.22):
        self.project_dir = Path(__file__).resolve().parent.parent
        self.intents_path = self.project_dir / "data" / "intents.json"

        self.confidence_threshold = confidence_threshold

        self.tokenizer = TweetTokenizer()
        self.stemmer = PorterStemmer()

        self.stop_words = {
            "a", "an", "the", "is", "are", "am",
            "to", "of", "in", "on", "at", "for",
            "and", "or", "but", "with", "this",
            "that", "it", "my", "your", "me",
            "how", "what", "why", "when", "where", "who"
        }

        self.intents = []
        self.patterns = []
        self.tags = []
        self.vectorizer = None
        self.pattern_vectors = None

        # Contextual responses for common follow-up questions.
        self.contextual_answers = {
            "python": (
                "Python is used in web development, artificial intelligence, "
                "machine learning, automation and data science. "
                "For example, you can use Python with Flask to build websites "
                "or Scikit-learn to develop machine learning models."
            ),

            "nlp": (
                "NLP commonly involves text preprocessing, tokenization, "
                "stemming, vectorization and language modeling. "
                "Applications include chatbots, sentiment analysis, "
                "translation and text summarization."
            ),

            "flask": (
                "Flask works through routes and request handlers. "
                "You define URL routes, write Python functions to handle "
                "requests and return responses. It can also connect to "
                "databases and frontend interfaces."
            ),

            "database": (
                "SQLite stores structured information in tables containing "
                "rows and columns. Python can interact with SQLite using "
                "the built-in sqlite3 module and SQL queries."
            ),

            "projects": (
                "A good beginner project should solve a small problem. "
                "For example, a To-Do List uses lists and file handling, "
                "a Contact Book uses CRUD operations and SQLite, "
                "and a chatbot uses NLP and text matching."
            ),

            "github": (
                "To publish a Python project, create a GitHub repository, "
                "initialize Git in your project folder, add your files, "
                "commit your changes and push them to the remote repository."
            ),

            "support": (
                "You can describe your issue, share the error message "
                "or provide the relevant code. I can then help identify "
                "the problem and suggest a solution."
            )
        }

        self.follow_up_phrases = {
            "tell me more",
            "explain more",
            "give more details",
            "more details",
            "can you explain more",
            "give me an example",
            "show me an example",
            "example please",
            "give an example",
            "how does that work",
            "why is that",
            "elaborate",
            "continue explaining"
        }

        self._load_intents()
        self._train_model()

    def _load_intents(self):
        """Load chatbot intents from JSON."""

        if not self.intents_path.exists():
            raise FileNotFoundError(
                f"Intent file not found: {self.intents_path}"
            )

        try:
            with self.intents_path.open(
                "r", encoding="utf-8"
            ) as file:
                data = json.load(file)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid JSON in intents.json: {error}"
            ) from error

        self.intents = data.get("intents", [])

        if not isinstance(self.intents, list) or not self.intents:
            raise ValueError("No valid intents were found.")

        for intent in self.intents:

            tag = intent.get("tag")
            patterns = intent.get("patterns", [])
            responses = intent.get("responses", [])

            if not tag or not patterns or not responses:
                raise ValueError(
                    f"Invalid intent configuration: {intent}"
                )

            for pattern in patterns:

                if isinstance(pattern, str) and pattern.strip():
                    self.patterns.append(pattern)
                    self.tags.append(tag)

    def preprocess(self, text):
        """Clean, tokenize and stem user input."""

        if not isinstance(text, str):
            return []

        tokens = self.tokenizer.tokenize(text.lower())

        processed_tokens = []

        for token in tokens:

            token = re.sub(r"[^a-z0-9]", "", token)

            if not token:
                continue

            if token in self.stop_words:
                continue

            processed_tokens.append(
                self.stemmer.stem(token)
            )

        return processed_tokens

    def _train_model(self):
        """Train TF-IDF pattern vectors."""

        if not self.patterns:
            raise ValueError("No training patterns found.")

        self.vectorizer = TfidfVectorizer(
            tokenizer=self.preprocess,
            token_pattern=None,
            lowercase=False,
            ngram_range=(1, 2),
            sublinear_tf=True
        )

        self.pattern_vectors = self.vectorizer.fit_transform(
            self.patterns
        )

    def _normalize_text(self, text):
        """Normalize text for follow-up detection."""

        text = text.lower().strip()
        text = re.sub(r"[^a-z0-9\s]", "", text)

        return " ".join(text.split())

    def _is_follow_up(self, text):
        """Identify contextual follow-up messages."""

        normalized = self._normalize_text(text)

        if normalized in self.follow_up_phrases:
            return True

        return False

    def _contextual_response(self, previous_intent):
        """Return a response based on the previous topic."""

        if previous_intent in self.contextual_answers:

            return self.contextual_answers[previous_intent]

        return (
            "Could you clarify which part you would like me "
            "to explain further?"
        )

    def get_response(self, user_input, previous_intent=None):
        """Generate an intent-based or contextual response."""

        if not isinstance(user_input, str) or not user_input.strip():

            return {
                "tag": "unknown",
                "response": "Please enter a message so I can help you.",
                "confidence": 0.0,
                "matched_pattern": None
            }

        # Check whether the user is continuing the previous topic.
        if (
            previous_intent
            and self._is_follow_up(user_input)
        ):

            return {
                "tag": previous_intent,
                "response": self._contextual_response(
                    previous_intent
                ),
                "confidence": 1.0,
                "matched_pattern": "contextual follow-up"
            }

        query_vector = self.vectorizer.transform(
            [user_input]
        )

        similarities = cosine_similarity(
            query_vector,
            self.pattern_vectors
        ).flatten()

        best_index = similarities.argmax()
        confidence = float(similarities[best_index])

        if confidence < self.confidence_threshold:

            return {
                "tag": "unknown",
                "response": (
                    "I'm sorry, I couldn't understand that question. "
                    "Please try asking about Python, NLP, Flask, "
                    "databases or programming projects."
                ),
                "confidence": round(confidence, 4),
                "matched_pattern": None
            }

        matched_tag = self.tags[best_index]

        matched_intent = next(
            (
                intent for intent in self.intents
                if intent["tag"] == matched_tag
            ),
            None
        )

        if matched_intent is None:
            raise RuntimeError("Matched intent was not found.")

        response = random.choice(
            matched_intent["responses"]
        )

        return {
            "tag": matched_tag,
            "response": response,
            "confidence": round(confidence, 4),
            "matched_pattern": self.patterns[best_index]
        }