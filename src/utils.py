import re
import string
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
import nltk
from .logger import log

# Ensure necessary NLTK data is available
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)

class TextPreprocessor:
    """
    Utility class for cleaning and normalizing text for NLP tasks.
    """
    def __init__(self):
        self.stem = PorterStemmer()
        self.stop_words = set(stopwords.words('english'))

    def clean(self, text: str, use_stemming=True) -> str:
        """
        Standard preprocessing pipeline:
        Lowercase -> Remove URLs -> Remove HTML/Quotes -> Remove Punctuation -> Tokenize -> Stopwords -> (Optional) Stemming
        """
        if not isinstance(text, str):
            return ""

        # 1. Lowercase
        text = text.lower()

        # 2. Remove URLs
        text = re.sub(r'https?://\S+|www\.\S+', '', text)

        # 3. Remove special quotes and HTML tags
        text = re.sub(r"[‘’“”«»]", "", text)
        text = re.sub(r'<.*?>', '', text)

        # 4. Remove punctuation and symbols
        text = re.sub(r'[^\w\s]', '', text)
        text = text.translate(str.maketrans('', '', string.punctuation))

        # 5. Remove digits
        text = re.sub(r'\d+', '', text)

        # 6. Tokenize
        words = word_tokenize(text)

        # 7. Remove stopwords
        words = [word for word in words if word not in self.stop_words]

        # 8. Stemming (optional)
        if use_stemming:
            words = [self.stem.stem(word) for word in words]

        return " ".join(words)
