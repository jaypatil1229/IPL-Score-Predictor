# import pandas as pd
# import numpy as np
# from sklearn.model_selection import train_test_split
# from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
# from sklearn.metrics import mean_absolute_error, accuracy_score
# from sklearn.preprocessing import LabelEncoder
# import pickle

# # Load the data
# data = pd.read_excel('players.xlsx')

# # Data preprocessing
# # Calculate player strength score (combining various metrics)
# data['Player_Strength'] = (
#     data['Total_Runs'] * 0.3 + 
#     data['Batting_Average'] * 20 + 
#     data['Batting_Strike_Rate'] * 0.2
# )

# # For bowlers, adjust their strength
# bowlers_mask = data['Role'].str.contains('Bowler')
# data.loc[bowlers_mask, 'Player_Strength'] = (
#     1000 / (data['Batting_Average'] + 1) +  # Lower average is better for bowlers
#     data['Batting_Strike_Rate'] * 0.1       # Lower strike rate is better for bowlers
# )

# # For all-rounders, take a balance
# allrounders_mask = data['Role'].str.contains('All-rounder')
# data.loc[allrounders_mask, 'Player_Strength'] = data.loc[allrounders_mask, 'Player_Strength'] * 0.7 + (
#     500 / (data.loc[allrounders_mask, 'Batting_Average'] + 1) +
#     data.loc[allrounders_mask, 'Batting_Strike_Rate'] * 0.1
# ) * 0.3

# # Encode categorical variables
# label_encoders = {}
# categorical_cols = ['Team', 'Role', 'Stadium_Name', 'Pitch_Type_Preference']
# for col in categorical_cols:
#     le = LabelEncoder()
#     data[col] = le.fit_transform(data[col])
#     label_encoders[col] = le

# # Save the original team names mapping for reference
# team_mapping = dict(zip(label_encoders['Team'].transform(label_encoders['Team'].classes_), 
#                      label_encoders['Team'].classes_))

# def simulate_match_data(players_df, num_matches=1000):
#     matches = []
    
#     # Get all teams with at least 11 players
#     team_counts = players_df['Team'].value_counts()
#     valid_teams = team_counts[team_counts >= 11].index.tolist()
    
#     if len(valid_teams) < 2:
#         raise ValueError("Need at least 2 teams with 11+ players to simulate matches")
    
#     pitch_types = players_df['Pitch_Type_Preference'].unique()
#     stadiums = players_df['Stadium_Name'].unique()
    
#     # Ensure all teams are included in simulation
#     for i in range(num_matches):
#         # Cycle through teams to ensure all are included
#         team1_idx = i % len(valid_teams)
#         team2_idx = (i + 1) % len(valid_teams)
#         team1, team2 = valid_teams[team1_idx], valid_teams[team2_idx]
        
#         # Randomly select pitch type and stadium
#         pitch_type = np.random.choice(pitch_types)
#         stadium = np.random.choice(stadiums)
        
#         # Get players from each team
#         team1_players = players_df[players_df['Team'] == team1].sample(11, replace=True)  # Allow replacement if needed
#         team2_players = players_df[players_df['Team'] == team2].sample(11, replace=True)
        
#         # Calculate team strengths
#         team1_strength = team1_players['Player_Strength'].sum()
#         team2_strength = team2_players['Player_Strength'].sum()
        
#         # Calculate runs with factors
#         pitch_factor = 1.0
#         if pitch_type == 0:  # Flat Track
#             pitch_factor = 1.1
#         elif pitch_type == 1:  # Green
#             pitch_factor = 0.9
#         elif pitch_type == 2:  # Dusty
#             pitch_factor = 1.0
        
#         stadium_factor = 1.0 + (stadium % 3) * 0.1
#         base_runs = 160
        
#         # Calculate runs with randomness
#         team1_runs = base_runs * (team1_strength / (team1_strength + team2_strength)) * 2
#         team1_runs = team1_runs * pitch_factor * stadium_factor + np.random.normal(0, 10)
        
#         team2_runs = base_runs * (team2_strength / (team1_strength + team2_strength)) * 2
#         team2_runs = team2_runs * pitch_factor * stadium_factor + np.random.normal(0, 10)
        
