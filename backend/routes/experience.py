from flask import Blueprint, request, jsonify
from extensions import db
from models import Experience

experience_bp = Blueprint('experience', __name__)

@experience_bp.route('/api/experience', methods=['GET'])
def get_experience():
    exp = Experience.query.all()
    return jsonify([e.to_dict() for e in exp])

@experience_bp.route('/api/experience', methods=['POST'])
def add_experience():
    data = request.json
    new_exp = Experience(
        company=data['company'],
        role=data['role'],
        duration=data['duration'],
        description=data['description'],
        logo=data.get('logo', ''),
        skills=data.get('skills', '')
    )
    db.session.add(new_exp)
    db.session.commit()
    return jsonify(new_exp.to_dict()), 201

@experience_bp.route('/api/experience/<int:id>', methods=['PUT'])
def update_experience(id):
    exp = Experience.query.get_or_404(id)
    data = request.json
    exp.company = data.get('company', exp.company)
    exp.role = data.get('role', exp.role)
    exp.duration = data.get('duration', exp.duration)
    exp.description = data.get('description', exp.description)
    exp.logo = data.get('logo', exp.logo)
    exp.skills = data.get('skills', exp.skills)
    db.session.commit()
    return jsonify(exp.to_dict()), 200

@experience_bp.route('/api/experience/<int:id>', methods=['DELETE'])
def delete_experience(id):
    exp = Experience.query.get_or_404(id)
    db.session.delete(exp)
    db.session.commit()
    return jsonify({"message": "Experience deleted"}), 200
