# PROJECT REPORT
## CareerPath AI – Intelligent Career Guidance, Skill Gap Analysis and Placement Prediction System

### Abstract
CareerPath AI is a web-based decision-support prototype that combines machine learning and rule-based skill matching to help students assess career readiness. Students maintain academic and skill profiles, receive a placement-readiness estimate, explore suitable job roles, analyze missing skills and upload resumes for keyword extraction. An administrator can review aggregate usage and prediction records. The system uses Python and Flask for application logic, MySQL for persistent storage, and scikit-learn for a Random Forest classification pipeline.

The supplied model is trained on generated synthetic data so the application can run without access to confidential student records. Consequently, its outputs demonstrate the mechanics of a predictive workflow and must not be interpreted as validated employment probabilities. A future institutional deployment would require consented, anonymized historical data, careful target definition, bias evaluation and independent validation.

### 1. Introduction
Students often have difficulty mapping academic performance and practical skills to changing job requirements. Career information is distributed across job descriptions, course platforms and placement resources. CareerPath AI provides a single interface for profile management, readiness assessment and skill-gap discovery.

### 2. Problem Statement
There is a need for an accessible system that organizes student profile information, estimates readiness using a transparent ML workflow and identifies skills that may improve alignment with selected entry-level roles.

### 3. Objectives
1. Develop a secure student registration and profile workflow.
2. Build and evaluate a supervised classification pipeline.
3. Provide role recommendations based on skill overlap.
4. Extract common technical skills from text-based resumes.
5. Compare student skills with role requirements.
6. Provide administrator-level aggregate analytics and downloadable reports.

### 4. Existing System and Proposed System
**Existing approach:** Students manually compare resumes with job descriptions, use disconnected career websites and depend on informal feedback. The process can be repetitive and inconsistent.

**Proposed approach:** CareerPath AI stores profile data centrally, runs an ML readiness estimate, ranks roles using skill overlap and displays missing skills with suggested learning actions.

### 5. Scope
The prototype targets undergraduate students and placement coordinators. It supports common entry-level technology roles. It does not guarantee placement, validate a person's employability, or replace a human career counselor.

### 6. Technology Stack
- Frontend: HTML5, CSS3, JavaScript, Bootstrap-free responsive styling
- Backend: Python 3, Flask
- Database: MySQL 8, SQLAlchemy, PyMySQL
- ML: NumPy, scikit-learn, Random Forest, train/test split
- Resume processing: pypdf, python-docx, regular-expression keyword extraction
- Reports: CSV export

### 7. System Modules
**Authentication:** Password hashing and session-based login.
**Student profile:** Academic marks, branch, internships, projects, coding and communication scores, skills and interests.
**Placement prediction:** Seven numerical features feed a trained Random Forest classifier. The system stores the probability and a broad readiness label.
**Career recommendation:** Calculates skill intersection divided by the required skill set for each role.
**Resume analyzer:** Extracts text from PDF, DOCX or TXT and detects terms from a controlled skills vocabulary.
**Skill-gap analysis:** Displays matched and missing role skills with learning actions.
**Admin dashboard:** Shows student count, mean stored readiness estimate and recent assessments.
**Reporting:** Exports a CSV snapshot of the student's profile and latest prediction.

### 8. Machine Learning Methodology
1. Generate a reproducible synthetic dataset with academic and skill-related features.
2. Create a binary demonstration target from a noisy weighted score.
3. Split data into training and test sets using stratification.
4. Standardize features with `StandardScaler`.
5. Train `RandomForestClassifier` with a fixed random seed.
6. Evaluate with accuracy, precision, recall, F1-score and confusion matrix.
7. Save the pipeline using joblib.
8. Load the model for inference.

**Features:** CGPA, 10th percentage, 12th percentage, internships, projects, coding score and communication score.

**Evaluation caution:** Metrics measure performance against synthetic labels, not real-world placement outcomes. A valid research study must use a representative dataset, prevent leakage, define the prediction time point and outcome, compare baseline models, tune only on training/validation data, and report subgroup performance.

### 9. System Architecture
Browser → Flask routes → service logic → ML engine / resume parser → SQLAlchemy → MySQL database. The ML pipeline is separated from web routes so it can be tested or replaced independently.

### 10. Database Design
- `users`: identity, email, password hash and role.
- `student_profiles`: one-to-one academic and skills profile.
- `predictions`: timestamped readiness estimates.
- `resumes`: uploaded filename and extracted skill terms.
- `job_roles`: role title, required skills and description.

Relationships: one user has one profile and many prediction/resume records. Foreign keys cascade on user deletion.

### 11. Functional Requirements
- Register and authenticate students.
- Update profile details.
- Generate a readiness estimate and persist it.
- Recommend roles based on profile skills.
- Parse supported resume formats.
- Display role skill gaps.
- Restrict administrator dashboard to admin role.
- Export student report.

### 12. Non-Functional Requirements
Usability, maintainability, modularity, reasonable local response time, data integrity and basic password hashing. Production security requires additional controls listed in README.

### 13. Testing Plan
| Test | Input / Action | Expected result |
|---|---|---|
| Registration | Valid unique email | Account created |
| Duplicate registration | Existing email | Friendly error |
| Login | Correct credentials | Dashboard opens |
| Profile | Valid numeric values | Values saved |
| Prediction | Complete profile values | Probability and label displayed |
| Career roles | Skills entered | Ranked role list |
| Resume | Text PDF/DOCX/TXT | Detected skills displayed |
| Skill gap | Select role | Matched/missing skills shown |
| Admin | Student account opens /admin | Access denied |
| Health | GET /health | DB and model status |

### 14. Advantages
- Consolidates student career information.
- Encourages evidence-based skill development.
- Demonstrates a complete ML-to-web integration.
- Modular architecture supports future datasets and models.
- Provides downloadable records for review.

### 15. Limitations
Synthetic training labels; limited role catalogue; keyword-based resume extraction; no OCR for scanned PDFs; no external job-market feed; and no validated causal link between the selected features and employment outcomes.

### 16. Future Scope
- Train and validate on consented anonymized placement data.
- Add explainability using SHAP and calibration plots.
- Add multilingual resume parsing and OCR.
- Integrate verified job APIs and learning platforms.
- Add recruiter and placement-cell workflows.
- Deploy with Docker, HTTPS, monitoring and automated tests.
- Conduct fairness audits and human review.

### 17. Conclusion
CareerPath AI demonstrates how web engineering, relational databases, text processing and supervised machine learning can be combined in a student-facing career support prototype. It is suitable as a foundation for a final-year project demonstration. Meaningful real-world prediction requires representative data, validation and governance beyond the included synthetic example.

### References
1. Scikit-learn documentation, https://scikit-learn.org/stable/
2. Flask documentation, https://flask.palletsprojects.com/
3. SQLAlchemy documentation, https://docs.sqlalchemy.org/
4. MySQL Reference Manual, https://dev.mysql.com/doc/
5. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” JMLR, 2011.
