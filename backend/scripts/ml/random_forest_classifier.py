from sklearn.ensemble import RandomForestClassifier
import numpy as np


class CareerRandomForest:

    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            random_state=42
        )

    def train(self, X, y):
        self.model.fit(X, y)

    def predict_role(self, features):
        features = np.array(features).reshape(1, -1)
        return self.model.predict(features)[0]

    def feature_importance(self):
        return self.model.feature_importances_