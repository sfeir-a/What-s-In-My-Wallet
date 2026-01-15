import pickle
import os
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from app.ml.categories import TRAINING_DATA, EXPENSE_CATEGORIES

MODEL_PATH = Path(__file__).parent / "expense_model.pkl"


class ExpenseCategorizer:
    """ML-based expense categorizer using TF-IDF and Naive Bayes"""
    
    def __init__(self):
        self.model = None
        self.load_or_train()
    
    def train(self):
        """Train the categorization model"""
        # Prepare training data
        X_train = [desc for desc, _ in TRAINING_DATA]
        y_train = [cat for _, cat in TRAINING_DATA]
        
        # Create pipeline with TF-IDF and Naive Bayes
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                max_features=500
            )),
            ('classifier', MultinomialNB(alpha=0.1))
        ])
        
        # Train the model
        self.model.fit(X_train, y_train)
        
        # Save the model
        self.save()
    
    def save(self):
        """Save model to disk"""
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(self.model, f)
    
    def load(self):
        """Load model from disk"""
        if MODEL_PATH.exists():
            with open(MODEL_PATH, 'rb') as f:
                self.model = pickle.load(f)
            return True
        return False
    
    def load_or_train(self):
        """Load existing model or train a new one"""
        if not self.load():
            self.train()
    
    def categorize(self, description: str) -> str:
        """Categorize a transaction description"""
        if not description or not self.model:
            return "Other"
        
        try:
            prediction = self.model.predict([description])[0]
            return prediction
        except Exception:
            return "Other"
    
    def categorize_batch(self, descriptions: list) -> list:
        """Categorize multiple transaction descriptions"""
        if not descriptions or not self.model:
            return ["Other"] * len(descriptions)
        
        try:
            predictions = self.model.predict(descriptions)
            return predictions.tolist()
        except Exception:
            return ["Other"] * len(descriptions)
    
    def get_category_confidence(self, description: str) -> dict:
        """Get prediction probabilities for all categories"""
        if not description or not self.model:
            return {}
        
        try:
            probas = self.model.predict_proba([description])[0]
            classes = self.model.classes_
            return {cat: prob for cat, prob in zip(classes, probas)}
        except Exception:
            return {}


# Global categorizer instance
_categorizer = None


def get_categorizer() -> ExpenseCategorizer:
    """Get or create the global categorizer instance"""
    global _categorizer
    if _categorizer is None:
        _categorizer = ExpenseCategorizer()
    return _categorizer
