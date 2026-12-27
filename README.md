# کہانی گھر (Urdu story agent)
Topic in, Urdu story out. Streamlit + Gemini.

## Run (Python 3.12)
    pip install -r requirements.txt
    cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # add your key
    streamlit run app.py

## Deploy
Push to GitHub, create an app on https://share.streamlit.io with `app.py`,
choose Python 3.12 and paste GEMINI_API_KEY in Secrets.
