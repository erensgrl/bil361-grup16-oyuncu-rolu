import codecs
import numpy as np
import pandas as pd

DATA_PATH = "BIL361_Grup16_Veri.csv"  # Yerelde ../data/BIL361_Grup16_Veri.csv, Colab'da BIL361_Grup16_Veri.csv
MIN_MATCHES = 5
RANDOM_STATE = 42

def decode_unicode_escape(val):
    if pd.isna(val):
        return val
    s = str(val)
    if "\\u" in s:
        try:
            return codecs.decode(s, "unicode_escape")
        except Exception:
            return s
    return s

def clean_data(df_raw: pd.DataFrame, min_matches: int = MIN_MATCHES) -> pd.DataFrame:
    df = df_raw.copy()

    # 1. Güvenlik: Kimlik sütunları varsa düşür
    df = df.drop(columns=[c for c in ["playerId", "shortName"] if c in df.columns])

    # 2. Kalecileri (GK) çıkar (201 satır)
    df = df[df["role_code"] != "GK"].copy()

    # 3. Maç sayısı alt sınırını uygula (matches_played < 5 -> 319 satır)
    df = df[df["matches_played"] >= min_matches].copy()

    # 4. Kaleciye özgü 'saves' sütununu düşür
    if "saves" in df.columns:
        df = df.drop(columns=["saves"])

    # 5. team_name Unicode düzeltme (169 satır) ve eksik değer (162 satır)
    df["team_name"] = df["team_name"].apply(decode_unicode_escape).fillna("Bilinmiyor")

    # 6. foot standartlaştırma (1 eksik değer -> Pipeline içinde doldurulacak)
    df["foot"] = df["foot"].replace(["null", "None", ""], np.nan)

    # 7. height == 0 (1 satır) ve weight == 0 (3 satır) -> NaN (Pipeline içinde doldurulacak)
    df.loc[df["height"] <= 0, "height"] = np.nan
    df.loc[df["weight"] <= 0, "weight"] = np.nan

    # 8. birthDate -> age (2017-2018 sezonu sonu: 2018-06-01)
    birth_dt = pd.to_datetime(df["birthDate"], errors="coerce")
    df["age"] = ((pd.Timestamp("2018-06-01") - birth_dt).dt.days / 365.25).round(1)
    df = df.drop(columns=["birthDate"])

    # 9. Maç başı oranlar ve taktiksel metrikler
    mp = df["matches_played"]
    df["actions_per_match"] = df["total_actions"] / mp
    df["passes_per_match"] = df["total_passes"] / mp
    df["key_passes_per_match"] = df["key_passes"] / mp
    df["crosses_per_match"] = df["crosses"] / mp
    df["shots_per_match"] = df["shots"] / mp
    df["goals_per_match"] = df["goals"] / mp
    df["duels_per_match"] = df["duels"] / mp
    df["dribbles_per_match"] = df["dribbles"] / mp
    df["defensive_duels_per_match"] = df["defensive_duels"] / mp
    df["interceptions_per_match"] = df["interceptions"] / mp
    df["clearances_per_match"] = df["clearances"] / mp
    df["fouls_per_match"] = df["fouls"] / mp

    df["pass_accuracy"] = np.where(df["total_passes"] > 0, df["accurate_passes"] / df["total_passes"], 0.0)
    df["duel_win_rate"] = np.where(df["duels"] > 0, df["duels_won"] / df["duels"], 0.0)
    df["shot_accuracy"] = np.where(df["shots"] > 0, df["shots_on_target"] / df["shots"], 0.0)
    df["dist_from_center"] = (df["avg_y"] - 50.0).abs()

    return df.reset_index(drop=True)
