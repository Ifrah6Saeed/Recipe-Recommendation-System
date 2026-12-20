"""Clean the Kaggle 'Food.com Recipes and Interactions' dataset (RAW_recipes.csv).

Usage:  python src/prepare_data.py data/RAW_recipes.csv data/recipes_clean.csv

In this dataset the `nutrition` column is a list:
[calories, total fat PDV, sugar PDV, sodium PDV, protein PDV, sat fat PDV, carbs PDV]
PDV = % daily value, so we convert to grams:
protein: 100% = 50 g | carbs: 100% = 300 g | fat: 100% = 78 g
"""
import ast
import sys
import pandas as pd


def prepare(src: str, dst: str) -> pd.DataFrame:
    df = pd.read_csv(src)
    df = df.dropna(subset=["name", "ingredients", "nutrition"]).copy()

    nut = df["nutrition"].apply(ast.literal_eval)
    df["calories"] = nut.str[0]
    df["fat_g"] = nut.str[1] * 0.78
    df["protein_g"] = nut.str[4] * 0.50
    df["carbs_g"] = nut.str[6] * 3.00

    df["ingredients"] = df["ingredients"].apply(
        lambda s: "|".join(i.strip().lower() for i in ast.literal_eval(s)))
    df["steps"] = df["steps"].apply(lambda s: " ## ".join(ast.literal_eval(s)))

    # remove junk / outliers
    df = df[(df["calories"] > 50) & (df["calories"] < 2000)]
    df = df[(df["protein_g"] < 150) & (df["carbs_g"] < 300)]
    df = df[df["ingredients"].str.count(r"\|") >= 2]
    df = df.drop_duplicates(subset=["name"])

    keep = ["name", "minutes", "calories", "protein_g", "carbs_g", "fat_g",
            "ingredients", "steps"]
    df = df[keep].reset_index(drop=True)
    df.to_csv(dst, index=False)
    print(f"Saved {len(df)} recipes -> {dst}")
    return df


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "data/RAW_recipes.csv"
    dst = sys.argv[2] if len(sys.argv) > 2 else "data/recipes_clean.csv"
    prepare(src, dst)
