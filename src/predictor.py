import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn import metrics
import joblib

def data_vectorizer(file_name):
    df = pd.read_csv(f"data/{file_name}.csv")
    champions = pd.read_csv("data/LeagueChampions.csv")["Name"].tolist()
    length = df.shape[0]
    ally_cols = df.columns[:5]
    enemy_cols = df.columns[5:10]
    ally_stack = df[ally_cols].stack()
    enemy_stack = df[enemy_cols].stack()
    ally_encoded = pd.get_dummies(ally_stack).groupby(level=0).sum()
    enemy_encoded = pd.get_dummies(enemy_stack).groupby(level=0).sum()
    x = ally_encoded.sub(enemy_encoded, fill_value=0)
    x = x.reindex(columns=champions, fill_value=0)
    print(len(x.columns))  # should match your champ list length
    y = df["win"]
    x = x.sort_index()
    y = y.loc[x.index]
    return x,y


x,y = data_vectorizer("DeltaEcho_Matches")

x_train, x_test, y_train, y_test = train_test_split(x, y, test_size = 0.25, random_state=35)
logreg = LogisticRegression(max_iter=100, random_state=35)

logreg.fit(x_train, y_train)
joblib.dump(logreg, "models/logreg_model.pkl")
y_pred = logreg.predict(x_test)

cnf_matrix = metrics.confusion_matrix(y_test, y_pred)
print(cnf_matrix)
print("Accuracy:", metrics.accuracy_score(y_test,y_pred))
print(metrics.classification_report(y_test, y_pred))
