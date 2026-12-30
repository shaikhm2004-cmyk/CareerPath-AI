# CareerPath AI
**AI-Powered Career Guidance, Skill Gap Analysis and Placement Prediction System**

Final-year BE Computer Engineering project using Python, Flask, MySQL, scikit-learn, HTML, CSS and JavaScript.

## Features
- Student registration, login and profile management
- Placement-readiness probability using a Random Forest classifier
- Career-role recommendations using skill overlap
- Resume text extraction (PDF, DOCX, TXT) and skill identification
- Role-wise skill gap analysis with an actionable learning checklist
- Admin dashboard and aggregate analytics
- CSV student report export
- Model metrics and health endpoint

## Important academic note
The included placement model is trained on a **synthetic demonstration dataset** generated in `ml_engine.py`. It is suitable for demonstrating the complete ML workflow, but its probability is not a validated prediction of real employment outcomes. Do not use it for actual admissions, hiring, or high-stakes decisions. For a research-grade evaluation, replace the synthetic generator with anonymized, consented institutional data, document sampling and label definitions, and evaluate on a held-out cohort.

## Requirements
- Windows 10/11
- Python 3.10 or 3.11 recommended
- MySQL Server 8.x and MySQL Workbench (or command-line client)
- VS Code

## Windows setup (VS Code)
1. Extract the ZIP to a folder such as `C:\Projects\CareerPath_AI`.
2. Open that folder in VS Code: **File > Open Folder**.
3. Start MySQL Server. Create the database:
   ```sql
   CREATE DATABASE careerpath_ai;
   ```
   Or run `database/schema.sql` in MySQL Workbench.
4. Open VS Code Terminal (**Terminal > New Terminal**).
5. Create and activate a virtual environment:
   ```powershell
   py -3.11 -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.
6. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
7. Set the MySQL connection string (replace password):
   ```powershell
   $env:DATABASE_URL="mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost:3306/careerpath_ai"
   $env:SECRET_KEY="use-a-long-random-secret"
   ```
8. Run:
   ```powershell
   python app.py
   ```
9. Open **http://127.0.0.1:5000** in Chrome.
10. Register a student account. To create an admin, register normally, then run this SQL in Workbench:
   ```sql
   USE careerpath_ai;
   UPDATE users SET role='admin' WHERE email='your-email@example.com';
   ```
   Log out and sign in again.

## Common problems
- **Can't connect to MySQL:** confirm MySQL service is running, database exists, port is 3306, and password is correct.
- **Access denied:** update `DATABASE_URL` with the correct MySQL username/password.
- **Module not found:** activate `venv`, then run `pip install -r requirements.txt`.
- **PowerShell activation error:** use the execution-policy command in step 5.
- **Resume PDF gives no skills:** scanned image-only PDFs need OCR; this starter extracts embedded PDF text only.
- **Port already in use:** change port 5000 in the final `app.run(...)` line.

## Project structure
```
CareerPath_AI/
├── app.py
├── ml_engine.py
├── resume_tools.py
├── requirements.txt
├── database/schema.sql
├── templates/
├── static/css/style.css
├── static/js/main.js
├── docs/
└── tests/
```

## API / system check
Open `http://127.0.0.1:5000/health`. The application also uses Flask routes for its modules. This project uses server-rendered Flask pages; the ML functions are modular and can be exposed as REST endpoints in a future extension.

## Security and limitations
This is an academic starter, not production software. Before deployment: use HTTPS, a production WSGI server, CSRF protection, rate limiting, secure secret management, file size limits, malware scanning, audit logging, role-based authorization tests, and privacy/consent controls. Uploaded resumes contain personal data; use only test resumes and delete uploads when no longer needed.
