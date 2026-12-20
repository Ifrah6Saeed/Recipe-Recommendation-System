FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 RECIPES_CSV=/app/data/recipes_clean.csv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
EXPOSE 8501
CMD ["streamlit", "run", "src/app.py", "--server.address=0.0.0.0", "--server.port=8501"]
