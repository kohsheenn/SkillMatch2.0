from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def compute_tfidf_similarity(user_profile, career_profiles):
    """
    Computes similarity between user profile and career roles
    using TF-IDF vectorization and cosine similarity.
    """

    corpus = [user_profile] + career_profiles

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(corpus)

    user_vector = tfidf_matrix[0]
    role_vectors = tfidf_matrix[1:]

    similarities = cosine_similarity(user_vector, role_vectors)

    return similarities.flatten().tolist()