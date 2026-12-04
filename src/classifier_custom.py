import numpy as np


class DecisionStumpClassifier:
    """Bộ phân lớp ngưỡng một biến, dùng làm mô hình tự cài để đối chiếu."""
    def fit(self, X, y):
        X, y = np.asarray(X), np.asarray(y).astype(int)
        best = (float('inf'), 0, 0.0)
        for j in range(X.shape[1]):
            for threshold in np.unique(X[:, j]):
                pred = (X[:, j] >= threshold).astype(int)
                err = np.mean(pred != y)
                if err < best[0]: best = (err, j, threshold)
        self.error_, self.feature_, self.threshold_ = best
        return self

    def predict(self, X):
        return (np.asarray(X)[:, self.feature_] >= self.threshold_).astype(int)


class GaussianNaiveBayes:
    """Gaussian Naive Bayes tu cai dat, khong dung sklearn.naive_bayes."""
    def fit(self, X, y):
        X, y = np.asarray(X, dtype=float), np.asarray(y).astype(int)
        self.classes_ = np.unique(y)
        self.mean_ = {c: X[y == c].mean(axis=0) for c in self.classes_}
        self.var_ = {c: np.maximum(X[y == c].var(axis=0), 1e-9) for c in self.classes_}
        self.prior_ = {c: np.mean(y == c) for c in self.classes_}
        return self

    def _log_probability(self, X, c):
        mean, var = self.mean_[c], self.var_[c]
        return np.log(self.prior_[c]) - 0.5 * np.sum(np.log(2*np.pi*var) + ((X-mean)**2)/var, axis=1)

    def predict_log_proba(self, X):
        scores = np.column_stack([self._log_probability(np.asarray(X, dtype=float), c) for c in self.classes_])
        scores -= scores.max(axis=1, keepdims=True)
        return scores - np.log(np.exp(scores).sum(axis=1, keepdims=True))

    def predict_proba(self, X):
        return np.exp(self.predict_log_proba(X))

    def predict(self, X):
        return self.classes_[np.argmax(self.predict_log_proba(X), axis=1)]
