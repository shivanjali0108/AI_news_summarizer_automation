import os
import requests
from dotenv import load_dotenv
from send_email import send_email
from langchain.chat_models import init_chat_model

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# News API URL
url = (
    f"https://newsapi.org/v2/top-headlines?"
    f"category=business&"
    f"language=en&"
    f"pageSize=8&"
    f"apiKey={NEWS_API_KEY}"
)

# Fetch news
response = requests.get(url)

if response.status_code != 200:
    print("Status Code:", response.status_code)
    print(response.text)
    exit()
content = response.json()
articles = content.get("articles", [])

# Extract only titles
news_titles = ""

for article in articles:
    title = article.get("title", "No Title")
    news_titles += f"- {title}\n"

# Initialize Gemini
model = init_chat_model(
    model="gemini-2.5-flash",
    model_provider="google-genai",
    api_key=GOOGLE_API_KEY
)

prompt = f"""
You are a professional financial news analyst.

Analyze the following business news headlines.

1. Give a concise summary.
2. Mention major business trends.
3. Explain possible stock market impact.

News Headlines:

{news_titles}
"""

ai_response = model.invoke(prompt)

summary = ai_response.content

email_body = (
    "Subject: Daily Business News Summary\n\n"
    + summary
)

send_email(email_body.encode("utf-8"))

print("Email sent successfully!")
