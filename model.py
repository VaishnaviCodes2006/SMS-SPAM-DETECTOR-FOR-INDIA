import os
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

DATA_PATH = os.environ.get("SPAM_CSV", os.path.join(os.path.dirname(os.path.abspath(__file__)), "spam.csv"))


def load_data(path=DATA_PATH):
    if not os.path.exists(path):
        raise SystemExit(f"Training data not found at {path}. Put your CSV there or set SPAM_CSV.")
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            with open(path, encoding=encoding) as f:
                tabbed = "\t" in f.readline()
            # Tab-separated SMS files often contain unmatched quotes, so ignore quoting there.
            df = pd.read_csv(path, sep="\t" if tabbed else ",", quoting=3 if tabbed else 0,
                             encoding=encoding, header=None, dtype=str)
            break
        except UnicodeDecodeError:
            continue
    # Find the label column by its values, so header names don't matter.
    for col in df.columns:
        labels = df[col].str.strip().str.lower()
        if labels.isin(["spam", "ham"]).mean() > 0.9:
            break
    else:
        raise SystemExit("No column containing 'spam'/'ham' labels was found.")
    # The message column is the remaining one with the longest text.
    text_col = max((c for c in df.columns if c != col), key=lambda c: df[c].str.len().mean())
    data = pd.DataFrame({"label": labels, "text": df[text_col]}).dropna()
    data = data[data.label.isin(["spam", "ham"])].drop_duplicates()
    return data


def build_pipeline():
    return make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
        LogisticRegression(C=10, class_weight="balanced", max_iter=1000),
    )


def train(path=DATA_PATH):
    data = load_data(path)
    return build_pipeline().fit(data.text, data.label)


def predict(model, message):
    probability = float(model.predict_proba([message])[0][list(model.classes_).index("spam")])
    return {"label": "spam" if probability >= 0.5 else "ham", "spam_probability": round(probability, 4)}


if __name__ == "__main__":  # python model.py -> accuracy on held-out messages
    data = load_data()
    X_train, X_test, y_train, y_test = train_test_split(
        data.text, data.label, test_size=0.2, stratify=data.label, random_state=42)
    print(classification_report(y_test, build_pipeline().fit(X_train, y_train).predict(X_test), digits=3))
