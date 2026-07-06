# Deploying OpsPilot AI on Streamlit Cloud

## Recommended Settings

- Repository: your GitHub `opspilot-ai` repository
- Branch: `main`
- Main file path: `streamlit_app.py`

## Steps

1. Push this project to GitHub.
2. Open Streamlit Community Cloud.
3. Select the repository.
4. Set the main file path to `streamlit_app.py`.
5. Deploy.

No API key is required for the default demo because the incident analyzer runs deterministic offline logic.

Streamlit is included in the root `requirements.txt`, which is the dependency file Streamlit Cloud reads by default.

## Manual Local Run

```powershell
pip install -r requirements-streamlit.txt
streamlit run streamlit_app.py
```
