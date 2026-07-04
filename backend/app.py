import os
import logging
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)
from flask import Flask
from flask_cors import CORS
from werkzeug.security import generate_password_hash
from extensions import db
from models import User, Project, Skill, Experience, Education, CodingProfile

# Import Blueprints
from routes.auth import auth_bp
from routes.projects import projects_bp
from routes.skills import skills_bp
from routes.experience import experience_bp
from routes.education import education_bp
from routes.contact import contact_bp
from routes.resume import resume_bp
from routes.coding_profiles import coding_profiles_bp
from routes.webauthn import webauthn_bp

def create_app():
    load_dotenv()
    
    logger.info("=" * 50)
    logger.info("🚀 SYSTEM BOOTING: INITIALIZING SEQUENCE")
    logger.info("=" * 50)
    
    app = Flask(__name__)
    
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///portfolio.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'your-secret-key-change-it'
    
    if os.environ.get('DATABASE_URL'):
        logger.info("Database URL detected. Connecting to production database...")
    else:
        logger.warning("No DATABASE_URL found. Falling back to local SQLite.")
    
    CORS(app)
    logger.info("Cross-Origin Resource Sharing (CORS) configured.")
    
    db.init_app(app)
    logger.info("Database extensions initialized.")

    # Register Blueprints
    logger.info("Registering API Blueprints...")
    app.register_blueprint(auth_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(skills_bp)
    app.register_blueprint(experience_bp)
    app.register_blueprint(education_bp)
    app.register_blueprint(contact_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(coding_profiles_bp)
    app.register_blueprint(webauthn_bp)
    logger.info("All Blueprints registered successfully.")

    with app.app_context():
        logger.info("Establishing application context and verifying database schemas...")
        db.create_all()
        seed_data()
        
    logger.info("✅ BOOT SEQUENCE COMPLETE. SYSTEM ONLINE.")
    logger.info("=" * 50)
    return app

def seed_data():
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', password=generate_password_hash('bsmshvpss7@portfolio'))
        db.session.add(admin)
        print("Admin user created with production password")

    if not Skill.query.first():
        skills = [
            {"name": "Vue 3", "category": "Frontend", "icon": "logos:vue"},
            {"name": "Flask", "category": "Backend", "icon": "logos:flask"},
            {"name": "Tailwind", "category": "Design", "icon": "logos:tailwindcss"},
            {"name": "Python", "category": "Language", "icon": "logos:python"}
        ]
        for s in skills:
            db.session.add(Skill(**s))
        print("Skills seeded!")

    if not Project.query.first():
        projects = [
            {
                "title": "AcedCA",
                "description": "Ace DCA is a free academic resource hub for the Department of Computer Application at Chaudhary Charan Singh University (CCSU). Access syllabi, PYQs, and study materials. Built for learners, by learners, made by Jatin Gera..",
                "tags": "Vue 3,Flask,AWS,PostgreSQL,Redis,Docker,Python,Nginx",
                "image": "https://acedca.in/og-image.png"
            }
        ]
        for p in projects:
            db.session.add(Project(**p))
        print("Projects seeded!")

    if not Experience.query.first():
        experiences = [
            {
                "company": "Foundation for Smart Manufacturing IIT Delhi",
                "role": "Software and Machine Learning Intern",
                "duration": "April 2025 - September 2025",
                "description": "Worked over several Software and Machine Learning based projects. Violation detection (Image Processing) , Asyncronus Task scheduling system",
                "logo": "https://www.iafsm.in/images/2022/01/19/fsmlogo.png",
                "skills": "Python,Image Processing,Async Task Scheduling,Machine Learning"
            },
        ]
        for e in experiences:
            db.session.add(Experience(**e))
        print("Experiences seeded!")

    if not Education.query.first():
        educations = [
            {
                "institute": "IIT Madras",
                "degree": "BS in Data Science and Applications",
                "start_date": "2024",
                "end_date": "Present",
                "status": "Ongoing",
                "description": "Focusing on large-scale data analysis, machine learning, Software Development.",
                "logo": "https://seek.onlinedegree.iitm.ac.in/assets/img/logos/iitm-logo@3x.png"
            },
            {
                "institute": "CCS University",
                "degree": "B.Sc (Hons) Computer Science",
                "start_date": "2023",
                "end_date": "2026",
                "status": "Completed",
                "description": "Foundational studies in algorithms, data structures, and software engineering.",
                "logo": "https://www.ccsuniversity.ac.in/assets/images/CCSU-Logo.jpg"
            }
        ]
        for e in educations:
            db.session.add(Education(**e))
        print("Education seeded!")

    if not CodingProfile.query.first():
        profiles = [
            {"platform": "LeetCode", "username": "jatin_code", "url": "https://leetcode.com/jatin_code", "icon": "simple-icons:leetcode"},
            {"platform": "HackerRank", "username": "jatin_code", "url": "https://www.hackerrank.com/jatin_code", "icon": "simple-icons:hackerrank"},
            {"platform": "Codolio", "username": "jatin_code", "url": "https://codolio.com/profile/jatin_code", "icon": "ph:code-bold"}
        ]
        for p in profiles:
            db.session.add(CodingProfile(**p))
        print("Coding Profiles seeded!")
    
    db.session.commit()

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5002, debug=True)