#         # Clip to reasonable range and determine winner
#         match_features = {
#             'Team1': team1,
#             'Team2': team2,
#             'Pitch_Type': pitch_type,
#             'Stadium': stadium,
#             'Team1_Player_Strength': team1_strength,
#             'Team2_Player_Strength': team2_strength,
#             'Team1_Runs': max(100, min(250, team1_runs)),
#             'Team2_Runs': max(100, min(250, team2_runs)),
#             'Winner': 1 if team1_runs > team2_runs else 0
#         }
#         matches.append(match_features)
    
#     return pd.DataFrame(matches)

# # Generate simulated match data ensuring all teams are included
# match_data = simulate_match_data(data, num_matches=5000)

# # Prepare features and targets
# X = match_data[['Team1', 'Team2', 'Pitch_Type', 'Stadium', 'Team1_Player_Strength', 'Team2_Player_Strength']]
# y_runs = match_data[['Team1_Runs', 'Team2_Runs']]
# y_winner = match_data['Winner']

# # Split data
# X_train, X_test, y_runs_train, y_runs_test, y_winner_train, y_winner_test = train_test_split(
#     X, y_runs, y_winner, test_size=0.2, random_state=42)

# # Train models
# runs_model = RandomForestRegressor(n_estimators=100, random_state=42)
# runs_model.fit(X_train, y_runs_train)

# winner_model = RandomForestClassifier(n_estimators=100, random_state=42)
# winner_model.fit(X_train, y_winner_train)

# # Evaluate
# runs_pred = runs_model.predict(X_test)
# print(f"Runs MAE Team1: {mean_absolute_error(y_runs_test['Team1_Runs'], runs_pred[:, 0])}")
# print(f"Runs MAE Team2: {mean_absolute_error(y_runs_test['Team2_Runs'], runs_pred[:, 1])}")

# winner_pred = winner_model.predict(X_test)
# print(f"Winner Accuracy: {accuracy_score(y_winner_test, winner_pred)}")

# # Save models with additional metadata
# with open('ipl_models.pkl', 'wb') as f:
#     pickle.dump({
#         'runs_model': runs_model,
#         'winner_model': winner_model,
#         'label_encoders': label_encoders,
#         'team_mapping': team_mapping,
#         'feature_names': X.columns.tolist()
#     }, f)

# def predict_match(team1_players, team2_players, pitch_type, stadium, players_df, models):
#     # Validate inputs
#     if len(team1_players) != 11 or len(team2_players) != 11:
#         raise ValueError("Must select exactly 11 players for each team")
    
#     # Verify all players exist
#     missing_players = [p for p in team1_players + team2_players if p not in players_df['Player_Name'].values]
#     if missing_players:
#         raise ValueError(f"Players not found: {missing_players}")
    
#     # Get teams (using mode in case of mixed teams)
#     team1 = players_df[players_df['Player_Name'].isin(team1_players)]['Team'].mode()[0]
#     team2 = players_df[players_df['Player_Name'].isin(team2_players)]['Team'].mode()[0]
    
#     # Get team names from encoding
#     team1_name = models['team_mapping'].get(team1, f"Unknown Team ({team1})")
#     team2_name = models['team_mapping'].get(team2, f"Unknown Team ({team2})")
    
#     # Encode all features with error handling
#     try:
#         team1_encoded = models['label_encoders']['Team'].transform([team1_name])[0]
#         team2_encoded = models['label_encoders']['Team'].transform([team2_name])[0]
#         pitch_type_encoded = models['label_encoders']['Pitch_Type_Preference'].transform([pitch_type])[0]
#         stadium_encoded = models['label_encoders']['Stadium_Name'].transform([stadium])[0]
#     except ValueError as e:
#         available_teams = list(models['team_mapping'].values())
#         available_pitches = models['label_encoders']['Pitch_Type_Preference'].classes_
#         available_stadiums = models['label_encoders']['Stadium_Name'].classes_
#         raise ValueError(
#             f"Invalid input. Available teams: {available_teams}\n"
#             f"Available pitches: {available_pitches}\n"
#             f"Available stadiums: {available_stadiums}"
#         ) from e
    
#     # Calculate strengths
#     team1_strength = players_df[players_df['Player_Name'].isin(team1_players)]['Player_Strength'].sum()
#     team2_strength = players_df[players_df['Player_Name'].isin(team2_players)]['Player_Strength'].sum()
    
