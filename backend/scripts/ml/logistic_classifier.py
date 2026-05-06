from sklearn.linear_model import LogisticRegression
import numpy as np


class CareerLogisticClassifier:

    def __init__(self):
        self.model = LogisticRegression()

    def train(self, X, y):
        self.model.fit(X, y)

    def predict_role(self, features):
        features = np.array(features).reshape(1, -1)
        return self.model.predict(features)[0]

    def predict_probability(self, features):
        features = np.array(features).reshape(1, -1)
        return self.model.predict_proba(features).max()