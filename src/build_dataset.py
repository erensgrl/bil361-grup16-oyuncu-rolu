"""
Wyscout JSON dosyalarından anonim BIL361_Grup16_Veri.csv tablosunu üretir.
Girdi (aynı klasörde veya RAW_DIR içinde):
  - players.json
  - teams.json
  - events_England.json, events_Spain.json, events_Italy.json,
    events_Germany.json, events_France.json
Çıktı:
  - data/BIL361_Grup16_Veri.csv (2568 satır x 32 sütun, playerId ve oyuncu adı YOK)
"""

from pathlib import Path
import numpy as np
import pandas as pd

RAW_DIR = Path("data/raw")  # JSON dosyalarının bulunduğu klasör
OUT_PATH = Path("data/BIL361_Grup16_Veri.csv")
LEAGUES = ["England", "Spain", "Italy", "Germany", "France"]


def parse_tags(tags_col):
    """tags2name.csv sözlüğüne göre etiket bayraklarını çıkarır:
    1801: İsabetli, 101: Gol, 301: Asist, 302: Kilit Pas, 1401: Pas Arası
    """
    acc, goal, ast, kp, inter = [], [], [], [], []
    for tags in tags_col:
        if isinstance(tags, list):
            ids = {t.get("id") for t in tags}
            acc.append(1801 in ids)
            goal.append(101 in ids)
            ast.append(301 in ids)
            kp.append(302 in ids)
            inter.append(1401 in ids)
        else:
            acc.append(False)
            goal.append(False)
            ast.append(False)
            kp.append(False)
            inter.append(False)
    return acc, goal, ast, kp, inter


def build_dataset(raw_dir: Path = RAW_DIR, out_path: Path = OUT_PATH) -> pd.DataFrame:
    # 1. Oyuncu profili (oyuncu adı alınmaz; wyId yalnızca birleştirme anahtarıdır)
    players = pd.read_json(raw_dir / "players.json")
    players["role_code"] = players["role"].apply(
        lambda x: x.get("code2") if isinstance(x, dict) else None
    )
    players_clean = players[
        ["wyId", "currentTeamId", "role_code", "foot", "height", "weight", "birthDate"]
    ].rename(columns={"wyId": "playerId"})

    # 2. Kulüp adları (teams.json)
    teams = pd.read_json(raw_dir / "teams.json")[["wyId", "name"]].rename(
        columns={"wyId": "currentTeamId", "name": "team_name"}
    )
    players_clean = pd.merge(
        players_clean, teams, on="currentTeamId", how="left"
    ).drop(columns=["currentTeamId"])

    # 3. 5 büyük ligin maç içi olay (event) dosyalarını birleştir
    events_list = []
    for lig in LEAGUES:
        df_ev = pd.read_json(raw_dir / f"events_{lig}.json")
        df_ev["competition"] = lig
        events_list.append(df_ev)
    events = pd.concat(events_list, ignore_index=True)

    # 4. Saha içi X-Y koordinatları (0-100 ölçeği)
    events["pos_x"] = events["positions"].apply(
        lambda p: p[0].get("x", np.nan) if isinstance(p, list) and len(p) > 0 else np.nan
    )
    events["pos_y"] = events["positions"].apply(
        lambda p: p[0].get("y", np.nan) if isinstance(p, list) and len(p) > 0 else np.nan
    )

    # 5. Etiket ve olay (eventid2name.csv) bayrakları
    acc, goal, ast, kp, inter = parse_tags(events["tags"])
    events["is_acc"] = acc
    events["is_goal"] = goal
    events["is_assist"] = np.array(ast, dtype=int)
    events["is_key_pass"] = np.array(kp, dtype=int)
    events["is_interception"] = np.array(inter, dtype=int)

    events["is_pass"] = (events["eventId"] == 8).astype(int)
    events["is_acc_pass"] = ((events["eventId"] == 8) & events["is_acc"]).astype(int)
    events["is_cross"] = (events["subEventId"] == 80).astype(int)
    events["is_long_pass"] = (events["subEventId"] == 83).astype(int)
    events["is_smart_pass"] = (events["subEventId"] == 86).astype(int)

    events["is_shot"] = (events["eventId"] == 10).astype(int)
    events["is_acc_shot"] = ((events["eventId"] == 10) & events["is_acc"]).astype(int)
    events["is_shot_goal"] = ((events["eventId"] == 10) & events["is_goal"]).astype(int)

    events["is_duel"] = (events["eventId"] == 1).astype(int)
    events["is_won_duel"] = ((events["eventId"] == 1) & events["is_acc"]).astype(int)
    events["is_air_duel"] = (events["subEventId"] == 10).astype(int)
    events["is_dribble"] = (events["subEventId"] == 11).astype(int)
    events["is_def_duel"] = (events["subEventId"] == 12).astype(int)

    events["is_clearance"] = (events["subEventId"] == 71).astype(int)
    events["is_acceleration"] = (events["subEventId"] == 70).astype(int)
    events["is_foul"] = (events["eventId"] == 2).astype(int)
    events["is_free_kick"] = (events["eventId"] == 3).astype(int)
    events["is_save"] = (events["eventId"] == 9).astype(int)

    # 6. Oyuncu bazında toplulaştırma (groupby)
    player_stats = (
        events.groupby("playerId")
        .agg(
            competition=("competition", "first"),
            matches_played=("matchId", "nunique"),
            total_actions=("id", "count"),
            avg_x=("pos_x", "mean"),
            avg_y=("pos_y", "mean"),
            total_passes=("is_pass", "sum"),
            accurate_passes=("is_acc_pass", "sum"),
            key_passes=("is_key_pass", "sum"),
            assists=("is_assist", "sum"),
            smart_passes=("is_smart_pass", "sum"),
            crosses=("is_cross", "sum"),
            long_passes=("is_long_pass", "sum"),
            shots=("is_shot", "sum"),
            shots_on_target=("is_acc_shot", "sum"),
            goals=("is_shot_goal", "sum"),
            duels=("is_duel", "sum"),
            duels_won=("is_won_duel", "sum"),
            air_duels=("is_air_duel", "sum"),
            dribbles=("is_dribble", "sum"),
            defensive_duels=("is_def_duel", "sum"),
            interceptions=("is_interception", "sum"),
            clearances=("is_clearance", "sum"),
            accelerations=("is_acceleration", "sum"),
            fouls=("is_foul", "sum"),
            free_kicks=("is_free_kick", "sum"),
            saves=("is_save", "sum"),
        )
        .reset_index()
    )

    # 7. Birleştirme ve anonimleştirme (playerId kesin olarak çıkarılır)
    final_df = pd.merge(players_clean, player_stats, on="playerId", how="inner")
    final_df = final_df.drop(columns=["playerId"])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_df.to_csv(out_path, index=False)
    print(f"Kaydedildi: {out_path} -> {final_df.shape[0]} satır, {final_df.shape[1]} sütun")
    return final_df


if __name__ == "__main__":
    build_dataset()
