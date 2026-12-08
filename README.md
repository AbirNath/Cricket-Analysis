# Cricket-Analysis

A Data Science project analyzing cricket batting, bowling, and match outcome datasets to derive statistical insights and build custom multi-factor player ranking models.

## Student Information
- **Name:** Abir Nath
- **Course:** Data Science (MCA)
- **Semester / Year:** 3rd Semester / 2nd Year
- **Student Code:** `BWU/MCA/25/015`
- **Roll No:** `25102410015`
- **Registration No:** `25102005091 of 2025-2026`
- **Institution:** Brainware University

---

## Project Overview
This project cleans, aggregates, and visualizes **745 batting records** and **564 player-level bowling records** across **45 matches (90 team innings)** to answer 10 analytical questions:
1. Top 10 batsmen by total runs scored.
2. Top 10 players with the highest strike rate (minimum 50 balls faced).
3. Leaders in total fours and total sixes.
4. Most successful teams by total match wins.
5. Highest run scorer in every match / team innings.
6. Performance comparison: Batting First vs. Chasing.
7. Top 10 bowlers by total wickets and average economy rate.
8. Boundary scoring leaders and strike rate correlation.
9. Custom **Player Performance Score (PPS)** ranking the top 20 batsmen.
10. Custom **Match Impact Score (MIS)** ranking the top 10 all-rounders.

---

## Scoring Models

### 1. Player Performance Score (PPS)
Normalized (0–100) weighted composite score for batters:
- **45%** Total Runs
- **25%** Strike Rate
- **10%** Fours
- **10%** Sixes
- **10%** Balls Faced (Volume)

### 2. Match Impact Score (MIS)
Normalized (0–100) all-rounder impact model (filtered for players with ≥ 1 wicket):
- **20%** Runs
- **10%** Strike Rate
- **10%** Boundary Contribution
- **30%** Wickets Taken
- **15%** Economy Score (Inverse Economy Rate)
- **15%** Match-Result Win Contribution

---

## Key Findings
- **Top Run Scorer:** Sahibzada Farhan (383 runs)
- **Highest Individual Innings:** Yuvraj Samra (110 runs)
- **Highest Strike Rate (Min. 50 Balls):** Mitchell Marsh (196.67)
- **Top Wicket-Taker:** Shadley van Schalkwyk (13 wickets)
- **Most Successful Team:** South Africa (6 wins)
- **Chasing vs. Batting First:** Chasing teams have a slight edge in win rate (51.1% vs. 48.9%), while teams batting first average more runs (166.2 vs. 146.7).
- **Top All-Rounder (MIS):** Hardik Pandya (52.62)

---

## Repository Structure
```text
Cricket-Analysis/
├── Batting.csv
├── MatchResults refined.xlsx
├── cricket_analysis.py
├── cricket_analysis_final.html
├── outputs/
└── README.md
```

---

## How to Run Locally
1. Clone this repository:
   ```bash
   git clone https://github.com/<your-username>/Cricket-Analysis.git
   cd Cricket-Analysis
   ```
2. Install the required Python libraries:
   ```bash
   pip install pandas numpy matplotlib openpyxl
   ```
3. Run the analysis script:
   ```bash
   python cricket_analysis.py
   ```
4. View the generated charts and CSV reports inside the `outputs/` directory.