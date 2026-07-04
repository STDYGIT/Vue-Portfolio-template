from extensions import db
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(300))
    github = db.Column(db.String(300))
    live = db.Column(db.String(300))
    tags = db.Column(db.String(200)) # Stored as comma-separated

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "image": self.image or '',
            "github": self.github or '',
            "live": self.live or '',
            "tags": [t.strip() for t in self.tags.split(',')] if self.tags else []
        }

class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    icon = db.Column(db.String(100))

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "icon": self.icon or ''
        }

class Experience(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    logo = db.Column(db.String(300))
    skills = db.Column(db.String(300)) # Comma-separated skills

    def to_dict(self):
        return {
            "id": self.id,
            "company": self.company,
            "role": self.role,
            "duration": self.duration,
            "description": self.description,
            "logo": self.logo or '',
            "skills": [s.strip() for s in self.skills.split(',')] if self.skills else []
        }

class Education(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    institute = db.Column(db.String(100), nullable=False)
    degree = db.Column(db.String(100), nullable=False)
    start_date = db.Column(db.String(50), nullable=False)
    end_date = db.Column(db.String(50))
    status = db.Column(db.String(20), default="Ongoing")
    description = db.Column(db.Text)
    logo = db.Column(db.String(300))
    profile_link = db.Column(db.String(500))

    def to_dict(self):
        return {
            "id": self.id,
            "institute": self.institute,
            "degree": self.degree,
            "start_date": self.start_date,
            "end_date": self.end_date or 'Present',
            "status": self.status or 'Ongoing',
            "description": self.description or '',
            "logo": self.logo or '',
            "profile_link": self.profile_link or ''
        }

class Resume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    is_active = db.Column(db.Boolean, default=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "url": self.url,
            "is_active": self.is_active,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None
        }

class CodingProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    platform = db.Column(db.String(50), nullable=False)
    username = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    icon = db.Column(db.String(100)) # e.g., logos:leetcode

    def to_dict(self):
        return {
            "id": self.id,
            "platform": self.platform,
            "username": self.username,
            "url": self.url,
            "icon": self.icon or ''
        }

class WebAuthnCredential(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    credential_id = db.Column(db.LargeBinary, unique=True, nullable=False)
    public_key = db.Column(db.LargeBinary, nullable=False)
    sign_count = db.Column(db.Integer, default=0)
    transports = db.Column(db.String(200)) # Comma separated list of transports
    name = db.Column(db.String(100)) # Friendly name for the device

    def to_dict(self):
        return {
            "id": self.id,
            "credential_id": self.credential_id.hex(),
            "sign_count": self.sign_count,
            "transports": self.transports.split(',') if self.transports else [],
            "name": self.name or "Unknown Device"
        }
