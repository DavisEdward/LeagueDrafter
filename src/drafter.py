import joblib
from main import assign_roles
import pandas as pd

def build_vector(allies, enemies, champions):
    vec = pd.Series(0, index=champions)

    for champ in allies:
        if champ in vec:
            vec[champ] = 1

    for champ in enemies:
        if champ in vec:
            vec[champ] = -1

    return vec

def recommend_picks(allies, enemies, role, model, champions, champ_roles_map):
    base_vec = build_vector(allies, enemies, champions)

    candidates = []

    for champ in champions:
        if champ in allies or champ in enemies:
            continue

        if role not in champ_roles_map.get(champ, []):
            continue

        test_vec = base_vec.copy()
        test_vec[champ] = 1

        prob = model.predict_proba(test_vec.to_frame().T)[0][1]

        candidates.append((champ, prob))

    candidates.sort(key=lambda x: x[1], reverse=True)

    return candidates[:5]

model = joblib.load("models/logreg_model.pkl") 
enemy = input("Enter enemy champs separated by comma: ").split(',')
ally = input("Enter ally champs separated by comma: ").split(',')
my_role = input("What role are you playing (Top, Jgl, Mid, Bot, Sup): ")

df = pd.read_csv('data/LeagueChampions.csv')
champ_roles_map = {
    row["Name"]: [r.strip() for r in row["Roles"].split(",")]
    for _, row in df.iterrows()
}
champions = df["Name"].tolist()

recommended_picks = recommend_picks(ally, enemy, my_role, model, champions, champ_roles_map)

print(recommended_picks)
        

