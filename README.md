# LeagueDrafter: ML-Powered Champion Draft Recommender for League of Legends

**LeagueDrafter** is an end-to-end machine learning project designed to predict League of Legends match outcomes and recommend optimal champion picks in real-time during a draft phase. By utilizing historical match data fetched from the Riot Games API, LeagueDrafter models team compositions, counters, and synergies to guide players toward the highest-probability win conditions.

This project is structured as a complete ML engineering pipeline—from automated data extraction and custom feature engineering to model training, evaluation, and live interactive prediction.

---

## 🚀 Key Features

- **Automated Data Ingestion:** Integrates directly with the **Riot Games Developer API** to retrieve ranked solo-queue match histories, parse participant data, and handle API rate limits gracefully.
- **Differential Team Representation (Feature Engineering):** Vectorizes drafts by encoding ally champions as `+1`, enemy champions as `-1`, and unpicked champions as `0`. This sparse differential vectorization allows a linear classifier to inherently learn both individual champion strengths and champion counters/synergies.
- **Predictive Modeling:** Trains a **Logistic Regression** classifier using `scikit-learn` to estimate win probabilities directly from the engineered team draft vectors.
- **Interactive CLI Draft Recommender:** A real-time helper script. Input the current champion drafts of both teams, select your desired role, and instantly receive the top 5 champion recommendations mapped to that role, ranked by their predicted win probability.
- **Role-Conflict Resolution:** Implements a rule-based constraint-satisfaction algorithm to validate and assign champion roles for complex multi-role champions.

---

## 📁 Repository Structure

```text
LeagueDrafter/
├── data/
│   └── LeagueChampions.csv    # Champion metadata mapping names to default lanes/roles
├── models/
│   └── .gitkeep               # Directory for serialized joblib model files (ignored in git)
├── src/
│   ├── main.py                # Data collection, API ingestion, and pre-processing pipeline
│   ├── predictor.py           # Feature engineering, model training, and performance evaluation
│   └── drafter.py             # Interactive CLI-based real-time draft recommendation tool
├── .env.example               # Template for environment variables (API Key, PUUID)
├── .gitignore                 # Custom Git exclusions (ignores raw datasets, models, env files)
├── README.md                  # Project documentation (this file)
└── requirements.txt           # Python package dependencies
```

---

## 🛠️ How It Works (The ML Architecture)

### 1. Custom Vectorization
Instead of using high-cardinality categorical variables or dense embeddings, LeagueDrafter represents a draft as a single sparse vector of length $N$ (where $N$ is the total number of champions, typically ~165+). 

Let $x \in \mathbb{R}^N$ represent the match vector:
$$x_i = \begin{cases} 
      +1 & \text{if champion } i \text{ is on the Ally team} \\
      -1 & \text{if champion } i \text{ is on the Enemy team} \\
       0 & \text{if champion } i \text{ is unpicked} 
   \end{cases}$$

This elegant representation has major benefits:
- **Low Feature Count:** $O(N)$ instead of $O(N^2)$ or $O(N \times 10)$.
- **Interpretability:** The weights assigned to the logistic regression model directly indicate champion strengths, counters, and synergies.
- **Symmetry:** It naturally guarantees that an exact mirror of a draft results in an exact inverse of the win probability ($P(\text{Win}) = 1 - P(\text{Loss})$).

### 2. Model Training
`predictor.py` splits the processed match datasets into train/test sets, trains the model, saves the serialized model weights (`logreg_model.pkl`), and outputs evaluation metrics (Accuracy, Confusion Matrix, Precision, Recall, and F1-Score).

---

## ⚡ Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/LeagueDrafter.git
cd LeagueDrafter
```

### 2. Set Up a Virtual Environment & Dependencies
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows, use: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the root directory based on `.env.example`:
```env
RIOT_API_KEY=RGAPI-your-actual-api-key
MY_PUUID=your-player-puuid
```

---

## 💻 Usage

### Step 1: Ingest New Match Data
Run `main.py` to query the Riot API, fetch match histories for the configured account, and append parsed drafts to the CSV dataset.
```bash
python src/main.py
```

### Step 2: Train and Evaluate the Model
Run `predictor.py` to load the dataset, vectorize team comps, train the Logistic Regression classifier, and save the model artifact to `models/logreg_model.pkl`.
```bash
python src/predictor.py
```

### Step 3: Run the Draft Recommender
Launch the interactive command-line drafter during hero selection. Input current drafts and your role to see the top champion recommendations:
```bash
python src/drafter.py
```

*Example CLI Flow:*
```text
Enter enemy champs separated by comma: Aatrox,Ahri,Lee Sin,Ezreal,Karma
Enter ally champs separated by comma: Ornn,Viego,Syndra,Jinx
What role are you playing (Top, Jgl, Mid, Bot, Sup): Sup

Recommended Picks for Sup role:
1. Thresh (Win Prob: 54.2%)
2. Lulu (Win Prob: 52.8%)
3. Nautilus (Win Prob: 51.5%)
4. Alistar (Win Prob: 50.9%)
5. Leona (Win Prob: 50.1%)
```

---

## 🔒 Security & Data Note
To adhere to best practices for data storage and repository size:
- All raw user match datasets (`data/*_Matches.csv`) and trained model binary files (`models/*.pkl`) are omitted from version control via `.gitignore`.
- Sibling files like the static champion-role database (`data/LeagueChampions.csv`) are maintained to ensure immediate repository clarity and ease of testing.
