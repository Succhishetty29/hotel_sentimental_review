import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.ml_service import predict_sentiment

test_reviews = [
    "This was the best hotel ever! Great service and clean rooms.",
    "Worst experience of my life. The room was dirty and the staff was rude.",
    "It was an okay stay. Nothing special but not bad.",
    "I hated everything about this place.",
    "Excellent stay, highly recommended!"
]

for review in test_reviews:
    sentiment = predict_sentiment(review)
    print(f"Review: {review}")
    print(f"Predicted Sentiment: {sentiment}")
    print("-" * 20)
