import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import sklearn
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVR
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import confusion_matrix , accuracy_score,precision_score,recall_score,f1_score,classification_report
from sklearn.preprocessing import LabelEncoder


#explore data
data=pd.read_csv("train (1).csv")
print(data.columns)
print(data.shape)
print(data.info())
print(data.describe())
print(data.isnull().sum())



#clean data
data=data.drop(columns={"Name","Parch","Ticket","Fare","Embarked","Cabin"})
print(data.info())
data["Age"]=data["Age"].fillna(data["Age"].median())
data=data.dropna()
print(data.isnull().sum())

#data annalysis
print(data["Survived"].value_counts())
sns.countplot(x="Survived",data=data,hue="Sex")
plt.show()
sns.boxplot(x="Survived",data=data)
plt.show()
print(data["Pclass"].value_counts())
sns.countplot(x="Pclass",data=data,hue="Sex")
plt.show()
sns.boxplot(x="Pclass",data=data)
plt.show()
print(data["Sex"].value_counts())
sns.countplot(x="Sex",data=data,hue="Survived")
plt.show()
sns.histplot(data["Age"],kde=True)
plt.show()
sns.stripplot(x="Survived",y="Age",data=data,hue="Sex")
plt.show()

#tranform of data
LE=LabelEncoder()
data["Sex"]=LE.fit_transform(data["Sex"])
data["Sex"]=data["Sex"].astype(int)
print(data.info())


#create model
x=data.drop(columns="Survived")
y=data["Survived"]
x_train,x_test,y_train,y_test=train_test_split(x,y,test_size=0.2)
L=[DecisionTreeClassifier(),RandomForestClassifier(),KNeighborsClassifier(),LogisticRegression(),
   GradientBoostingClassifier()]
acc=[]
for model in L:
    model.fit(x_train,y_train)
    y_pred=model.predict(x_test)
    acc.append(accuracy_score(y_pred,y_test))

print(acc)
frame=pd.DataFrame({"Algorithms":L,"acuuracy":acc})
print(frame)