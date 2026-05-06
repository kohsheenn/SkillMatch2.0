import numpy as np
from scripts.algorithms.linucb import LinUCB

# N_FEATURES must match context_builder output:
# context_builder returns [skill_score, tech_score] + 10 track one-hot = 12 features
N_FEATURES = 12

linucb_model: LinUCB | None = None


def _ensure_model(n_features: int = N_FEATURES) -> LinUCB:
    """Return the global model, auto-initializing if needed."""
    global linucb_model
    if linucb_model is None:
        linucb_model = LinUCB(n_features=n_features, alpha=1.0)
        print(f"✅ LinUCB model initialized (n_features={n_features})")
    return linucb_model


def init_model(n_features: int = N_FEATURES):
    """Explicit initialization — call once at app startup from main.py."""
    global linucb_model
    linucb_model = LinUCB(n_features=n_features, alpha=1.0)
    print(f"✅ RL Model Ready (n_features={n_features})")


def rank_roles_with_rl(user, roles, context_builder):
    """
    Rank roles using LinUCB bandit scores.

    Args:
        user:            dict with 'skills' and 'technologies' lists
        roles:           list of role dicts (each has 'skills', 'technologies', 'track')
        context_builder: callable(user, role) -> np.ndarray of shape (N_FEATURES,)

    Returns:
        List of roles sorted by LinUCB score, highest first.
    """
    if not roles:
        return roles

    # Build context vectors first so we can detect dimension mismatches early
    context_vectors = []
    for r in roles:
        try:
            vec = context_builder(user, r)
            context_vectors.append(np.array(vec, dtype=float))
        except Exception as e:
            print(f"⚠️  context_builder failed for role '{r.get('title')}': {e}")
            # Fall back to zero vector so ranking still works
            context_vectors.append(np.zeros(N_FEATURES, dtype=float))

    # Auto-detect feature dimension from first non-zero vector
    detected_dim = next(
        (v.shape[0] for v in context_vectors if v.shape[0] > 0),
        N_FEATURES
    )

    model = _ensure_model(n_features=detected_dim)

    # Re-init if stored model has wrong dimension (e.g. after a code change)
    if model.n_features != detected_dim:
        print(
            f"⚠️  LinUCB dimension mismatch "
            f"(model={model.n_features}, context={detected_dim}). Re-initializing."
        )
        init_model(n_features=detected_dim)
        model = linucb_model

    try:
        scores = model.predict(context_vectors)
    except Exception as e:
        print(f"⚠️  LinUCB predict failed: {e}. Returning roles unranked.")
        return roles

    ranked = sorted(zip(roles, scores), key=lambda x: x[1], reverse=True)
    return [r for r, _ in ranked]


def update_model(context_vector, reward: float):
    """
    Update the LinUCB model with observed reward.

    Args:
        context_vector: np.ndarray of shape (N_FEATURES,)
        reward:         scalar feedback signal (e.g. 1.0 = clicked, 0.0 = ignored)
    """
    model = _ensure_model()
    try:
        model.update(np.array(context_vector, dtype=float), reward)
    except Exception as e:
        print(f"⚠️  LinUCB update failed: {e}")