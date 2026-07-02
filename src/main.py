import pandas as pd
import numpy as np
import os
import requests
from dotenv import load_dotenv
import time
import csv
load_dotenv()

def get_match_ids(game_name, tag_line, start, count):
    print("Start: ", start)
    API_KEY = os.getenv("RIOT_API_KEY")
    if not API_KEY:
        raise ValueError("API key not loaded properly")
    url = f"https://americas.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"

    headers = {
        "X-Riot-Token": API_KEY
    }

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
    else:
        print("Error:", response.status_code, response.text)
        return

    puuid = data["puuid"]

    url = f"https://americas.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"

    params = {
        "start":start,
        "count":count
    }

    response = requests.get(url, headers=headers, params=params)

    match_ids = response.json()
    return match_ids

def save_match_data(match_ids, file_name):
    API_KEY = os.getenv("RIOT_API_KEY")
    if not API_KEY:
        raise ValueError("API key not loaded properly")
    for match_id in match_ids:
        url = f"https://americas.api.riotgames.com/lol/match/v5/matches/{match_id}"
        headers = {
            "X-Riot-Token": API_KEY
        }

        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            match_data = response.json()
            info = match_data["info"]
            queue_id = info["queueId"]
            if queue_id not in [420]:
                print("Skipped (not ranked):", match_id)
                continue
            print("Processed:", match_id)
            with open(f"data/{file_name}.csv", mode='a', newline='') as file:
                writer = csv.writer(file)
                row = process_match(match_data)
                writer.writerow(row)

            

        else:
            print("Error:", response.status_code, match_id)
            continue

       

        time.sleep(1.2)

def process_match(match_data):
    MY_PUUID = os.getenv("MY_PUUID")
    info = match_data["info"]
    participants = info["participants"]

    team_100 = []
    team_200 = []
    my_team = 0
    win = None

    for p in participants:
        if p["puuid"] == MY_PUUID:
                my_team = p["teamId"]
                win = int(p["win"])
        if p["teamId"] == 100:
            team_100.append(p["championName"])
            
        else:
            team_200.append(p["championName"])
    if my_team == 100:
        row = team_100 + team_200 + [win]
    else:
        row = team_200 + team_100 + [win]
    return row

    
    


def assign_roles(team, champ_roles, my_role):
    # team is a list of strings with names, champ_roles is a 2d array
    # with string name first entry and second entry list of string roles
    assigned_roles = {}
    used_roles = set()
    used_roles.add(my_role)
    multi_role_champs = []

    for champ in team:
        champ = champ.strip()
        if champ not in champ_roles:
            return f"Unknown champion: {champ}"
        roles = champ_roles[champ]
        if len(roles) == 1:
            role = roles[0]
            if roles[0] not in used_roles:
                assigned_roles[champ] = role
                used_roles.add(role)
            else:
                return "conflict"
        else:
            multi_role_champs.append(champ)

        
    for champ in multi_role_champs:
        roles = champ_roles[champ]
        assigned = False
        for role in roles:
            if role not in used_roles:
                assigned_roles[champ] = role
                used_roles.add(role)
                assigned = True
                break
        
        if assigned == False:
            return "conflict"


    return assigned_roles


def main():
    match_ids = get_match_ids("DeltaEcho", "NA41",650,50)
    save_match_data(match_ids, "DeltaEcho_Matches")

if __name__ == "__main__":
    main()

# enemy = input("Enter enemy champs separated by comma: ").split(',')

# # enemy = input("Enter enemy champs separated by comma: ").split(',')
# df = pd.read_excel('data/LeagueChampions.xlsx')
# champ_roles_map = {
#     row["Name"]: [r.strip() for r in row["Roles"].split(",")]
#     for _, row in df.iterrows()
# }
# enemy_draft = assign_roles(enemy, champ_roles_map, "null")
# team = input("Enter team champs separated by comma: ").split(',')
# my_role = input("Enter your role: ")
# team_draft = assign_roles(team, champ_roles_map, my_role)
# possible_champs = []
# for champ, roles in champ_roles_map.items():
#     if champ not in team:
#         if champ not in enemy:
#             if my_role in roles:
#                 possible_champs.append(champ)
#                 if len(possible_champs) == 5:
#                     break

# print(possible_champs)


# print("This is your team: ", ",".join(team))
# print("This is enemy team: ", ",".join(enemy))





