from flask import Blueprint, request, jsonify
from extensions import db
from models import Resume

resume_bp = Blueprint('resume', __name__)

@resume_bp.route('/api/resumes', methods=['GET'])
def get_resumes():
    resumes = Resume.query.order_by(Resume.uploaded_at.desc()).all()
    return jsonify([r.to_dict() for r in resumes])

@resume_bp.route('/api/resumes', methods=['POST'])
def add_resume():
    data = request.json
    if not data or not data.get('name') or not data.get('url'):
        return jsonify({"error": "Missing name or url"}), 400
        
    new_resume = Resume(
        name=data['name'],
        url=data['url'],
        is_active=False # default to false, admin can activate
    )
    
    # If it's the first resume, make it active
    if Resume.query.count() == 0:
        new_resume.is_active = True
        
    db.session.add(new_resume)
    db.session.commit()
    return jsonify(new_resume.to_dict()), 201

@resume_bp.route('/api/resumes/<int:id>/activate', methods=['PUT'])
def activate_resume(id):
    # Set all to false
    Resume.query.update({Resume.is_active: False})
    
    # Set requested to true
    resume = Resume.query.get_or_404(id)
    resume.is_active = True
    db.session.commit()
    
    return jsonify(resume.to_dict()), 200

@resume_bp.route('/api/resumes/<int:id>', methods=['DELETE'])
def delete_resume(id):
    resume = Resume.query.get_or_404(id)
    db.session.delete(resume)
    db.session.commit()
    return '', 204
