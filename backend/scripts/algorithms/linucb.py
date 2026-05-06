import numpy as np


class LinUCB:
    """
    Disjoint Linear Upper Confidence Bound bandit.

    Each call to predict() scores a list of context vectors using
    the current parameter estimate θ plus an exploration bonus.
    Call update() after observing a reward to improve estimates.
    """

    def __init__(self, n_features: int, alpha: float = 1.0):
        """
        Args:
            n_features: Dimension D of the context vector.
            alpha:      Exploration coefficient. Higher → more exploration.
        """
        self.n_features = n_features
        self.alpha = alpha

        # A: D×D feature covariance matrix (starts as identity)
        self.A = np.identity(n_features, dtype=float)
        # b: D×1 reward-weighted feature sum (starts as zeros)
        self.b = np.zeros((n_features, 1), dtype=float)

    # ── Core ──────────────────────────────────────────────────────────────────

    def get_theta(self):
        """Compute the ridge-regression parameter vector θ = A⁻¹ b."""
        A_inv = np.linalg.inv(self.A)
        theta = A_inv @ self.b
        return theta, A_inv

    def predict(self, context_vectors: list) -> list:
        """
        Score each action (role) given its context vector.

        Args:
            context_vectors: list of np.ndarray, each shape (D,) or (D, 1)

        Returns:
            List of float scores — higher means more preferred.
        """
        if not context_vectors:
            return []

        theta, A_inv = self.get_theta()
        scores = []

        for x in context_vectors:
            x = np.array(x, dtype=float).reshape(-1, 1)

            if x.shape[0] != self.n_features:
                raise ValueError(
                    f"Context vector has {x.shape[0]} features; "
                    f"model expects {self.n_features}."
                )

            exploit = float(theta.T @ x)
            explore = self.alpha * float(np.sqrt(x.T @ A_inv @ x))
            scores.append(exploit + explore)

        return scores

    def update(self, x, reward: float):
        """
        Update A and b with one observed (context, reward) pair.

        Args:
            x:      Context vector, shape (D,) or (D, 1).
            reward: Scalar feedback (e.g. 1.0 = engaged, 0.0 = ignored).
        """
        x = np.array(x, dtype=float).reshape(-1, 1)

        if x.shape[0] != self.n_features:
            raise ValueError(
                f"Update vector has {x.shape[0]} features; "
                f"model expects {self.n_features}."
            )

        self.A += x @ x.T
        self.b += reward * x

    # ── Persistence helpers ───────────────────────────────────────────────────

    def state_dict(self) -> dict:
        """Serialize model state for saving to disk / DB."""
        return {
            "n_features": self.n_features,
            "alpha":      self.alpha,
            "A":          self.A.tolist(),
            "b":          self.b.tolist(),
        }

    @classmethod
    def from_state_dict(cls, d: dict) -> "LinUCB":
        """Restore model from a state_dict."""
        model = cls(n_features=d["n_features"], alpha=d["alpha"])
        model.A = np.array(d["A"], dtype=float)
        model.b = np.array(d["b"], dtype=float)
        return model