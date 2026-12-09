
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# 1. Load dataset
data = pd.read_csv("bee_health_data.csv")

# 2. Separate input features and output label
X = data[
    ["temperature", "humidity", "weight", "bee_activity"]
]

y = data["health_status"]

# 3. Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# 4. Create Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# 5. Train the model
model.fit(X_train, y_train)

# 6. Test the model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("Model Training Completed!")
print("Model Accuracy:", accuracy)

print("\nClassification Report:")
print(classification_report(y_test, predictions))


# 7. Create prediction function
def predict_bee_health(
    temperature,
    humidity,
    weight,
    bee_activity
):

    input_data = pd.DataFrame(
        [[temperature, humidity, weight, bee_activity]],
        columns=[
            "temperature",
            "humidity",
            "weight",
            "bee_activity"
        ]
    )

    prediction = model.predict(input_data)

    return prediction[0]


# 8. Test prediction
result = predict_bee_health(
    40, 85, 22, 100
)

print("\nSample Hive Prediction:", result)
