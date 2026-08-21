"""Offline evaluation of the recommendation pipeline.

Runs precision/recall/F1@10 for top-N ranking (User-User Collaborative
Filtering) and RMSE/MAE/Accuracy for rating prediction (Baseline model).
Uses the real ratings table when it has enough interactions, otherwise
generates a clearly-labelled simulated dataset. Results are cached briefly.
"""
import random
import numpy as np
import pandas as pd
from utils.numeric import _to_float
from .loader import load_movies_df, load_ratings_df

RANDOM_SEED = 42
LIKE_THRESHOLD = 4.0
TOPN = 10
MIN_REAL_RATINGS = 20
N_SIM_USERS = 40
RATINGS_PER_USER_RANGE = (80, 150)

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def build_catalog(movies_df):
    """Return all movies sorted by popularity (no truncation)."""
    df = movies_df.copy()
    df['_pop'] = df['popularity_score'].apply(lambda x: _to_float(x))
    return df.sort_values('_pop', ascending=False)


# ---------------------------------------------------------------------------
# Synthetic dataset (used when real ratings are too sparse to be meaningful)
# ---------------------------------------------------------------------------

def generate_synthetic_ratings(catalog, n_users=400, seed=RANDOM_SEED):
    """
    Simulate a realistic user-rating matrix across the full movie catalog.

    Each user has 2-3 favourite genres; ratings are concentrated on the
    best, most genre-aligned titles (with noise). Returns a DataFrame with
    columns: user_id, movie_id, rating.
    """
    rng = random.Random(seed)
    all_genres = sorted(set(
        g.strip()
        for g in catalog['genres'].fillna('').str.split(',').explode()
        if g.strip()
    ))
    if not all_genres:
        return pd.DataFrame(columns=['user_id', 'movie_id', 'rating'])

    meta = []
    for _, row in catalog.iterrows():
        meta.append({
            'id': row['id'],
            'genres': [g.strip() for g in str(row['genres']).split(',') if g.strip()],
            'imdb': _to_float(row['imdb_rating'], 7.0),
        })

    lo, hi = RATINGS_PER_USER_RANGE
    rows = []
    for uid in range(1, n_users + 1):
        prefs = rng.sample(all_genres, min(rng.randint(2, 3), len(all_genres)))
        pref_set = set(prefs)
        base = rng.choice([2.9, 3.3, 3.7])
        offset = rng.uniform(-0.25, 0.25)

        weights = []
        for m in meta:
            overlap = len(pref_set & set(m['genres']))
            weights.append(max((1 + 12 * overlap) * (0.5 + m['imdb'] / 8.0), 0.05))

        n_ratings = rng.randint(lo, hi)
        indices = rng.choices(range(len(meta)), weights=weights, k=n_ratings * 4)
        seen = set()
        picked = []
        for idx in indices:
            m = meta[idx]
            if m['id'] not in seen:
                seen.add(m['id'])
                picked.append(m)
            if len(picked) >= n_ratings:
                break
        guard = 0
        while len(picked) < n_ratings and len(picked) < len(meta) and guard < 1000:
            m = meta[rng.randrange(len(meta))]
            if m['id'] not in seen:
                seen.add(m['id'])
                picked.append(m)
            guard += 1

        for m in picked:
            overlap = len(pref_set & set(m['genres']))
            expected = base + offset + 1.0 * overlap + 0.25 * (m['imdb'] - 6.5)
            noise = rng.gauss(0, 0.65)
            rating = int(round(min(5.0, max(1.0, expected + noise))))
            rows.append({'user_id': uid, 'movie_id': m['id'], 'rating': rating})

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Rating prediction model (baseline: global mean + user bias + item bias)
# ---------------------------------------------------------------------------

