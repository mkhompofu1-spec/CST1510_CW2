# CST1510 Earthquake Data App

This Streamlit application lets registered users explore USGS earthquake data,
view dashboard statistics, manage records and ask an AI assistant questions.

## Run the application

```bash
python -m pip install -r requirements.txt
python fetch_data.py
python load_data.py
streamlit run main.py
```

If `DATA/raw.csv` is already present, you can skip `python fetch_data.py`.

## AI setup (Groq)

The Ask AI page uses Groq through the OpenAI-compatible Python SDK.

1. Create a new API key in your Groq account. Revoke any key that has been shared.
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
3. Put your new key in `AI_API_KEY` in the private `secrets.toml` file.
4. Restart Streamlit.

Never upload or commit `.streamlit/secrets.toml`.

## Account features

- Usernames must be 4-20 letters, numbers or underscores.
- Passwords require at least 8 characters, uppercase and lowercase letters, a number and a special character.
- New users are automatically logged in and sent to the Data page.
- The My account page lets users change their username and password after confirming their current password.
- A one-time recovery code is generated at registration. Save it securely. It is needed to reset a forgotten password.
- Three incorrect recovery-code attempts lock password recovery for 30 minutes. This does not lock normal login.
- A recovery code can be renewed from My account after confirming the current password.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Registration, login and forgotten-password recovery |
| `pages/1_Data.py` | Search, filter and view earthquake records |
| `pages/2_Dashboard.py` | Statistics and charts |
| `pages/3_Manage.py` | Add, edit and delete records |
| `pages/4_Ask_AI.py` | Ask questions about the dataset |
| `pages/5_Account.py` | Change account details and renew recovery code |
| `app_model/users.py` | Password hashing, validation and account operations |
| `app_model/records.py` | Database record operations |
| `app_model/schema.py` | Database table creation and safe user-table migration |
| `app_model/session.py` | Login session management |
| `app_model/ai.py` | AI client and dataset summary |
| `tests/test_project.py` | Automated tests |

## Run tests

```bash
python -m pytest
```

The app uses SQLite at `DATA/app.db`. The supplied database is retained so existing
accounts and records are preserved. On startup, the app adds the new recovery fields
to an older users table automatically. Run `python load_data.py` to reload
`DATA/raw.csv` if you intentionally want to replace the records table.
