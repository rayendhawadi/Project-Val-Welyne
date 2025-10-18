import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn import svm
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score
from sklearn.metrics import confusion_matrix
from sklearn.preprocessing import LabelEncoder
from imblearn.over_sampling import RandomOverSampler
from imblearn.under_sampling import RandomUnderSampler

#Explore data
data=pd.read_csv("train.csv")
data=data.fillna({"Age":data.Age.mean()})
data=data.drop(["Cabin","Ticket","Embarked","Name"],axis=1)
print(data.shape)
print(data.info())
print(data.describe())


#Analyse des données
sns.histplot(x="Age",data=data)
plt.show()
sns.countplot(x="Survived",data=data,hue="Sex")
plt.show()
sns.countplot(x="Survived",data=data,hue="Pclass")
plt.show()


#transformation du données
LE=LabelEncoder()
data["Sex"]=LE.fit_transform(data["Sex"])
data["Sex"]=data["Sex"].astype(int)
sns.heatmap(data.corr(),annot=True,cmap="Blues")
plt.show()


#creation of model
x=data.drop("Survived",axis=1)
y=data["Survived"]
ROS=RandomOverSampler(random_state=100)
new_x,new_y=ROS.fit_resample(x,y)
x_train,x_test,y_train,y_test=train_test_split(new_x,new_y,test_size=0.2,random_state=100)
sns.countplot(x="Survived",data=data)
print(new_y.value_counts())
model=RandomForestClassifier(n_estimators=500,random_state=42,class_weight="balanced")
model.fit(x_train,y_train)
y_pred=model.predict(x_test)
acc=accuracy_score(y_test,y_pred)
prec=precision_score(y_test,y_pred)
recall=recall_score(y_test,y_pred)
f1=f1_score(y_test,y_pred)
print("The Accuracy   of the model is : ",round(acc*100,2),"%")
print("The Precision  of the model is : ",round(prec*100,2),"%")
print("The Recall     of the model is : ",round(recall*100,2),"%")
print("The F1         of the model is : ",round(f1*100,2),"%")


#testing with test.csv and gender_submission
data_test=pd.read_csv("test.csv")
data_test=data_test.fillna({"Age":data.Age.mean()})
data_test=data_test.drop(["Cabin","Ticket","Embarked","Name"],axis=1)
LE=LabelEncoder()
data_test["Sex"]=LE.fit_transform(data_test["Sex"])
data_test["Sex"]=data_test["Sex"].astype(int)
y_pred_test=model.predict(data_test)
final_data_gender_submission=pd.DataFrame({"PassengerId":data_test["PassengerId"],"Survived":y_pred_test})
print(final_data_gender_submission)
