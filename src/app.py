import os
import json
import html
import hashlib
import urllib.request
import streamlit as st
from recommender import RecipeRecommender

DATA = os.environ.get("RECIPES_CSV", "data/recipes_clean.csv")

st.set_page_config(page_title="Smart Recipe Recommender", page_icon="🍳", layout="wide")

# ---------------------------------------------------------------- styling
st.markdown("""
<style>
.hero{background:linear-gradient(120deg,#ff7a18,#ff3d77 60%,#8e44ad);
      padding:28px 34px;border-radius:20px;color:#fff;margin-bottom:22px;}
.hero h1{margin:0;font-size:2.2rem;color:#fff;}
.hero p{margin:6px 0 0 0;font-size:1.05rem;opacity:.95;color:#fff;}
.card{background:#ffffff;border-radius:18px;overflow:hidden;margin-bottom:6px;
      box-shadow:0 4px 14px rgba(0,0,0,.12);}
.pic{height:150px;display:flex;align-items:center;justify-content:center;
     font-size:4.5rem;background-size:cover;background-position:center;position:relative;}
.badge{position:absolute;top:10px;right:10px;background:#fff;color:#222;
       font-weight:700;border-radius:20px;padding:4px 12px;font-size:.85rem;}
.body{padding:14px 16px 12px 16px;color:#222;}
.title{font-size:1.1rem;font-weight:700;margin-bottom:8px;color:#222;text-transform:capitalize;}
.chip{display:inline-block;border-radius:14px;padding:3px 10px;margin:2px 4px 2px 0;
      font-size:.8rem;font-weight:600;}
.p{background:#ffe3e3;color:#c0392b;} .c{background:#fff1d6;color:#b9770e;}
.k{background:#e3f2fd;color:#1f6fb2;} .t{background:#e6f7ea;color:#1e8449;}
.miss{background:#f3e8ff;color:#6c3483;}
.bar{background:#eee;border-radius:8px;height:8px;margin:10px 0 4px 0;}
.fill{background:linear-gradient(90deg,#2ecc71,#27ae60);height:8px;border-radius:8px;}
.small{font-size:.78rem;color:#666;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero"><h1>🍳 Smart Recipe Recommender</h1>
<p>Tell us what's in your kitchen and your protein / carb goals — we'll find recipes that fit.</p></div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- helpers
EMOJI = [("chicken", "🍗"), ("beef", "🥩"), ("steak", "🥩"), ("pork", "🥓"), ("bacon", "🥓"),
         ("fish", "🐟"), ("salmon", "🐟"), ("tuna", "🐟"), ("shrimp", "🍤"), ("egg", "🍳"),
         ("pasta", "🍝"), ("spaghetti", "🍝"), ("noodle", "🍜"), ("rice", "🍚"),
         ("pizza", "🍕"), ("burger", "🍔"), ("sandwich", "🥪"), ("bread", "🍞"),
         ("salad", "🥗"), ("soup", "🍲"), ("curry", "🍛"), ("taco", "🌮"), ("potato", "🥔"),
         ("cheese", "🧀"), ("tomato", "🍅"), ("broccoli", "🥦"), ("carrot", "🥕"),
         ("mushroom", "🍄"), ("cake", "🍰"), ("cookie", "🍪"), ("apple", "🍎"),
         ("banana", "🍌"), ("lentil", "🥣"), ("bean", "🫘"), ("tofu", "🥡")]
GRADIENTS = ["#ffd194,#ff7e5f", "#a8edea,#4facfe", "#fbc2eb,#a6c1ee", "#d4fc79,#43e97b",
             "#fddb92,#f6a04d", "#c2e9fb,#8fa5f3", "#ffecd2,#fcb69f", "#cfd9df,#a1c4fd"]


def pick_emoji(name, ingredients):
    text = (name + " " + ingredients).lower()
    for key, emo in EMOJI:
        if key in name.lower():
            return emo
    for key, emo in EMOJI:
        if key in text:
            return emo
    return "🍽️"


def gradient_for(name):
    return GRADIENTS[int(hashlib.md5(name.encode()).hexdigest(), 16) % len(GRADIENTS)]


@st.cache_data(show_spinner=False)
def photos_for(ingredient):
    """Free TheMealDB API: list of photo urls of dishes that use this ingredient."""
    try:
        q = ingredient.strip().lower().replace(" ", "_")
        url = f"https://www.themealdb.com/api/json/v1/1/filter.php?i={q}"
        with urllib.request.urlopen(url, timeout=3) as r:
            meals = json.loads(r.read().decode()).get("meals") or []
        return [m["strMealThumb"] + "/preview" for m in meals][:30]
    except Exception:
        return []


@st.cache_resource
def load():
    return RecipeRecommender(DATA)


if not os.path.exists(DATA):
    st.error(f"Dataset not found at {DATA}. Run prepare_data.py first.")
    st.stop()
rec = load()

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("🎯 Your goals")
    goal = st.selectbox("Quick goal", ["Custom", "Muscle gain (high protein)",
                                       "Fat loss (high protein, low carb)",
                                       "Balanced", "Endurance (high carb)"])
    presets = {"Muscle gain (high protein)": (45, 60), "Fat loss (high protein, low carb)": (40, 20),
               "Balanced": (25, 45), "Endurance (high carb)": (20, 90)}
    dp, dc = presets.get(goal, (30, 40))
    protein = st.slider("Protein per serving (g)", 0, 100, dp)
    carbs = st.slider("Carbs per serving (g)", 0, 200, dc)
    max_min = st.slider("Max cooking time (min)", 10, 240, 90, step=5)
    top_n = st.slider("Number of recipes", 3, 20, 8)
    show_photos = st.checkbox("Try real food photos (needs internet)", value=True)

ing_text = st.text_input("🥕 What ingredients do you have? (separate with commas)",
                         "chicken, rice, onion, garlic, tomato")
go = st.button("✨ Find my recipes", type="primary")

# ---------------------------------------------------------------- results
if go:
    items = [i.strip() for i in ing_text.split(",") if i.strip()]
    res = rec.recommend(items, protein, carbs, top_n=top_n, max_minutes=max_min)
    if res.empty:
        st.warning("No matching recipes. Try adding more ingredients or relaxing the sliders.")
    else:
        st.subheader(f"Found {len(res)} recipes for you")
        photo_pool = photos_for(items[0]) if (show_photos and items) else []
        cols = st.columns(3)
        for idx, r in res.iterrows():
            name = str(r["name"])
            emo = pick_emoji(name, r["ingredients"])
            if photo_pool:
                n = int(hashlib.md5(name.encode()).hexdigest(), 16) % len(photo_pool)
                bg = f"background-image:url('{photo_pool[n]}');"
                emo_html = ""
            else:
                bg = f"background:linear-gradient(135deg,{gradient_for(name)});"
                emo_html = emo
            missing = r["missing"][:6]
            miss_html = "".join(f'<span class="chip miss">{html.escape(m)}</span>' for m in missing) \
                or '<span class="chip t">You have everything! ✅</span>'
            cov = int(r["coverage"] * 100)
            card = f"""
            <div class="card">
              <div class="pic" style="{bg}">{emo_html}
                <span class="badge">⭐ {r['score']*100:.0f}% match</span></div>
              <div class="body">
                <div class="title">{html.escape(name)}</div>
                <span class="chip p">💪 {r['protein_g']:.0f}g protein</span>
                <span class="chip c">🍞 {r['carbs_g']:.0f}g carbs</span>
                <span class="chip k">🔥 {r['calories']:.0f} kcal</span>
                <span class="chip t">⏱ {int(r['minutes'])} min</span>
                <div class="bar"><div class="fill" style="width:{cov}%"></div></div>
                <div class="small">You have {cov}% of the ingredients. Missing:</div>
                {miss_html}
              </div>
            </div>"""
            with cols[idx % 3]:
                st.markdown(card, unsafe_allow_html=True)
                with st.expander("📖 How to cook"):
                    for n_, s in enumerate(str(r["steps"]).split(" ## "), 1):
                        st.write(f"{n_}. {s}")
                if photo_pool:
                    st.caption("Photo: a similar dish, for inspiration")
else:
    st.info("👈 Set your goals on the left, type your ingredients, then press **Find my recipes**.")
