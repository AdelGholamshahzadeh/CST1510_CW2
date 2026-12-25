```python

```

<div align="center">

# CST1510 — Software Development Project

**The application will showcase a dahsboard alongside other functions in relation to a chosen dataset that may be used by analysts**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Application Video](https://drive.google.com/file/d/1YAZeYhXP2xW3cXZ0WIA1vVm2xfzHvOK9/view?usp=sharing)
<img width="1919" height="1060" alt="Screenshot 2026-12-25 145226" src="https://github.com/user-attachments/assets/d66f5d06-7750-41a8-9d6f-b0ab318d6c47" />


</div>

---

## About

The application creates a secure and understandable way for users to access data securly using usernames and passwords and to view data in a simple, understandable way. The wine quality data used is from kaggle under the following link: https://www.kaggle.com/datasets/yasserh/wine-quality-dataset  .
The other two datasets used for Cyber Security and Information Technology were synthesized using Artificial Intelligence
## Features

- **Secure login** – registration and sign-in with bcrypt-hashed passwords
- **SQLite database** – full CRUD using parameterised queries
- **Data page** – filters, metrics and charts built with Streamlit
- **AI chat page** – ask questions about the data using *(name the AI service)*
- **External data** – fetched and loaded automatically from *(API / CSV / web)*

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11 |
| Web app | Streamlit |
| Database | SQLite |
| Security | bcrypt, Streamlit secrets |
| Data | pandas, requests |
| AI | *(e.g. OpenAI / Gemini API)* |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

```bash
git clone https://github.com/your-username/your-repo.git
cd your-repo
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download the data
python load_data.py                # load it into the database
streamlit run main.py
```

### Configuration

API keys are stored in `.streamlit/secrets.toml`. **Never commit this file.**

```toml
API_KEY = "your-key-here"
```

## Usage

1. **Register** a new account and **log in**.
2. Open the **Data** page to explore, filter and chart the data.
3. Open Manage sections to add, edit or delete records.
4. Open the **Chat AI** page to ask questions about the data.
5. Open Dashboard and look into charts and metrics

<img width="1919" height="1058" alt="Screenshot 2026-12-24 182256" src="https://github.com/user-attachments/assets/36d40941-e24c-476a-8e96-0aa7b7a85c60" />
<img width="1919" height="1014" alt="Screenshot 2026-12-24 182244" src="https://github.com/user-attachments/assets/2d13fc23-f26c-45c0-ae8d-842fb292f380" />


## Project Structure

```text
CST1510_CW2/
├── main.py                 # Streamlit entry point (login / home)
├── pages/
|   ├── 01_AI_Analyst.py    # AI chat assistant
|   ├── 1_Data.py           # Data dashboard and CRUD
|   ├── 2_Dashboard.py      # Data Charts and Metrics
|   ├── 3_Manage.py         # Adding or Removing Data Records
│   ├── Cyber_Security.py   # Contains Data, Dashboard, and Management sections
│   └── IT.py               # Contains Data, Dashboard, and Management sections
├── app_model/
│   ├── db.py               # Database connection
│   ├── schema.py           # Table definitions
│   ├── users.py            # User registration and login
│   ├── session.py          # Log in session state functions and variables
│   └── records.py          # CRUD functions for records
├── DATA/                   # Raw data and SQLite file
├── fetch_data.py           # Downloads data from the source
├── load_data.py            # Cleans data and loads it into SQLite
├── .env                    # API_KEYS never committed
├── requirements.txt        # Installation requirements
├── .gitignore              # Ignoring certain files
└── README.md               # Instruction file
```

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- All SQL uses **parameterised queries** to prevent SQL injection.
- API keys are kept in `.streamlit/secrets.toml`, which is listed in `.gitignore`.
- Protected pages check `st.session_state` and redirect logged-out users to the login page.

## Deployment (optional)

To deploy on **Streamlit Community Cloud**:

1. Push the repository to GitHub.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) and select `main.py`.
3. Paste the contents of `secrets.toml` under *Settings → Secrets*.

The Streamlit cloud link can be found within the Project Report

## Author

**Adel Gholamshahzadeh** · M01156654 · [GitHub](https://github.com/AdelGholamshahzadeh/CST1510_CW2)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** *Data by M Yasser H (https://www.kaggle.com/datasets/yasserh/wine-quality-dataset)*
- **Libraries:** [requests](https://docs.python-requests.org/en/latest/index.html),  [Streamlit](https://docs.streamlit.io/), [bcrypt](https://pypi.org/project/bcrypt/), [pandas](https://pandas.pydata.org/)
- **Generative AI:** *Used to synthesize datasets for Cyber Security and Information Technology. Used to understand concepts*