#     # Prepare input
#     input_features = np.array([[
#         team1_encoded,
#         team2_encoded,
#         pitch_type_encoded,
#         stadium_encoded,
#         team1_strength,
#         team2_strength
#     ]])
    
#     # Predict
#     runs_pred = models['runs_model'].predict(input_features)
#     winner_pred = models['winner_model'].predict(input_features)
    
#     return {
#         'team1': team1_name,
#         'team2': team2_name,
#         'team1_runs': round(runs_pred[0][0]),
#         'team2_runs': round(runs_pred[0][1]),
#         'winner': team1_name if winner_pred[0] == 1 else team2_name
#     }

# # Example usage
# if __name__ == "__main__":
#     # Load models
#     with open('ipl_models.pkl', 'rb') as f:
#         models = pickle.load(f)
    
#     # Print available teams for reference
#     print("Available teams for prediction:")
#     for code, name in models['team_mapping'].items():
#         print(f"{code}: {name}")
    
#     # Get sample players from first two available teams
#     available_teams = list(models['team_mapping'].values())
#     team1_sample = data[data['Team'] == models['label_encoders']['Team'].transform([available_teams[0]])[0]].sample(11)['Player_Name'].tolist()
#     team2_sample = data[data['Team'] == models['label_encoders']['Team'].transform([available_teams[1]])[0]].sample(11)['Player_Name'].tolist()
    
#     # Make prediction
#     try:
#         prediction = predict_match(
#             team1_sample, 
#             team2_sample, 
#             'Flat Track', 
#             'M. Chinnaswamy Stadium', 
#             data, 
#             models
#         )
        
#         print("Player List:\n")
#         print(f"{prediction['team1']}: {team1_sample}")
#         print(f"{prediction['team2']}: {team2_sample}")

#         print("\nMatch Prediction:")
#         print(f"{prediction['team1']}: {prediction['team1_runs']} runs")
#         print(f"{prediction['team2']}: {prediction['team2_runs']} runs")
#         print(f"Predicted Winner: {prediction['winner']}")
#     except ValueError as e:
#         print(f"Error: {str(e)}")



import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import pickle

# Load and preprocess data (same as before)
data = pd.read_excel('players.xlsx')
data['Player_Strength'] = (
    data['Total_Runs'] * 0.3 + 
    data['Batting_Average'] * 20 + 
    data['Batting_Strike_Rate'] * 0.2
)
bowlers_mask = data['Role'].str.contains('Bowler')
data.loc[bowlers_mask, 'Player_Strength'] = (
    1000 / (data['Batting_Average'] + 1) + 
    data['Batting_Strike_Rate'] * 0.1
)
allrounders_mask = data['Role'].str.contains('All-rounder')
data.loc[allrounders_mask, 'Player_Strength'] = (
    data.loc[allrounders_mask, 'Player_Strength'] * 0.7 + 
    (500 / (data.loc[allrounders_mask, 'Batting_Average'] + 1) +
    data.loc[allrounders_mask, 'Batting_Strike_Rate'] * 0.1
)) * 0.3

label_encoders = {}
categorical_cols = ['Team', 'Role', 'Stadium_Name', 'Pitch_Type_Preference']
for col in categorical_cols:
    le = LabelEncoder()
    data[col] = le.fit_transform(data[col])
    label_encoders[col] = le

# Load trained models
with open('ipl_models.pkl', 'rb') as f:
    models = pickle.load(f)
    team_mapping = models['team_mapping']
    pitch_types = models['label_encoders']['Pitch_Type_Preference'].classes_
    stadiums = models['label_encoders']['Stadium_Name'].classes_

