# Recipe Recommendation System (AI Lab Project)

Recommends recipes from the ingredients you have plus your protein/carb targets.

## Dataset
Kaggle: **Food.com Recipes and Interactions** (shuchirb/food-com-recipes-and-user-interactions)
Download `RAW_recipes.csv` into `data/`.
(`kaggle datasets download -d shuchirb/food-com-recipes-and-user-interactions -p data --unzip`)

## Run locally
    pip install -r requirements.txt
    python src/prepare_data.py data/RAW_recipes.csv data/recipes_clean.csv
    cd src && streamlit run app.py     # or from root: streamlit run src/app.py

## Run with Docker
    python src/prepare_data.py            # creates data/recipes_clean.csv
    docker compose up --build             # open http://localhost:8501

## Method
Content-based filtering. Each recipe -> sparse binary ingredient vector.
score = 0.6 * ingredient coverage + 0.4 * nutrition fit,
nutrition fit = exp(-mean relative error of protein & carbs vs target).
Pantry staples (salt, oil, water...) are assumed available.

## Test without Kaggle
    python src/make_sample_data.py && python src/prepare_data.py
