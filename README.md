 CST1510 Earthquake Data Management System
Streamlit application for retrieving, analysing, and managing earthquake data using an interactive dashboard and AI assistance.
About
The Earthquake Data Management System is a web-based application developed using Python and Streamlit. It is for users who want information or data on the different earthquakes around the world, record and change these records.
The application retrieves earthquake information from the United States Geological Survey (USGS) API. The retrieved information is processed using Pandas and stored in an SQLite database, and an AI-powered (Groq) assistant provides information on the earthquakes.
Features
Secure login: Secure registration and login using bcrypt password hashing.
Account Management: Users can view and edit their account information.
Password Security: Password validation and account protection.
Earthquake Data: Retrieves earthquake information from the USGS API.
Dashboard: Displays earthquake statistics and visualisations.
Data Management: Allows users to search, add, edit and delete earthquake records.
AI Assistant: Allows users to ask questions about earthquake data using the Groq API.
SQLite Database: Stores user accounts and earthquake records.
Error Handling: Handles invalid inputs, API errors and other application errors.

Techs Used
Area	Technology
Language	Python
Web Framework	Streamlit
Database	SQLite
Data Processing	Pandas
API Integration	Requests
Data Source	USGS Earthquake API
AI Integration	Groq API
Password Security	bcrypt
Data Visualisation	Matplotlib
Testing	Pytest
Development Environment	  Visual Studio Code
Data Source
The application retrieves earthquake information from the United States Geological Survey (USGS).
Getting Started
Prerequisites
Before running the application, make sure you have installed:
python 3.11 or later.
Git.
Visual Studio Code (recommended).
An internet connection.
A Groq API key for the AI assistant.

Clone the Repository
Open your terminal and run:
git clone: https://github.com/mkhompofu1-spec/CST1510_CW2.git
cd: CST1510_CW2
python -m venv .venv
Mac: source .venv/bin/activate
Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python fetch_data.py
python load_data.py
streamlit run main.py
Streamlit will open the application in your web browser.
The API keys are stored in .streamlit/secrets.toml

How to Use the Application
1.	Register: Create a new user account.
2.	Login: Sign in using your registered username and password.
3.	Dashboard: Explore earthquake statistics and visualisations.
4.	Manage Data: Search, add, edit or delete earthquake records.
5.	Ask AI: Enter questions about the earthquake dataset and receive AI-generated responses.
6.	Edit Account: Access account management functionality to update your account information.
Project Structure
CST1510_CW2/
│
├── main.py
│
├── pages/
│   ├── 1_Data.py
│   ├── 2_Dashboard.py
│   ├── 3_Manage.py
│   └── 4_Ask_AI.py
│
├── app_model/
│   ├── __init__.py
│   ├── db.py
│   ├── schema.py
│   ├── users.py
│   ├── records.py
│   ├── session.py
│   └── ai.py
│
├── DATA/
│   ├── app.db
│   └── earthquake data files
│
├── tests/
│   └── test_project.py
│
├── .streamlit/
│   └── secrets.toml
│
├── fetch_data.py
├── load_data.py
├── requirements.txt
├── .gitignore
└── README.md
Main Files and Their Purpose
File	Description
main.py	Main application entry point and authentication.
1_Data.py	Displays earthquake data.
2_Dashboard.py	Displays statistics and visualisations.
3_Manage.py	Handles earthquake record management.
4_Ask_AI.py	Provides the AI question-and-answer functionality.
db.py	Handles database connections.
schema.py	Defines database tables and structure.
users.py	Handles user registration and authentication.
records.py	Handles earthquake record operations.
session.py	Handles user session management.
ai.py	Handles communication with the AI service.
fetch_data.py Retrieves earthquake data from the USGS API.
load_data.py Processes and loads data into SQLite.
Security
Several security measures were implemented to protect user information and application functionality.
Password Hashing: Passwords are hashed using bcrypt rather than being stored as plain text,bcrypt automatically incorporates salting when generating passwords.
Input Validation: User inputs are validated to reduce invalid data.
Account Protection: Login attempts are restricted if the user fails to login in 3 time.
Password Requirements: Password validation helps ensure stronger user passwords.
API Key Protection: API keys are stored in Streamlit secrets rather than directly inside the Python source code.

Testing
The project includes automated tests using Pytest.
To execute the tests, run:
python -m pytest -v
These tests help identify errors and verify that important application functions work as expected.
Generative AI tools, including ChatGPT.
AI assistance was used for:
Understanding and troubleshooting API key configuration problems.
Interpreting error codes and error messages encountered during development.
Identifying possible causes of Python errors.
Debugging

Author
Name: Mkhokheli Neville Mpofu
Student ID: M01069895
Module: CST1510
University: Middlesex University
Acknowledgements
USGS: For providing the earthquake data API.
Streamlit: For the web application framework.
Pandas: For data processing and manipulation.
SQLite: For database storage.
Groq: For AI integration.
bcrypt: For password hashing.
chatGPT:debugging explanations and troubleshooting guidance.