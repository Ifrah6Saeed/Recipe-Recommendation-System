"""Creates a tiny RAW_recipes.csv in Food.com format, ONLY to test the pipeline."""
import random, pandas as pd
random.seed(1)
base = ["chicken breast","rice","onion","garlic","tomato","egg","milk","pasta","beef","potato",
        "broccoli","lentils","tofu","cheese","spinach","bread","salt","olive oil","butter","pepper"]
rows = []
for i in range(3000):
    ings = random.sample(base, random.randint(4, 9))
    prot = random.randint(5, 90); carb = random.randint(3, 70)
    rows.append({"name": f"sample recipe {i}", "id": i, "minutes": random.choice([15,30,45,60,90]),
                 "nutrition": str([random.randint(150,900), 20, 10, 15, prot, 20, carb]),
                 "steps": str(["prep ingredients", "cook everything", "serve"]),
                 "ingredients": str(ings)})
pd.DataFrame(rows).to_csv("data/RAW_recipes.csv", index=False)
