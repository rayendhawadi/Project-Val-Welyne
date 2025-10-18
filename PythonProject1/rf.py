import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sklearn
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import LabelEncoder,OrdinalEncoder,LabelBinarizer,OneHotEncoder,MinMaxScaler,StandardScaler

#explore data
data=pd.read_csv("Mall_Customers.csv")
print(data.head())
print(data.head())
print(data.index)
print(data.columns)
print(data.shape)
print(data.info())
print(data.describe())
print(data.isnull().sum())
print(data["Gender"].value_counts())
sns.countplot(x="Gender",data=data,palette="Set2")
plt.show()
x=["Female","Male"]
y=[56,44]
plt.pie(y,labels=x,autopct='%1.0f%%',pctdistance=0.75)
plt.show()
sns.histplot(data["Age"],kde=True)
plt.show()
sns.boxplot(x="Age",data=data)
plt.show()
sns.boxplot(x="Gender",y="Age",data=data,palette="Set2")
plt.show()
sns.histplot(data["Annual Income (k$)"],kde=True)
plt.show()
sns.boxplot(x="Gender",y="Annual Income (k$)",data=data,palette="Set2")
plt.show()
plt.scatter(x=data["Age"],y=data["Annual Income (k$)"],c="blue",s=10)
plt.xlabel("Age")
plt.ylabel("Annual Income (k$)")
plt.show()
sns.histplot(data["Spending Score (1-100)"])
plt.show()
sns.boxplot(x="Spending Score (1-100)",data=data)
plt.show()
plt.scatter(x=data["Age"],y=data["Spending Score (1-100)"])
plt.show()
# Suppression de l'identifiant
data.drop("CustomerID", axis=1, inplace=True)

# Encodage du genre
le = LabelEncoder()
data['Gender'] = le.fit_transform(data['Gender'])
Scaler=StandardScaler()
data_scaled=Scaler.fit_transform(data)
pca=PCA()
data_pca=pca.fit_transform(data_scaled)
var=pca.explained_variance_ratio_
plt.figure(figsize=(10,10))
B=[1,2,3,4]
plt.plot(B,var,c="red")
plt.show()
pca=PCA(n_components=2)
data_pca=pca.fit_transform(data_scaled)
inertia=[]
silhouette=[]
K=np.arange(2,20)
for k in K:
    model=KMeans(n_clusters=k)
    model.fit(data_pca)
    y_kmeans=model.predict(data_pca)
    inertia.append(model.inertia_)
    silhouette.append(silhouette_score(data_pca,y_kmeans))

plt.figure(figsize=(10,10))
plt.plot(K,inertia,c="blue")
plt.show()
plt.figure(figsize=(10,10))
plt.plot(K,silhouette,c="blue")
plt.show()

model=KMeans(n_clusters=5)
model.fit(data_pca)
y_kmeans=model.predict(data_pca)
print("inertia is :",model.inertia_)
print("silhouette is :",silhouette_score(data_pca,y_kmeans))

plt.figure(figsize=(10,10))
plt.scatter(data_pca[y_kmeans==0,0],data_pca[y_kmeans==0,1],c='red',label="cluster 1")
plt.scatter(data_pca[y_kmeans==1,0],data_pca[y_kmeans==1,1],c='blue',label="cluster 2")
plt.scatter(data_pca[y_kmeans==2,0],data_pca[y_kmeans==2,1],c='green',label="cluster 3")
plt.scatter(data_pca[y_kmeans==3,0],data_pca[y_kmeans==3,1],c='yellow',label="cluster 4")
plt.scatter(data_pca[y_kmeans==4,0],data_pca[y_kmeans==4,1],c='pink',label="cluster 5")
plt.scatter(model.cluster_centers_[:,0],model.cluster_centers_[:,1],c="black",label="cluster centers",marker="*",s=100)
plt.xlabel("pca 1")
plt.ylabel("pca 2")
plt.legend()
plt.show()

fig=plt.figure(figsize=(10,10))
ax=fig.add_subplot(projection="3d")
ax.scatter(data_scaled[y_kmeans==0,0],data_scaled[y_kmeans==0,1],data_scaled[y_kmeans==0,2],c="red",label="cluster 1")
ax.scatter(data_scaled[y_kmeans==1,0],data_scaled[y_kmeans==1,1],data_scaled[y_kmeans==1,2],c="blue",label="cluster 2")
ax.scatter(data_scaled[y_kmeans==2,0],data_scaled[y_kmeans==2,1],data_scaled[y_kmeans==2,2],c="green",label="cluster 3")
ax.scatter(data_scaled[y_kmeans==3,0],data_scaled[y_kmeans==3,1],data_scaled[y_kmeans==3,2],c="yellow",label="cluster 4")
ax.scatter(data_scaled[y_kmeans==4,0],data_scaled[y_kmeans==4,1],data_scaled[y_kmeans==4,2],c="pink",label="cluster 5")
#ax.scatter(model.cluster_centers_[:,0],model.cluster_centers_[:,1],model.cluster_centers_[:,2],c="black",label="cluster centers",marker="*",s=100)
ax.set_xlabel("age")
ax.set_ylabel("Annual Income (k$)")
ax.set_zlabel("Spending Score (1-100)")
ax.set_title("projection en 3d ")
plt.legend()
plt.show()