def get_user_input():
    """Interactive CLI for user input"""
    print("\nAvailable Teams:")
    for code, name in team_mapping.items():
        print(f"{code}: {name}")
    
    # Select teams
    while True:
        try:
            team1_code = int(input("\nEnter Team 1 code: "))
            team2_code = int(input("Enter Team 2 code: "))
            if team1_code not in team_mapping or team2_code not in team_mapping:
                raise ValueError("Invalid team code")
            if team1_code == team2_code:
                raise ValueError("Teams must be different")
            break
        except ValueError as e:
            print(f"Error: {e}. Please try again.")
    
    team1_name = team_mapping[team1_code]
    team2_name = team_mapping[team2_code]
    
    # Show players for selected teams
    print(f"\nPlayers for {team1_name}:")
    team1_players = data[data['Team'] == team1_code]['Player_Name'].tolist()
    for i, player in enumerate(team1_players, 1):
        print(f"{i}. {player}")
    
    print(f"\nPlayers for {team2_name}:")
    team2_players = data[data['Team'] == team2_code]['Player_Name'].tolist()
    for i, player in enumerate(team2_players, 1):
        print(f"{i}. {player}")
    
    # Select 11 players for each team
    def select_players(team_name, available_players):
        print(f"\nSelect 11 players for {team_name} (enter numbers separated by spaces):")
        while True:
            try:
                selections = list(map(int, input().split()))
                if len(selections) != 11:
                    raise ValueError("Exactly 11 players required")
                if any(s < 1 or s > len(available_players) for s in selections):
                    raise ValueError("Invalid player number")
                return [available_players[s-1] for s in selections]
            except ValueError as e:
                print(f"Error: {e}. Please try again.")
    
    selected_team1 = select_players(team1_name, team1_players)
    selected_team2 = select_players(team2_name, team2_players)
    
    # Select pitch and stadium
    print("\nAvailable Pitch Types:")
    for i, pitch in enumerate(pitch_types, 1):
        print(f"{i}. {pitch}")
    pitch_choice = int(input("Select pitch type (1-3): ")) - 1
    pitch_type = pitch_types[pitch_choice]
    
    print("\nAvailable Stadiums:")
    for i, stadium in enumerate(stadiums, 1):
        print(f"{i}. {stadium}")
    stadium_choice = int(input("Select stadium (1-10): ")) - 1
    stadium = stadiums[stadium_choice]
    
    return selected_team1, selected_team2, pitch_type, stadium

def predict_match(team1_players, team2_players, pitch_type, stadium, players_df, models):
    """Make prediction with proper team encoding"""
    # Get teams
    team1 = players_df[players_df['Player_Name'].isin(team1_players)]['Team'].mode()[0]
    team2 = players_df[players_df['Player_Name'].isin(team2_players)]['Team'].mode()[0]
    
    # Encode features
    team1_encoded = models['label_encoders']['Team'].transform([team_mapping[team1]])[0]
    team2_encoded = models['label_encoders']['Team'].transform([team_mapping[team2]])[0]
    pitch_type_encoded = models['label_encoders']['Pitch_Type_Preference'].transform([pitch_type])[0]
    stadium_encoded = models['label_encoders']['Stadium_Name'].transform([stadium])[0]
    
    # Calculate strengths
    team1_strength = players_df[players_df['Player_Name'].isin(team1_players)]['Player_Strength'].sum()
    team2_strength = players_df[players_df['Player_Name'].isin(team2_players)]['Player_Strength'].sum()
    
    # Predict
    input_features = np.array([[
        team1_encoded, team2_encoded, pitch_type_encoded, 
        stadium_encoded, team1_strength, team2_strength
    ]])
    runs_pred = models['runs_model'].predict(input_features)
    winner_pred = models['winner_model'].predict(input_features)
    
    return {
        'team1': team_mapping[team1],
        'team2': team_mapping[team2],
        'team1_runs': round(runs_pred[0][0]),
        'team2_runs': round(runs_pred[0][1]),
        'winner': team_mapping[team1] if winner_pred[0] == 1 else team_mapping[team2]
    }

def main():
    print("IPL Match Predictor")
    print("-------------------")
    
    while True:
        try:
            # Get user input
            team1_players, team2_players, pitch_type, stadium = get_user_input()
            
            # Make prediction
            prediction = predict_match(
                team1_players, team2_players, 
                pitch_type, stadium, data, models
            )
            
            # Display results
            print("\nMatch Prediction:")
            print("----------------")
            print(f"{prediction['team1']}: {prediction['team1_runs']} runs")
            print(f"{prediction['team2']}: {prediction['team2_runs']} runs")
            print(f"Predicted Winner: {prediction['winner']}")
            
            # Continue?
            if input("\nPredict another match? (y/n): ").lower() != 'y':
                break
                
        except Exception as e:
            print(f"\nError: {str(e)}")
            print("Please try again.\n")

if __name__ == "__main__":
    main()