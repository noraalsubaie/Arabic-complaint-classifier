from typing import List, Optional, Tuple

import numpy as onp
import pennylane as qml
from pennylane import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder

from .utils import normalize_arabic, normalize_english


class QuantumSemanticClassifier:
	def __init__(self, n_components: int = 6, n_layers: int = 2, seed: int = 42):
		self.n_components = n_components
		self.n_layers = n_layers
		self.seed = seed
		self.vectorizer: Optional[TfidfVectorizer] = None
		self.svd: Optional[TruncatedSVD] = None
		self.feature_min_: Optional[np.ndarray] = None
		self.feature_max_: Optional[np.ndarray] = None
		self.dev: Optional[qml.Device] = None
		self.params: Optional[np.ndarray] = None
		self.w_out: Optional[np.ndarray] = None
		self.b_out: Optional[np.ndarray] = None
		self.encoder: Optional[LabelEncoder] = None
		self.cls_fallback: Optional[LogisticRegression] = None

	def _prep_texts(self, texts: List[str]) -> List[str]:
		# Normalize Arabic and English jointly by concatenation of norms
		processed = []
		for t in texts:
			ar = normalize_arabic(t or "")
			en = normalize_english(t or "")
			processed.append((ar + " " + en).strip())
		return processed

	def _build_models(self, texts: List[str]):
		self.vectorizer = TfidfVectorizer(ngram_range=(1,2), min_df=1, max_features=20000)
		X = self.vectorizer.fit_transform(texts)
		k = min(self.n_components, max(2, min(X.shape[1]-1, 12)))
		self.svd = TruncatedSVD(n_components=k, random_state=self.seed)
		Z = self.svd.fit_transform(X)
		# min-max per dimension for angle scaling to [0, pi]
		mins = Z.min(axis=0)
		maxs = Z.max(axis=0)
		# avoid zero range
		range_ = np.where(np.isclose(maxs - mins, 0.0), 1.0, maxs - mins)
		self.feature_min_ = mins
		self.feature_max_ = mins + range_

		n_qubits = Z.shape[1]
		self.dev = qml.device("default.qubit", wires=n_qubits, shots=None)

		# Variational parameters: for each layer and each wire, we use RX/RY/RZ
		onp.random.seed(self.seed)
		self.params = np.array(onp.random.normal(scale=0.1, size=(self.n_layers, n_qubits, 3)), requires_grad=True)
		# Output linear head
		self.w_out = np.array(onp.random.normal(scale=0.1, size=(1, n_qubits)), requires_grad=True)
		self.b_out = np.array(onp.zeros((1,)), requires_grad=True)

	def _encode_angles(self, Z: onp.ndarray) -> np.ndarray:
		mins = self.feature_min_
		maxs = self.feature_max_
		range_ = np.where(np.isclose(maxs - mins, 0.0), 1.0, maxs - mins)
		scaled = (Z - mins) / range_
		scaled = np.clip(scaled, 0.0, 1.0) * onp.pi
		return scaled

	def _features(self, texts: List[str]) -> np.ndarray:
		proc = self._prep_texts(texts)
		X = self.vectorizer.transform(proc)
		Z = self.svd.transform(X)
		return Z

	def _build_qnode(self):
		@qml.qnode(self.dev, interface="autograd")
		def circuit(x, params):
			# x: angles per qubit
			for i, angle in enumerate(x):
				qml.RX(angle, wires=i)
			for l in range(params.shape[0]):
				# Variational layer
				for w in range(len(x)):
					qml.RX(params[l, w, 0], wires=w)
					qml.RY(params[l, w, 1], wires=w)
					qml.RZ(params[l, w, 2], wires=w)
				# Entanglement (ring)
				for w in range(len(x)):
					qml.CNOT(wires=[w, (w+1) % len(x)])
			return [qml.expval(qml.PauliZ(w)) for w in range(len(x))]
		return circuit

	def fit(self, texts: List[str], y: List[str], epochs: int = 30, lr: float = 0.1, batch_size: int = 32):
		# Encode labels
		self.encoder = LabelEncoder()
		labels = self.encoder.fit_transform(y)
		classes = list(self.encoder.classes_)
		if len(classes) < 2:
			# Not enough classes -> fallback to logistic on tfidf+svd
			proc = self._prep_texts(texts)
			vec = TfidfVectorizer(ngram_range=(1,2), min_df=1, max_features=20000)
			X = vec.fit_transform(proc)
			k = min(self.n_components, max(2, min(X.shape[1]-1, 12)))
			svd = TruncatedSVD(n_components=k, random_state=self.seed)
			Z = svd.fit_transform(X)
			self.cls_fallback = LogisticRegression(max_iter=1000, multi_class='ovr')
			self.cls_fallback.fit(Z, labels)
			self.vectorizer = vec
			self.svd = svd
			self.feature_min_ = onp.zeros(k)
			self.feature_max_ = onp.ones(k)
			return

		proc = self._prep_texts(texts)
		self._build_models(proc)
		Z = self._features(texts)
		angles = self._encode_angles(Z)

		# If too few samples or too many classes, fallback
		if len(texts) < 40 or len(classes) > angles.shape[1]:
			self.cls_fallback = LogisticRegression(max_iter=1000, multi_class='ovr')
			self.cls_fallback.fit(Z, labels)
			return

		circuit = self._build_qnode()

		# Expand output head to num classes
		n_qubits = angles.shape[1]
		self.w_out = np.array(onp.random.normal(scale=0.1, size=(len(classes), n_qubits)), requires_grad=True)
		self.b_out = np.array(onp.zeros((len(classes),)), requires_grad=True)

		def forward(x_single, params, w_out, b_out):
			features = circuit(x_single, params)
			features = np.stack(features)
			logits = w_out @ features + b_out
			return logits

		def softmax(logits):
			exp = np.exp(logits - np.max(logits))
			return exp / np.sum(exp)

		def nll_loss(logits, y_idx):
			p = softmax(logits)
			return -np.log(p[y_idx] + 1e-8)

		opt = qml.GradientDescentOptimizer(stepsize=lr)

		indices = onp.arange(len(texts))
		for epoch in range(epochs):
			onp.random.shuffle(indices)
			total_loss = 0.0
			for start in range(0, len(indices), batch_size):
				end = min(start + batch_size, len(indices))
				batch_idx = indices[start:end]

				def cost(params, w_out, b_out):
					loss = 0.0
					for idx in batch_idx:
						logits = forward(angles[idx], params, w_out, b_out)
						loss = loss + nll_loss(logits, labels[idx])
					return loss / len(batch_idx)

				params, w_out, b_out, _ = opt.step_and_cost(cost, self.params, self.w_out, self.b_out)
				self.params, self.w_out, self.b_out = params, w_out, b_out

				batch_loss = cost(self.params, self.w_out, self.b_out)
				total_loss += batch_loss * (end - start)
			# Optional: print minimal info
			# print(f"Epoch {epoch+1}/{epochs} loss={float(total_loss)/len(indices):.4f}")

	def predict_proba(self, texts: List[str]) -> onp.ndarray:
		Z = self._features(texts)
		if self.cls_fallback is not None:
			proba = self.cls_fallback.predict_proba(Z)
			# Ensure columns align with encoder classes
			return proba
		angles = self._encode_angles(Z)
		circuit = self._build_qnode()
		probs = []
		for i in range(len(texts)):
			features = np.stack(circuit(angles[i], self.params))
			logits = self.w_out @ features + self.b_out
			exp = np.exp(logits - np.max(logits))
			p = exp / np.sum(exp)
			probs.append(onp.array(p))
		return onp.stack(probs)

	def predict(self, texts: List[str]) -> List[str]:
		proba = self.predict_proba(texts)
		pred_idx = proba.argmax(axis=1)
		labels = self.encoder.inverse_transform(pred_idx)
		return list(labels)