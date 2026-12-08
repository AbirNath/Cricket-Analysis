import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BATTING_FILE = "Batting.csv"
MATCH_RESULTS_FILE = "MatchResults refined.xlsx"
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8


def find_col(df: pd.DataFrame, candidates: list[str]) -> str:
    lower_map = {col.strip().lower(): col for col in df.columns}
    for cand in candidates:
        if cand.lower() in lower_map:
            return lower_map[cand.lower()]
    raise KeyError(f"None of {candidates} found in columns: {list(df.columns)}")


def min_max_scale(series: pd.Series) -> pd.Series:
    min_val, max_val = series.min(), series.max()
    if pd.isna(min_val) or pd.isna(max_val) or max_val == min_val:
        return pd.Series(0.0, index=series.index)
    return ((series - min_val) / (max_val - min_val)) * 100.0


def save_barh_chart(
    labels, values, title: str, xlabel: str, filename: str, color: str = "#1f77b4"
) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(labels[::-1], values[::-1], color=color)
    ax.set_title(title, fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, filename), dpi=300)
    plt.close(fig)


def load_and_clean_data():
    batting_df = pd.read_csv(BATTING_FILE)
    batting_df.columns = batting_df.columns.str.strip()

    excel_file = pd.ExcelFile(MATCH_RESULTS_FILE)
    sheet_names = excel_file.sheet_names

    match_sheet = next(
        (s for s in sheet_names if "match" in s.lower() or "result" in s.lower()),
        sheet_names[0],
    )
    bowling_sheet = next(
        (s for s in sheet_names if "bowl" in s.lower()),
        sheet_names[1] if len(sheet_names) > 1 else None,
    )

    matches_df = pd.read_excel(MATCH_RESULTS_FILE, sheet_name=match_sheet)
    matches_df.columns = matches_df.columns.str.strip()

    bowling_df = None
    if bowling_sheet is not None:
        bowling_df = pd.read_excel(MATCH_RESULTS_FILE, sheet_name=bowling_sheet)
        bowling_df.columns = bowling_df.columns.str.strip()

        b_player_col = find_col(bowling_df, ["Player", "Bowler", "Name", "Player Name"])
        bowling_df = bowling_df.dropna(subset=[b_player_col])
        bowling_df = bowling_df[
            ~bowling_df[b_player_col].astype(str).str.lower().str.contains("total|summary")
        ].copy()

    player_col = find_col(batting_df, ["Player", "Batsman", "Batter", "Name", "Player Name"])
    runs_col = find_col(batting_df, ["Runs", "R", "Runs Scored"])
    balls_col = find_col(batting_df, ["Balls", "B", "BF", "Balls Faced"])
    fours_col = find_col(batting_df, ["4s", "Fours", "4"])
    sixes_col = find_col(batting_df, ["6s", "Sixes", "6"])

    for col in [runs_col, balls_col, fours_col, sixes_col]:
        batting_df[col] = pd.to_numeric(batting_df[col], errors="coerce").fillna(0)

    batting_df = batting_df.dropna(subset=[player_col]).copy()
    batting_df[player_col] = batting_df[player_col].astype(str).str.strip()

    batting_df["Boundary_Runs"] = (batting_df[fours_col] * 4) + (batting_df[sixes_col] * 6)
    batting_df["Strike_Rate"] = np.where(
        batting_df[balls_col] > 0,
        (batting_df[runs_col] / batting_df[balls_col]) * 100.0,
        0.0,
    )

    return batting_df, matches_df, bowling_df


