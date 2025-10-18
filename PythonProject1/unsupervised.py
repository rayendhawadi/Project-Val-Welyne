# Importation des bibliothèques nécessaires
import matplotlib.pyplot as plt
from sklearn.datasets import make_blobs
from sklearn.cluster import KMeans
import numpy as np

# 1. Générer des données artificielles (non étiquetées)
X, _ = make_blobs(n_samples=300, centers=4, random_state=42)

# 2. Créer le modèle KMeans
kmeans = KMeans(n_clusters=4, random_state=42)

# 3. Apprendre à partir des données (non supervisé)
kmeans.fit(X)

# 4. Prédire les clusters (groupes)
y_kmeans = kmeans.predict(X)

# 5. Afficher les résultats
plt.scatter(X[:, 0], X[:, 1], c=y_kmeans, cmap='viridis')
plt.scatter(kmeans.cluster_centers_[:, 0], kmeans.cluster_centers_[:, 1],
            s=200, c='red', marker='X', label='Centres')
plt.title("Clustering avec K-Means")
plt.legend()
plt.show()
K=np.arange(20)
