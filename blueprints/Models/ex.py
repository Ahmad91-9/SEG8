import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import pickle


# Load dataset
df = pd.read_csv("crowd_prediction_dataset_1000.csv")


# Encode categorical columns
encoder_weather = LabelEncoder()
encoder_event = LabelEncoder()


df["weather"] = encoder_weather.fit_transform(df["weather"])
df["event_type"] = encoder_event.fit_transform(df["event_type"])


# Save encoders so inference code can use the same mapping
pickle.dump(encoder_weather, open("encoder_weather.pkl", "wb"))
pickle.dump(encoder_event, open("encoder_event.pkl", "wb"))


# Features and target
X = df.drop("predicted_attendance", axis=1)
y = df["predicted_attendance"]


# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
X, y, test_size=0.2, random_state=42
)


# Save processed versions
X_train.to_csv("X_train.csv", index=False)
X_test.to_csv("X_test.csv", index=False)
y_train.to_csv("y_train.csv", index=False)
y_test.to_csv("y_test.csv", index=False)


print("Data prepared successfully!")
print("Training rows:", len(X_train))
print("Testing rows:", len(X_test))