def run_analysis():
    batting_df, matches_df, bowling_df = load_and_clean_data()

    player_col = find_col(batting_df, ["Player", "Batsman", "Batter", "Name", "Player Name"])
    team_col = find_col(batting_df, ["Team", "Batting Team", "Country"])
    opp_col = find_col(batting_df, ["Opponent", "Vs", "Opposition", "Against"])
    date_col = find_col(batting_df, ["Date", "Match Date", "Match_Date"])
    runs_col = find_col(batting_df, ["Runs", "R", "Runs Scored"])
    balls_col = find_col(batting_df, ["Balls", "B", "BF", "Balls Faced"])
    fours_col = find_col(batting_df, ["4s", "Fours", "4"])
    sixes_col = find_col(batting_df, ["6s", "Sixes", "6"])

    bat_summary = (
        batting_df.groupby(player_col, as_index=False)
        .agg(
            Runs=(runs_col, "sum"),
            Balls=(balls_col, "sum"),
            Fours=(fours_col, "sum"),
            Sixes=(sixes_col, "sum"),
            Boundary_Runs=("Boundary_Runs", "sum"),
            Innings=(runs_col, "count"),
        )
    )
    bat_summary["Strike_Rate"] = np.where(
        bat_summary["Balls"] > 0,
        (bat_summary["Runs"] / bat_summary["Balls"]) * 100.0,
        0.0,
    )
    bat_summary["Boundary_Pct"] = np.where(
        bat_summary["Runs"] > 0,
        (bat_summary["Boundary_Runs"] / bat_summary["Runs"]) * 100.0,
        0.0,
    )

    q1 = bat_summary.sort_values("Runs", ascending=False).head(10)
    print("\n=== Q1: Top 10 Batsmen by Total Runs ===")
    print(q1[[player_col, "Runs", "Balls", "Strike_Rate"]].to_string(index=False))
    save_barh_chart(
        q1[player_col].tolist(),
        q1["Runs"].tolist(),
        "Top 10 Batters by Total Runs",
        "Runs",
        "q1_top_10_batters.png",
    )

    q2 = (
        bat_summary[bat_summary["Balls"] >= 50]
        .sort_values("Strike_Rate", ascending=False)
        .head(10)
    )
    print("\n=== Q2: Top 10 Strike Rates (Min. 50 Balls) ===")
    print(q2[[player_col, "Runs", "Balls", "Strike_Rate"]].to_string(index=False))
    save_barh_chart(
        q2[player_col].tolist(),
        q2["Strike_Rate"].round(2).tolist(),
        "Top 10 Strike Rates (Minimum 50 Balls)",
        "Strike Rate",
        "q2_top_10_strike_rates.png",
    )

    most_fours = bat_summary.sort_values("Fours", ascending=False).iloc[0]
    most_sixes = bat_summary.sort_values("Sixes", ascending=False).iloc[0]
    print("\n=== Q3: Boundary Leaders ===")
    print(f"Most Fours: {most_fours[player_col]} ({int(most_fours['Fours'])} fours)")
    print(f"Most Sixes: {most_sixes[player_col]} ({int(most_sixes['Sixes'])} sixes)")

    winner_col = find_col(matches_df, ["Winner", "Winning Team", "Match Winner", "Result"])
    q4 = matches_df[winner_col].dropna().astype(str).str.strip().value_counts().reset_index()
    q4.columns = ["Team", "Wins"]
    print("\n=== Q4: Teams with the Most Wins ===")
    print(q4.head(10).to_string(index=False))
    save_barh_chart(
        q4.head(10)["Team"].tolist(),
        q4.head(10)["Wins"].tolist(),
        "Teams with the Most Match Wins",
        "Wins",
        "q4_most_wins.png",
    )

    idx_top_scorers = batting_df.groupby([date_col, team_col, opp_col])[runs_col].idxmax()
    q5 = batting_df.loc[
        idx_top_scorers, [date_col, player_col, team_col, opp_col, runs_col]
    ].sort_values(by=[date_col, runs_col], ascending=[True, False])
    print("\n=== Q5: Highest Run Scorer per Team Innings (Top 10 Rows) ===")
    print(q5.head(10).to_string(index=False))
    q5.to_csv(os.path.join(OUTPUT_DIR, "q5_highest_scorer_per_match.csv"), index=False)

    innings_col = next((c for c in batting_df.columns if "inning" in c.lower()), None)
    if innings_col:
        team_innings = (
            batting_df.groupby([date_col, team_col, innings_col], as_index=False)[runs_col]
            .sum()
            .rename(columns={runs_col: "Team_Runs"})
        )
        avg_by_situation = team_innings.groupby(innings_col)["Team_Runs"].mean()
        print("\n=== Q6: Batting First vs Chasing (Average Team Runs) ===")
        print(avg_by_situation.round(2))

        fig, ax = plt.subplots(figsize=(7, 5))
        labels = ["Batting First", "Chasing"]
        vals = avg_by_situation.values[:2]
        ax.bar(labels, vals, color=["#1f77b4", "#2dd4bf"], width=0.5)
        ax.set_title("Batting First vs Chasing — Average Runs", fontweight="bold")
        ax.set_ylabel("Average Team Runs")
        plt.tight_layout()
        plt.savefig(os.path.join(OUTPUT_DIR, "q6_batting_first_vs_chasing.png"), dpi=300)
        plt.close(fig)

    bowl_summary = None
    if bowling_df is not None:
        b_player_col = find_col(bowling_df, ["Player", "Bowler", "Name", "Player Name"])
        wickets_col = find_col(bowling_df, ["Wickets", "W", "Wkts"])
        econ_col = find_col(bowling_df, ["Economy", "Econ", "ER", "Economy Rate"])

        bowling_df[wickets_col] = pd.to_numeric(bowling_df[wickets_col], errors="coerce").fillna(0)
        bowling_df[econ_col] = pd.to_numeric(bowling_df[econ_col], errors="coerce")

        bowl_summary = (
            bowling_df.groupby(b_player_col, as_index=False)
            .agg(Wickets=(wickets_col, "sum"), Avg_Economy=(econ_col, "mean"))
            .rename(columns={b_player_col: player_col})
        )
        q7 = bowl_summary.sort_values(["Wickets", "Avg_Economy"], ascending=[False, True]).head(10)
        print("\n=== Q7: Top 10 Bowlers by Wickets & Economy ===")
        print(q7.to_string(index=False))
        save_barh_chart(
            q7[player_col].tolist(),
            q7["Wickets"].tolist(),
            "Top 10 Bowlers by Wickets",
            "Wickets",
            "q7_top_10_bowlers.png",
            color="#8b5cf6",
        )

    q8 = bat_summary.sort_values("Boundary_Runs", ascending=False).head(10)
    high_boundary_sr = bat_summary[bat_summary["Boundary_Pct"] >= 60]["Strike_Rate"].mean()
    other_sr = bat_summary[bat_summary["Boundary_Pct"] < 60]["Strike_Rate"].mean()
    print("\n=== Q8: Top 10 Players by Boundary Runs ===")
    print(q8[[player_col, "Boundary_Runs", "Boundary_Pct", "Strike_Rate"]].to_string(index=False))
    print(f"Avg SR (Boundary % >= 60%): {high_boundary_sr:.2f} vs Others: {other_sr:.2f}")
    save_barh_chart(
        q8[player_col].tolist(),
        q8["Boundary_Runs"].tolist(),
        "Top Players by Boundary Runs",
        "Boundary Runs",
        "q8_boundary_leaders.png",
    )

    bat_summary["PPS"] = (
        0.45 * min_max_scale(bat_summary["Runs"])
        + 0.25 * min_max_scale(bat_summary["Strike_Rate"])
        + 0.10 * min_max_scale(bat_summary["Fours"])
        + 0.10 * min_max_scale(bat_summary["Sixes"])
        + 0.10 * min_max_scale(bat_summary["Balls"])
    ).round(2)

    q9 = bat_summary.sort_values("PPS", ascending=False).head(20)
    print("\n=== Q9: Top 20 Batsmen by Player Performance Score (PPS) ===")
    print(q9[[player_col, "Runs", "Strike_Rate", "Fours", "Sixes", "PPS"]].to_string(index=False))
    q9.to_csv(os.path.join(OUTPUT_DIR, "q9_top_20_pps.csv"), index=False)
    save_barh_chart(
        q9.head(10)[player_col].tolist(),
        q9.head(10)["PPS"].tolist(),
        "Top 10 Player Performance Scores (PPS)",
        "PPS Score",
        "q9_top_10_pps.png",
    )

    if bowl_summary is not None:
        all_round = pd.merge(bat_summary, bowl_summary, on=player_col, how="inner")
        all_round = all_round[all_round["Wickets"] >= 1].copy()

        player_team = batting_df.groupby(player_col)[team_col].agg(lambda x: x.mode().iloc[0])
        all_round["Team"] = all_round[player_col].map(player_team)
        team_wins = q4.set_index("Team")["Wins"].to_dict()
        all_round["Team_Wins"] = all_round["Team"].map(team_wins).fillna(0)

        inv_econ = np.where(all_round["Avg_Economy"] > 0, 1.0 / all_round["Avg_Economy"], 0.0)
        all_round["Inv_Econ"] = inv_econ

        all_round["MIS"] = (
            0.20 * min_max_scale(all_round["Runs"])
            + 0.10 * min_max_scale(all_round["Strike_Rate"])
            + 0.10 * min_max_scale(all_round["Boundary_Runs"])
            + 0.30 * min_max_scale(all_round["Wickets"])
            + 0.15 * min_max_scale(all_round["Inv_Econ"])
            + 0.15 * min_max_scale(all_round["Team_Wins"])
        ).round(2)

        q10 = all_round.sort_values("MIS", ascending=False).head(10)
        print("\n=== Q10: Top 10 All-Rounders by Match Impact Score (MIS) ===")
        print(q10[[player_col, "Runs", "Wickets", "Avg_Economy", "MIS"]].to_string(index=False))
        q10.to_csv(os.path.join(OUTPUT_DIR, "q10_top_10_all_rounders_mis.csv"), index=False)
        save_barh_chart(
            q10[player_col].tolist(),
            q10["MIS"].tolist(),
            "Top 10 All-Round Match Impact Scores (MIS)",
            "MIS Score",
            "q10_top_10_mis.png",
            color="#0d9488",
        )

    print(f"\nAnalysis complete! All charts and CSV outputs saved to './{OUTPUT_DIR}/'.")


if __name__ == "__main__":
    run_analysis()