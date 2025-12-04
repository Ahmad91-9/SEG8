import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
import joblib
import matplotlib.pyplot as plt
import numpy as np

# -------------------------
# Load processed data
# -------------------------
X_train = pd.read_csv("X_train.csv")
X_test = pd.read_csv("X_test.csv")
y_train = pd.read_csv("y_train.csv")
y_test = pd.read_csv("y_test.csv")

# Flatten y (needed for sklearn)
y_train = y_train.values.ravel()
y_test = y_test.values.ravel()

# -------------------------
# Build the model
# -------------------------
model = RandomForestRegressor(
    n_estimators=200,
    random_state=42
)

# Train the model
model.fit(X_train, y_train)

# Test the model
predictions = model.predict(X_test)
mae = mean_absolute_error(y_test, predictions)
mse = mean_squared_error(y_test, predictions)
rmse = np.sqrt(mse)

print("Model trained!")
print("Mean Absolute Error:", mae)
print("MSE:", mse)
print("RMSE:", rmse)

# Save trained model
joblib.dump(model, "crowd_model.pkl")
print("Model saved as crowd_model.pkl")

# -------------------------
# Accuracy plots
# -------------------------

# 1) Actual vs Predicted scatter plot + diagonal line
plt.figure(figsize=(8,6))
plt.scatter(y_test, predictions, alpha=0.6)
min_val = min(min(y_test), min(predictions))
max_val = max(max(y_test), max(predictions))
plt.plot([min_val, max_val], [min_val, max_val], "k--", linewidth=1)
plt.xlabel("Actual Attendance")
plt.ylabel("Predicted Attendance")
plt.title("Actual vs Predicted Attendance")
plt.tight_layout()
plt.savefig("accuracy_scatter.png")
plt.close()

# 2) Prediction error bar plot (first 50 samples)
errors = y_test - predictions
plt.figure(figsize=(10,6))
plt.bar(range(50), errors[:50])
plt.xlabel("Sample Index")
plt.ylabel("Error (Actual - Predicted)")
plt.title("Prediction Error (First 50 Samples)")
plt.tight_layout()
plt.savefig("prediction_error.png")
plt.close()

print("Accuracy plot saved as accuracy_scatter.png and prediction_error.png")
