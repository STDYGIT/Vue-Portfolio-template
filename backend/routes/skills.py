from flask import Blueprint, request, jsonify
from extensions import db
from models import Skill

skills_bp = Blueprint('skills', __name__)

@skills_bp.route('/api/skills', methods=['GET'])
def get_skills():
    skills = Skill.query.all()
    return jsonify([s.to_dict() for s in skills])

@skills_bp.route('/api/skills', methods=['POST'])
def add_skill():
    data = request.json
    new_skill = Skill(
        name=data['name'],
        category=data['category'],
        icon=data.get('icon', '')
    )
    db.session.add(new_skill)
    db.session.commit()
    return jsonify(new_skill.to_dict()), 201

@skills_bp.route('/api/skills/<int:id>', methods=['PUT'])
def update_skill(id):
    skill = Skill.query.get_or_404(id)
    data = request.json
    skill.name = data.get('name', skill.name)
    skill.category = data.get('category', skill.category)
    skill.icon = data.get('icon', skill.icon)
    db.session.commit()
    return jsonify(skill.to_dict()), 200

@skills_bp.route('/api/skills/<int:id>', methods=['DELETE'])
def delete_skill(id):
    skill = Skill.query.get_or_404(id)
    db.session.delete(skill)
    db.session.commit()
    return jsonify({"message": "Skill deleted"}), 200
