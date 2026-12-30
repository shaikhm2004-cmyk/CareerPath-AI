"""Reproducible educational ML pipeline. Synthetic data is for demonstration, not real hiring decisions."""
import os, joblib, numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

FEATURES = ["cgpa","tenth","twelfth","internships","projects","coding_score","communication_score"]
MODEL_PATH = "placement_model.joblib"

def train_or_load_model():
    if os.path.exists(MODEL_PATH):
        try:
            obj = joblib.load(MODEL_PATH)
            return obj["model"], obj["metrics"]
        except Exception: pass
    rng = np.random.default_rng(42)
    n = 1600
    x = np.column_stack([
      rng.uniform(4.5,10,n), rng.uniform(40,100,n), rng.uniform(40,100,n),
      rng.integers(0,4,n), rng.integers(0,7,n), rng.uniform(0,100,n), rng.uniform(0,100,n)
    ])
    score = (x[:,0]-5)*0.55 + (x[:,1]-50)*0.012 + (x[:,2]-50)*0.012 + x[:,3]*0.42 + x[:,4]*0.22 + x[:,5]*0.012 + x[:,6]*0.008
    score += rng.normal(0,0.65,n)
    y = (score > 4.2).astype(int)
    Xtr,Xte,ytr,yte = train_test_split(x,y,test_size=.2,random_state=42,stratify=y)
    pipe = Pipeline([("scale",StandardScaler()),("rf",RandomForestClassifier(n_estimators=180,max_depth=8,min_samples_leaf=4,class_weight="balanced",random_state=42))])
    pipe.fit(Xtr,ytr); yp=pipe.predict(Xte)
    cm=confusion_matrix(yte,yp).tolist()
    metrics={"accuracy":round(accuracy_score(yte,yp),3),"precision":round(precision_score(yte,yp,zero_division=0),3),
             "recall":round(recall_score(yte,yp,zero_division=0),3),"f1":round(f1_score(yte,yp,zero_division=0),3),"confusion_matrix":cm,
             "dataset_note":"Synthetic demonstration dataset; replace with institution-approved anonymized data for research."}
    joblib.dump({"model":pipe,"metrics":metrics},MODEL_PATH)
    return pipe,metrics

def predict_placement(model, data):
    row = np.array([[float(data.get(k,0)) for k in FEATURES]])
    return float(model.predict_proba(row)[0][1])

ROLE_SKILLS = {
"Python Developer":["python","sql","git","flask","api","oop"],
"Data Analyst":["python","sql","excel","power bi","statistics","visualization"],
"Machine Learning Engineer":["python","machine learning","scikit-learn","statistics","sql","deep learning"],
"Frontend Developer":["html","css","javascript","react","git","ui"],
"Cybersecurity Analyst":["networking","linux","python","security","siem","sql"],
"Cloud Engineer":["linux","aws","docker","networking","python","git"]
}
def recommend_roles(skills, interests=""):
    user={s.strip().lower() for s in skills if s.strip()}
    interest=set(interests.lower().replace(","," ").split())
    scored=[]
    for role, req in ROLE_SKILLS.items():
        matched=sorted(user.intersection(req))
        bonus=sum(1 for w in interest if w in role.lower())
        scored.append({"title":role,"score":round((len(matched)/len(req))*100,1),"matched":matched,"missing":[s for s in req if s not in user]})
    return sorted(scored,key=lambda x:x["score"],reverse=True)
def analyze_skill_gap(skills, role):
    req=ROLE_SKILLS.get(role,[])
    have={s.strip().lower() for s in skills if s.strip()}
    matched=[s for s in req if s in have]
    missing=[s for s in req if s not in have]
    return {"role":role,"matched":matched,"missing":missing,"match":round(100*len(matched)/max(1,len(req)),1),
            "plan":[f"Learn {s} fundamentals and complete one practical mini-project." for s in missing]}
def model_metrics(metrics): return metrics
