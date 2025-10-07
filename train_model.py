import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

# Load dataset
data = pd.read_csv("dataset/crop_data.csv")

# Features and target
X = data.drop(columns=['label'])
y = data['label']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestClassifier()
model.fit(X_train, y_train)

# Ensure models directory exists
os.makedirs("models", exist_ok=True)

# Save trained model
with open("models/crop_recommendation_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("✅ Model trained and saved at models/crop_recommendation_model.pkl")
