import streamlit as st
import hashlib
from database import create_tables, conn, cursor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

create_tables()

# ================= PASSWORD =================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(stored_password, provided_password):
    return stored_password == hashlib.sha256(provided_password.encode()).hexdigest()

# ================= AI SCORING =================
def calculate_score(resume_text, internship_text):
    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform([resume_text, internship_text])
    similarity = cosine_similarity(vectors[0:1], vectors[1:2])
    return round(similarity[0][0] * 100, 2)

# ================= DEMO COMPANIES =================
demo_companies = ["TechNova", "CodeSphere", "DataMind"]

for company in demo_companies:
    cursor.execute("SELECT * FROM users WHERE username=?", (company,))
    if not cursor.fetchone():
        cursor.execute("""
        INSERT INTO users
        (full_name, age, email, phone, dob, username, password, role, extra_info)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            company + " Pvt Ltd",
            0,
            company.lower()+"@company.com",
            "0000000000",
            "",
            company,
            hash_password("1234"),
            "Company",
            "Demo Company"
        ))
        conn.commit()

# ================= SESSION =================
if "page" not in st.session_state:
    st.session_state.page = "home"

# ======================================================
# ================= PREMIUM HOME ========================
# ======================================================
if st.session_state.page == "home":

    st.markdown("""
    <style>
    .main-container {
        display:flex;
        justify-content:center;
        align-items:center;
        height:80vh;
    }
    .card {
        background:linear-gradient(145deg,#141414,#1c1c1c);
        padding:60px;
        border-radius:20px;
        text-align:center;
        box-shadow:0 0 40px rgba(229,9,20,0.2);
        width:450px;
    }
    .title {
        font-size:48px;
        font-weight:700;
        color:white;
    }
    .subtitle {
        font-size:18px;
        color:#cccccc;
        margin-bottom:40px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="main-container"><div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="title">🚀 HireSense AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">AI-Powered Internship Recruitment Platform</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Login"):
            st.session_state.page = "login"
    with col2:
        if st.button("Register"):
            st.session_state.page = "register"

    st.markdown('</div></div>', unsafe_allow_html=True)

# ======================================================
# ================= LOGIN ===============================
# ======================================================
elif st.session_state.page == "login":

    st.header("Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    role = st.selectbox("Role", ["Student", "Company"])

    if st.button("Login"):

        if username == "admin" and password == "1234":
            st.session_state.role = role
            st.session_state.username = username
            st.session_state.page = "dashboard"
        else:
            cursor.execute("SELECT * FROM users WHERE username=? AND role=?",
                           (username, role))
            user = cursor.fetchone()

            if user and verify_password(user[7], password):
                st.session_state.role = role
                st.session_state.username = username
                st.session_state.page = "dashboard"
            else:
                st.error("Invalid Credentials")

    if st.button("Back"):
        st.session_state.page = "home"
# ======================================================
# ================= REGISTER ===========================
# ======================================================
elif st.session_state.page == "register":

    st.header("Register")

    full_name = st.text_input("Full Name")
    age = st.number_input("Age", min_value=16, max_value=100)
    email = st.text_input("Email")
    phone = st.text_input("Phone")
    role = st.selectbox("Role", ["Student", "Company"])

    username = st.text_input("Choose Username")
    password = st.text_input("Create Password", type="password")

    if st.button("Create Account"):

        if not username or not password:
            st.error("Username and Password required")
        else:
            try:
                cursor.execute("""
                INSERT INTO users
                (full_name, age, email, phone, dob, username, password, role, extra_info)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    full_name,
                    age,
                    email,
                    phone,
                    "",
                    username,
                    hash_password(password),
                    role,
                    ""
                ))

                conn.commit()
                st.success("Account Created Successfully!")
                st.session_state.page = "login"
                st.rerun()

            except:
                st.error("Username already exists!")

    if st.button("Back"):
        st.session_state.page = "home"


# ======================================================
# ================= DASHBOARD ==========================
# ======================================================
elif st.session_state.page == "dashboard":

    role = st.session_state.role
    username = st.session_state.username

    st.sidebar.success(f"{username} ({role})")

    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.session_state.page = "home"
        st.rerun()

    # ================= STUDENT =================
    if role == "Student":

        menu = st.sidebar.radio("Menu", ["Internships", "My Applications"])

        if menu == "Internships":

            cursor.execute("SELECT * FROM internships")
            internships = cursor.fetchall()

            for internship in internships:
                st.subheader(internship[2])
                st.write("Company:", internship[1])
                st.write("Duration:", internship[6])
                st.write("Stipend:", internship[7])

                if st.button("View & Apply", key=internship[0]):
                    st.session_state.selected_internship = internship[0]
                    st.session_state.page = "internship_detail"

        elif menu == "My Applications":

            cursor.execute("""
            SELECT internships.title, internships.company_name,
                   applications.score, applications.suitability, applications.status
            FROM applications
            JOIN internships ON applications.internship_id = internships.id
            WHERE applications.student_username = ?
            """, (username,))

            apps = cursor.fetchall()

            for app in apps:
                st.write("Internship:", app[0])
                st.write("Company:", app[1])
                st.write("Score:", app[2])
                st.write("AI Result:", app[3])
                st.write("Status:", app[4])
                st.markdown("---")

    # ================= COMPANY =================
    elif role == "Company":

        menu = st.sidebar.radio(
            "Company Menu",
            ["Post Internship", "Posted Internships", "View Applicants"]
        )

        if menu == "Post Internship":

            title = st.text_input("Title")
            description = st.text_area("Description")
            eligibility = st.text_area("Eligibility")
            skills = st.text_input("Skills")
            duration = st.text_input("Duration")
            stipend = st.text_input("Stipend")

            if st.button("Post Internship"):

                cursor.execute("""
                INSERT INTO internships
                (company_name,title,description,eligibility,skills,duration,stipend)
                VALUES (?,?,?,?,?,?,?)
                """,
                (username,title,description,eligibility,skills,duration,stipend))

                conn.commit()
                st.success("Internship Posted!")

        elif menu == "Posted Internships":

            cursor.execute("SELECT * FROM internships WHERE company_name=?", (username,))
            internships = cursor.fetchall()

            if not internships:
                st.info("No internships posted yet.")
            else:
                for internship in internships:
                    st.subheader(internship[2])
                    st.write("Duration:", internship[6])
                    st.write("Stipend:", internship[7])
                    st.markdown("---")

        elif menu == "View Applicants":

            cursor.execute("""
            SELECT applications.id, internships.title,
                   applications.student_username,
                   applications.score,
                   applications.suitability,
                   applications.status
            FROM applications
            JOIN internships ON applications.internship_id = internships.id
            WHERE internships.company_name = ?
            ORDER BY applications.score DESC
            """, (username,))

            applicants = cursor.fetchall()

            if not applicants:
                st.info("No applications yet.")
            else:
                for app in applicants:

                    st.subheader(app[1])
                    st.write("Student:", app[2])
                    st.write("Score:", app[3])
                    st.write("AI Result:", app[4])
                    st.write("Status:", app[5])

                    new_status = st.selectbox(
                        "Update Status",
                        ["Pending","Accepted","Rejected"],
                        index=["Pending","Accepted","Rejected"].index(app[5]),
                        key=str(app[0])
                    )

                    if st.button("Update", key="btn"+str(app[0])):
                        cursor.execute("""
                        UPDATE applications
                        SET status=?
                        WHERE id=?
                        """,(new_status,app[0]))
                        conn.commit()
                        st.success("Updated!")

                    st.markdown("---")

# ======================================================
# ================= INTERNSHIP DETAIL ==================
# ======================================================
elif st.session_state.page == "internship_detail":

    internship_id = st.session_state.selected_internship

    cursor.execute("SELECT * FROM internships WHERE id=?", (internship_id,))
    internship = cursor.fetchone()

    st.header(internship[2])
    st.write("Company:", internship[1])
    st.write("Description:", internship[3])
    st.write("Eligibility:", internship[4])
    st.write("Skills:", internship[5])
    st.write("Duration:", internship[6])
    st.write("Stipend:", internship[7])

    resume = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

    if st.button("Submit Application"):

        if resume is None:
            st.error("Please upload resume before submitting.")
        else:
            internship_text = internship[3] + " " + internship[5]
            resume_text = resume.read().decode("latin-1")

            score = calculate_score(resume_text, internship_text)
            suitability = "Suitable" if score >= 60 else "Not Suitable"

            cursor.execute("""
            INSERT INTO applications
            (student_username,internship_id,resume_text,score,suitability,status)
            VALUES (?,?,?,?,?,?)
            """,
            (st.session_state.username,internship_id,
             resume_text,score,suitability,"Pending"))

            conn.commit()

            st.success(f"Applied! Score: {score}% | {suitability}")

    if st.button("Back"):
        st.session_state.page = "dashboard"
