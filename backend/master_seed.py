from app import create_app
from extensions import db
from models import Project, Skill, Experience, Education

app = create_app()

def seed_all():
    with app.app_context():
        print("Clearing existing data...")
        db.session.query(Project).delete()
        db.session.query(Skill).delete()
        db.session.query(Experience).delete()
        db.session.query(Education).delete()
        db.session.commit()

        print("Seeding new data...")

        p = Project(title="""Acedca""", description="""Ace DCA is a free academic resource hub for the Department of Computer Application at Chaudhary Charan Singh University (CCSU). Access syllabi, PYQs, and study materials. Built for learners, by learners, made by Jatin Gera..""", image="""https://acedca.in/og-image.png""", github="""https://github.com/STDYGIT/vue-backend-acedca""", live="""https://acedca.in""", tags="""Vue,AWS EC2,Docker,CI/CD""")
        db.session.add(p)

        s = Skill(name="""Tailwind""", category="""Design""", icon="""logos:tailwindcss""")
        db.session.add(s)
        s = Skill(name="""Python""", category="""Language""", icon="""logos:python""")
        db.session.add(s)
        s = Skill(name="""Vue.js""", category="""Frontend""", icon="""logos:vue""")
        db.session.add(s)
        s = Skill(name="""Flask""", category="""Backend""", icon="""logos:flask""")
        db.session.add(s)
        s = Skill(name="""Java""", category="""Backend""", icon="""logos:java""")
        db.session.add(s)
        s = Skill(name="""Django""", category="""Backend""", icon="""logos:django-icon""")
        db.session.add(s)
        s = Skill(name="""MongoDB""", category="""Backend""", icon="""logos:mongodb-icon""")
        db.session.add(s)
        s = Skill(name="""NeonDB""", category="""Backend""", icon="""logos:postgresql""")
        db.session.add(s)
        s = Skill(name="""Supabase""", category="""Backend""", icon="""logos:supabase-icon""")
        db.session.add(s)
        s = Skill(name="""Cloudinary""", category="""Backend""", icon="""logos:cloudinary-icon""")
        db.session.add(s)
        s = Skill(name="""Docker""", category="""Infra / DevOps""", icon="""logos:docker-icon""")
        db.session.add(s)
        s = Skill(name="""CI/CD Pipelines""", category="""Infra / DevOps""", icon="""logos:github-actions""")
        db.session.add(s)
        s = Skill(name="""GitHub""", category="""Infra / DevOps""", icon="""logos:github-icon""")
        db.session.add(s)
        s = Skill(name="""AWS EC2""", category="""Infra / DevOps""", icon="""logos:aws""")
        db.session.add(s)
        s = Skill(name="""Netlify""", category="""Infra / DevOps""", icon="""logos:netlify-icon""")
        db.session.add(s)
        s = Skill(name="""Vercel""", category="""Infra / DevOps""", icon="""logos:vercel-icon""")
        db.session.add(s)
        s = Skill(name="""Render""", category="""Infra / DevOps""", icon="""simple-icons:render""")
        db.session.add(s)
        s = Skill(name="""Railway""", category="""Infra / DevOps""", icon="""simple-icons:railway""")
        db.session.add(s)
        s = Skill(name="""Tailwind""", category="""Frontend""", icon="""logos:tailwindcss-icon""")
        db.session.add(s)

        exp = Experience(company="""Foundation for Smart Manufacturing IIT Delhi""", role="""Software and Machine Learning Intern""", duration="""April 2025 - September 2025""", description="""Worked over several Software and Machine Learning based projects. Violation detection (Image Processing) , Asyncronus Task scheduling system""", logo="""https://www.iafsm.in/images/2022/01/19/fsmlogo.png""")
        db.session.add(exp)

        edu_obj = Education(institute="""IIT Madras""", degree="""BS in Data Science and Applications""", start_date="""2024""", end_date="""Present""", status="""Ongoing""", description="""Focusing on large-scale data analysis, machine learning, Software Development.""", logo="""https://seek.onlinedegree.iitm.ac.in/assets/img/logos/iitm-logo@3x.png""")
        db.session.add(edu_obj)
        edu_obj = Education(institute="""CCS University""", degree="""B.Sc (Hons) Computer Science""", start_date="""2023""", end_date="""2026""", status="""Completed""", description="""Foundational studies in algorithms, data structures, and software engineering.""", logo="""https://www.ccsuniversity.ac.in/assets/images/CCSU-Logo.jpg""")
        db.session.add(edu_obj)

        db.session.commit()
        print("Database successfully seeded with master data!")

if __name__ == "__main__":
    seed_all()