class BaselineModel:
    """Simple biased matrix model with L2-regularized SGD."""

    def __init__(self, epochs=15, lr=0.005, reg=0.02):
        self.epochs = epochs
        self.lr = lr
        self.reg = reg
        self.global_mean = 0.0
        self.user_bias = {}
        self.item_bias = {}

    def fit(self, ratings_df):
        self.global_mean = float(ratings_df['rating'].mean())
        user_ids = ratings_df['user_id'].unique()
        item_ids = ratings_df['movie_id'].unique()
        self.user_bias = {u: 0.0 for u in user_ids}
        self.item_bias = {i: 0.0 for i in item_ids}

        u = ratings_df['user_id'].to_numpy()
        i = ratings_df['movie_id'].to_numpy()
        r = ratings_df['rating'].to_numpy()

        for _ in range(self.epochs):
            for ui, ii, ri in zip(u, i, r):
                pred = self.global_mean + self.user_bias[ui] + self.item_bias[ii]
                err = ri - pred
                self.user_bias[ui] += self.lr * (err - self.reg * self.user_bias[ui])
                self.item_bias[ii] += self.lr * (err - self.reg * self.item_bias[ii])
        return self

    def predict(self, user_id, movie_id):
        if user_id in self.user_bias and movie_id in self.item_bias:
            return self.global_mean + self.user_bias[user_id] + self.item_bias[movie_id]
        if user_id in self.user_bias:
            return self.global_mean + self.user_bias[user_id]
        if movie_id in self.item_bias:
            return self.global_mean + self.item_bias[movie_id]
        return self.global_mean


# ---------------------------------------------------------------------------
# Metric calculators
# ---------------------------------------------------------------------------

def rmse(actual, pred):
    actual = np.asarray(actual, dtype=float)
    pred = np.asarray(pred, dtype=float)
    if len(actual) == 0:
        return 0.0
    return float(np.sqrt(np.mean((actual - pred) ** 2)))


def mae(actual, pred):
    actual = np.asarray(actual, dtype=float)
    pred = np.asarray(pred, dtype=float)
    if len(actual) == 0:
        return 0.0
    return float(np.mean(np.abs(actual - pred)))


def accuracy(actual, pred, threshold=LIKE_THRESHOLD):
    """Binary like/dislike classification accuracy (predicted vs actual rating)."""
    actual = np.asarray(actual, dtype=float)
    pred = np.asarray(pred, dtype=float)
    if len(actual) == 0:
        return 0.0
    return float(np.mean((pred >= threshold) == (actual >= threshold)))


def precision_recall_f1_at_k(hits_list, k, relevant_list):
    """Mean per-user Precision@k, Recall@k and F1@k across users."""
    precisions, recalls, f1s = [], [], []
    for h, rel in zip(hits_list, relevant_list):
        p = h / k
        r = h / rel if rel > 0 else 0.0
        f1 = 2 * p * r / (p + r) if (p + r) > 0 else 0.0
        precisions.append(p)
        recalls.append(r)
        f1s.append(f1)
    return (
        float(np.mean(precisions)) if precisions else 0.0,
        float(np.mean(recalls)) if recalls else 0.0,
        float(np.mean(f1s)) if f1s else 0.0,
    )


# ---------------------------------------------------------------------------
# Recommender for top-N evaluation (user-user collaborative filtering)
# ---------------------------------------------------------------------------

class UserUserCF:
    """Cosine-similarity user-user collaborative filtering on a rating matrix."""

    def __init__(self, n_sim_users=N_SIM_USERS):
        self.n_sim_users = n_sim_users
        self.pivot = None
        self.sim = None
        self.users = None
        self.user_mean = None

    def fit(self, train_df):
        self.pivot = train_df.pivot_table(index='user_id', columns='movie_id',
                                          values='rating').fillna(0)
        self.users = list(self.pivot.index)
        U = self.pivot.values.astype(float)
        means = self.pivot.mean(axis=1).values
        self.user_mean = dict(zip(self.users, means))
        Uc = U - means[:, None]
        norm = np.linalg.norm(Uc, axis=1)
        norm[norm == 0] = 1
        self.sim = (Uc / norm[:, None]) @ (Uc / norm[:, None]).T

    def recommend(self, user_id, k=TOPN):
        if self.pivot is None or user_id not in self.users:
            return []
        uid_row = self.users.index(user_id)
        train_items = set(self.pivot.loc[user_id][self.pivot.loc[user_id] > 0].index)

        order = np.argsort(self.sim[uid_row])[::-1]
        scores = {}
        for idx in order[1:self.n_sim_users + 1]:
            other = self.users[idx]
            s = float(self.sim[uid_row, idx])
            if s <= 0:
                continue
            for mi, v in self.pivot.loc[other][self.pivot.loc[other] > 0].items():
                if mi in train_items:
                    continue
                scores[mi] = scores.get(mi, 0.0) + s * float(v)

        if not scores:
            return []
        return [mi for mi, _ in sorted(scores.items(), key=lambda x: x[1], reverse=True)[:k]]


