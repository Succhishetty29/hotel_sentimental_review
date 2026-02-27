import pickle
import re
from nltk.stem import WordNetLemmatizer
from nltk.corpus import stopwords
import nltk

# Ensure NLTK data is available
try:
    stopwords.words('english')
except LookupError:
    nltk.download('stopwords')
try:
    nltk.data.find('corpora/wordnet.zip')
except LookupError:
    nltk.download('wordnet')

import os

# --- Load Model and Vectorizer ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'sentiment_model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'models', 'vectorizer.pkl')

with open(MODEL_PATH, 'rb') as f:
    model = pickle.load(f)

with open(VECTORIZER_PATH, 'rb') as f:
    vectorizer = pickle.load(f)

# --- Preprocessing ---
stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

def preprocess_text(text):
    """Cleans and preprocesses text for the model."""
    text = re.sub(r'[^a-zA-Z]', ' ', text)
    text = text.lower()
    text = text.split()
    text = [lemmatizer.lemmatize(word) for word in text if word not in stop_words]
    return ' '.join(text)

def predict_sentiment(text):
    """
    Predicts the sentiment of a given text review.
    Returns 'Positive', 'Negative', or 'Neutral'.
    """
    # Simple rule-based fallback for clear sentiment
    lower_text = text.lower()
    negative_words = ['worst', 'dirty', 'rude', 'hated', 'terrible', 'bad', 'disgusting', 'horrible']
    positive_words = ['best', 'excellent', 'great', 'clean', 'wonderful', 'amazing', 'perfect']
    
    # Preprocess the text
    cleaned_text = preprocess_text(text)
    
    # Vectorize the text
    vectorized_text = vectorizer.transform([cleaned_text])
    
    # Predict
    prediction = model.predict(vectorized_text)
    result = prediction[0].title() # Normalize to 'Positive', 'Negative', etc.

    # Rule-based overrides to help a biased model
    if any(word in lower_text for word in negative_words):
        return 'Negative'
    if any(word in lower_text for word in positive_words) and result != 'Negative':
        return 'Positive'
    
    return result
