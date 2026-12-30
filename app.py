import os, io, csv, json
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from ml_engine import train_or_load_model, predict_placement, recommend_roles, analyze_skill_gap, model_metrics
from resume_tools import extract_resume_text, extract_skills

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-development-secret")
UPLOAD_DIR = os.path.join("static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED = {"pdf", "docx", "txt"}

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/careerpath_ai")
engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)
model, metrics = train_or_load_model()

def db_init():
    schema = [
    """CREATE TABLE IF NOT EXISTS users (
      id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(120) NOT NULL,
      email VARCHAR(190) UNIQUE NOT NULL, password_hash VARCHAR(255) NOT NULL,
      role ENUM('student','admin') DEFAULT 'student', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
    """CREATE TABLE IF NOT EXISTS student_profiles (
      id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL UNIQUE,
      branch VARCHAR(100), cgpa FLOAT DEFAULT 0, tenth FLOAT DEFAULT 0, twelfth FLOAT DEFAULT 0,
      internships INT DEFAULT 0, projects INT DEFAULT 0, coding_score FLOAT DEFAULT 0,
      communication_score FLOAT DEFAULT 0, skills TEXT, interests TEXT,
      FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE)""",
    """CREATE TABLE IF NOT EXISTS predictions (
      id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL, probability FLOAT NOT NULL,
      prediction VARCHAR(30) NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE)""",
    """CREATE TABLE IF NOT EXISTS resumes (
      id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL, filename VARCHAR(255),
      extracted_skills TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE)""",
    """CREATE TABLE IF NOT EXISTS job_roles (
      id INT AUTO_INCREMENT PRIMARY KEY, title VARCHAR(120) NOT NULL UNIQUE,
      required_skills TEXT NOT NULL, description TEXT)"""
    ]
    with engine.begin() as conn:
        for stmt in schema: conn.execute(text(stmt))
        count = conn.execute(text("SELECT COUNT(*) FROM job_roles")).scalar()
        if count == 0:
            roles = [
              ("Python Developer","python,sql,git,flask,api,oop","Build backend services and Python applications."),
              ("Data Analyst","python,sql,excel,power bi,statistics,visualization","Analyze data and communicate business insights."),
              ("Machine Learning Engineer","python,machine learning,scikit-learn,statistics,sql,deep learning","Develop and evaluate predictive models."),
              ("Frontend Developer","html,css,javascript,react,git,ui","Build accessible and responsive web interfaces."),
              ("Cybersecurity Analyst","networking,linux,python,security,siem,sql","Monitor systems and investigate security events."),
              ("Cloud Engineer","linux,aws,docker, networking,python,git","Deploy and maintain cloud infrastructure.")
            ]
            for r in roles:
                conn.execute(text("INSERT INTO job_roles(title,required_skills,description) VALUES(:t,:s,:d)"),
                             {"t":r[0],"s":r[1],"d":r[2]})

try:
    db_init()
except Exception as e:
    print("Database initialization pending:", e)

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in first.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

def current_profile():
    with engine.connect() as c:
        row = c.execute(text("SELECT * FROM student_profiles WHERE user_id=:u"), {"u":session["user_id"]}).mappings().first()
    return dict(row) if row else None

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name, email, pw = request.form["name"].strip(), request.form["email"].lower().strip(), request.form["password"]
        if len(pw) < 8:
            flash("Password must contain at least 8 characters.", "danger"); return redirect(url_for("register"))
        try:
            with engine.begin() as c:
                c.execute(text("INSERT INTO users(name,email,password_hash) VALUES(:n,:e,:p)"),
                          {"n":name,"e":email,"p":generate_password_hash(pw)})
                uid = c.execute(text("SELECT id FROM users WHERE email=:e"), {"e":email}).scalar()
                c.execute(text("INSERT INTO student_profiles(user_id) VALUES(:u)"), {"u":uid})
            flash("Account created. Sign in to continue.", "success")
            return redirect(url_for("login"))
        except SQLAlchemyError:
            flash("That email may already be registered, or the database is unavailable.", "danger")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        with engine.connect() as c:
            user = c.execute(text("SELECT * FROM users WHERE email=:e"), {"e":request.form["email"].lower().strip()}).mappings().first()
        if user and check_password_hash(user["password_hash"], request.form["password"]):
            session["user_id"], session["name"], session["role"] = user["id"], user["name"], user["role"]
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    p = current_profile()
    with engine.connect() as c:
        preds = c.execute(text("SELECT probability,prediction,created_at FROM predictions WHERE user_id=:u ORDER BY id DESC LIMIT 5"), {"u":session["user_id"]}).mappings().all()
    return render_template("dashboard.html", profile=p, predictions=preds, metrics=metrics)

@app.route("/profile", methods=["GET","POST"])
@login_required
def profile():
    if request.method == "POST":
        vals = {"u":session["user_id"], "branch":request.form.get("branch",""), "cgpa":float(request.form.get("cgpa") or 0),
        "tenth":float(request.form.get("tenth") or 0), "twelfth":float(request.form.get("twelfth") or 0),
        "internships":int(request.form.get("internships") or 0), "projects":int(request.form.get("projects") or 0),
        "coding":float(request.form.get("coding") or 0), "communication":float(request.form.get("communication") or 0),
        "skills":request.form.get("skills",""), "interests":request.form.get("interests","")}
        with engine.begin() as c:
            c.execute(text("""UPDATE student_profiles SET branch=:branch,cgpa=:cgpa,tenth=:tenth,twelfth=:twelfth,
            internships=:internships,projects=:projects,coding_score=:coding,communication_score=:communication,
            skills=:skills,interests=:interests WHERE user_id=:u"""), vals)
        flash("Profile saved.", "success"); return redirect(url_for("dashboard"))
    return render_template("profile.html", profile=current_profile())

@app.route("/predict", methods=["GET","POST"])
@login_required
def predict():
    p = current_profile()
    if request.method == "POST":
        data = {k:float(request.form.get(k) or 0) for k in ["cgpa","tenth","twelfth","internships","projects","coding_score","communication_score"]}
        prob = predict_placement(model, data)
        label = "Higher readiness" if prob >= 0.60 else "Needs improvement"
        with engine.begin() as c:
            c.execute(text("INSERT INTO predictions(user_id,probability,prediction) VALUES(:u,:p,:l)"),
                      {"u":session["user_id"],"p":prob,"l":label})
        return render_template("prediction_result.html", probability=round(prob*100,1), label=label, metrics=metrics)
    return render_template("predict.html", profile=p)

@app.route("/careers")
@login_required
def careers():
    p = current_profile() or {}
    roles = recommend_roles((p.get("skills") or "").split(","), (p.get("interests") or ""))
    return render_template("careers.html", roles=roles)

@app.route("/skill-gap", methods=["GET","POST"])
@login_required
def skill_gap():
    roles = []
    with engine.connect() as c:
        roles = c.execute(text("SELECT title,required_skills,description FROM job_roles ORDER BY title")).mappings().all()
    result = None
    if request.method == "POST":
        p = current_profile() or {}
        result = analyze_skill_gap((p.get("skills") or "").split(","), request.form.get("role",""))
    return render_template("skill_gap.html", roles=roles, result=result)

@app.route("/resume", methods=["GET","POST"])
@login_required
def resume():
    result = None
    if request.method == "POST":
        f = request.files.get("resume")
        if not f or "." not in f.filename or f.filename.rsplit(".",1)[1].lower() not in ALLOWED:
            flash("Upload a PDF, DOCX or TXT file.", "danger")
        else:
            filename = secure_filename(f"{session['user_id']}_{f.filename}")
            path = os.path.join(UPLOAD_DIR, filename); f.save(path)
            content = extract_resume_text(path)
            skills = extract_skills(content)
            with engine.begin() as c:
                c.execute(text("INSERT INTO resumes(user_id,filename,extracted_skills) VALUES(:u,:f,:s)"),
                          {"u":session["user_id"],"f":filename,"s":",".join(skills)})
            result = {"skills":skills, "filename":f.filename, "characters":len(content)}
    return render_template("resume.html", result=result)

@app.route("/admin")
@login_required
def admin():
    if session.get("role") != "admin":
        flash("Admin access required.", "danger"); return redirect(url_for("dashboard"))
    with engine.connect() as c:
        total = c.execute(text("SELECT COUNT(*) FROM users WHERE role='student'")).scalar()
        avg = c.execute(text("SELECT AVG(probability) FROM predictions")).scalar() or 0
        recent = c.execute(text("""SELECT u.name,u.email,p.probability,p.created_at FROM predictions p
          JOIN users u ON u.id=p.user_id ORDER BY p.id DESC LIMIT 20""")).mappings().all()
    return render_template("admin.html", total=total, avg=round(avg*100,1), recent=recent)

@app.route("/report")
@login_required
def report():
    p = current_profile() or {}
    with engine.connect() as c:
        pred = c.execute(text("SELECT probability,prediction,created_at FROM predictions WHERE user_id=:u ORDER BY id DESC LIMIT 1"), {"u":session["user_id"]}).mappings().first()
    output = io.StringIO(); w = csv.writer(output)
    w.writerow(["CareerPath AI Student Report"]); w.writerow(["Name",session.get("name")])
    for k,v in p.items():
        if k not in ("id","user_id"): w.writerow([k,v])
    if pred:
        w.writerow(["Latest placement readiness (%)",round(pred["probability"]*100,1)])
        w.writerow(["Assessment",pred["prediction"]])
    return send_file(io.BytesIO(output.getvalue().encode()), mimetype="text/csv",
                     as_attachment=True, download_name="careerpath_student_report.csv")

@app.route("/health")
def health():
    try:
        with engine.connect() as c: c.execute(text("SELECT 1"))
        return {"status":"ok","database":"connected","model":"loaded"}
    except Exception as e: return {"status":"degraded","database":"unavailable","detail":str(e)}, 503

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