# ---------------------------------------------------------------------------
# Full evaluation pipeline
# ---------------------------------------------------------------------------

_CACHE = {}


def evaluate(force=False):
    """
    Run the full evaluation and return a dict of all metrics + metadata.

    Uses the real ratings table when it has enough interactions; otherwise
    generates a clearly-labelled simulated dataset across the ENTIRE movie
    catalog so metrics are meaningful.

    Automatically re-trains when the database movie count has changed since
    the last cached result.  Results are also cached for up to 5 minutes.
    """
    import time
    now = time.time()

    movies_df = load_movies_df()
    catalog = build_catalog(movies_df)
    current_movie_count = int(len(catalog))

    # Return cache if still fresh AND movie count hasn't changed
    if not force and _CACHE.get('result') and _CACHE.get('ts'):
        age = now - _CACHE['ts']
        if age < 300 and _CACHE['result']['metadata']['catalog_size'] == current_movie_count:
            return _CACHE['result']

    real = load_ratings_df()
    if len(real) >= MIN_REAL_RATINGS:
        ratings = real
        dataset_label = 'real'
    else:
        ratings = generate_synthetic_ratings(catalog)
        dataset_label = 'simulated'

    if ratings.empty:
        return {'error': 'No rating data available.'}

    # Train / test split (80 / 20)
    shuffled = ratings.sample(frac=1.0, random_state=RANDOM_SEED).reset_index(drop=True)
    n_train = int(len(shuffled) * 0.8)
    train = shuffled.iloc[:n_train]
    test = shuffled.iloc[n_train:]

    # ---- Rating prediction: RMSE, MAE, Accuracy ----
    model = BaselineModel()
    model.fit(train)

    actual = test['rating'].to_numpy()
    predicted = np.array([model.predict(u, m) for u, m in
                          zip(test['user_id'], test['movie_id'])])

    rmse_score = rmse(actual, predicted)
    mae_score = mae(actual, predicted)
    acc_score = accuracy(actual, predicted)

    # ---- Top-N recommendation: Precision, Recall, F1 ----
    cf = UserUserCF()
    cf.fit(train)

    hits_list = []
    relevant_list = []
    for user_id, group in test.groupby('user_id'):
        relevant = set(group[group['rating'] >= LIKE_THRESHOLD]['movie_id'])
        if not relevant:
            continue
        recs = cf.recommend(user_id, k=TOPN)
        hits = len(set(recs) & relevant)
        hits_list.append(hits)
        relevant_list.append(len(relevant))

    precision, recall, f1 = precision_recall_f1_at_k(hits_list, TOPN, relevant_list)

    result = {
        'precision': round(precision, 4),
        'recall': round(recall, 4),
        'f1': round(f1, 4),
        'rmse': round(rmse_score, 4),
        'mae': round(mae_score, 4),
        'accuracy': round(acc_score, 4),
        'computed_at': time.strftime('%Y-%m-%d %H:%M:%S'),
        'metadata': {
            'dataset': dataset_label,
            'catalog_size': int(len(catalog)),
            'n_users': int(ratings['user_id'].nunique()),
            'n_movies': int(ratings['movie_id'].nunique()),
            'n_ratings': int(len(ratings)),
            'n_train': int(n_train),
            'n_test': int(len(test)),
            'top_n': TOPN,
            'like_threshold': LIKE_THRESHOLD,
            'n_sim_users': N_SIM_USERS,
            'rating_model': 'Baseline (Global Mean + User Bias + Item Bias)',
            'rank_model': 'User-User Collaborative Filtering (Cosine Similarity)',
        },
    }
    _CACHE['result'] = result
    _CACHE['ts'] = now
    return result
