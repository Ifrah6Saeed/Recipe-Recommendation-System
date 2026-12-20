"""Content-based recipe recommender.

score = w_ing * ingredient_coverage + w_nut * nutrition_fit

- ingredient_coverage: share of a recipe's ingredients the user already has
  (pantry staples such as salt/oil/water are assumed available).
- nutrition_fit: exp(-mean relative error) between recipe protein/carbs
  (per serving) and the user's targets, in (0, 1].
Ingredients are held as a sparse binary recipe x ingredient matrix, so
scoring 200k+ recipes is one sparse matrix-vector product.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

PANTRY = {"salt", "pepper", "black pepper", "water", "oil", "olive oil",
          "vegetable oil", "sugar", "butter", "cooking spray", "ice"}


class RecipeRecommender:
    def __init__(self, csv_path: str):
        self.df = pd.read_csv(csv_path)
        ing_lists = self.df["ingredients"].str.split("|")
        self.vocab = sorted({i for lst in ing_lists for i in lst})
        index = {w: k for k, w in enumerate(self.vocab)}

        rows, cols = [], []
        for r, lst in enumerate(ing_lists):
            for i in set(lst):
                rows.append(r)
                cols.append(index[i])
        self.M = csr_matrix((np.ones(len(rows), dtype=np.float32), (rows, cols)),
                            shape=(len(self.df), len(self.vocab)))
        self.n_ing = np.asarray(self.M.sum(axis=1)).ravel()
        self._ing_lists = ing_lists

    # ---- helpers -------------------------------------------------------
    def _user_vector(self, available: list[str]) -> tuple[np.ndarray, set[str]]:
        have = {a.strip().lower() for a in available if a.strip()} | PANTRY
        u = np.zeros(len(self.vocab), dtype=np.float32)
        for k, name in enumerate(self.vocab):
            # "chicken" matches "boneless chicken breast"; pantry matches exactly
            if any(h == name or (h not in PANTRY and h in name) for h in have):
                u[k] = 1.0
        return u, have

    # ---- main API --------------------------------------------------------
    def recommend(self, available: list[str], protein_target: float,
                  carbs_target: float, top_n: int = 10,
                  max_minutes: int | None = None, min_coverage: float = 0.4,
                  w_ing: float = 0.6, w_nut: float = 0.4) -> pd.DataFrame:
        u, have = self._user_vector(available)
        matched = self.M @ u
        coverage = matched / self.n_ing

        p_err = np.abs(self.df["protein_g"] - protein_target) / max(protein_target, 1)
        c_err = np.abs(self.df["carbs_g"] - carbs_target) / max(carbs_target, 1)
        nutrition_fit = np.exp(-(p_err + c_err) / 2)

        score = w_ing * coverage + w_nut * nutrition_fit
        mask = coverage >= min_coverage
        # need at least one user-supplied (non-pantry) ingredient matched
        user_only = u.copy()
        for k, name in enumerate(self.vocab):
            if name in PANTRY:
                user_only[k] = 0
        mask &= (self.M @ user_only) > 0
        if max_minutes:
            mask &= self.df["minutes"] <= max_minutes

        out = self.df.assign(score=score, coverage=coverage,
                             nutrition_fit=nutrition_fit)[mask]
        out = out.sort_values("score", ascending=False).head(top_n).copy()

        def missing(idx):
            return [i for i in self._ing_lists[idx]
                    if not any(h == i or (h not in PANTRY and h in i) for h in have)]
        out["missing"] = [missing(i) for i in out.index]
        return out.reset_index(drop=True)
