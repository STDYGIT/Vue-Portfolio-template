from flask import Blueprint, request, jsonify
from extensions import db
from models import Project

projects_bp = Blueprint('projects', __name__)

@projects_bp.route('/api/projects', methods=['GET'])
def get_projects():
    projects = Project.query.all()
    return jsonify([p.to_dict() for p in projects])

@projects_bp.route('/api/projects', methods=['POST'])
def add_project():
    data = request.json
    new_project = Project(
        title=data['title'],
        description=data['description'],
        image=data.get('image', ''),
        github=data.get('github', ''),
        live=data.get('live', ''),
        tags=",".join(data.get('tags', []))
    )
    db.session.add(new_project)
    db.session.commit()
    return jsonify(new_project.to_dict()), 201

@projects_bp.route('/api/projects/<int:id>', methods=['PUT'])
def update_project(id):
    project = Project.query.get_or_404(id)
    data = request.json
    project.title = data.get('title', project.title)
    project.description = data.get('description', project.description)
    project.image = data.get('image', project.image)
    project.github = data.get('github', project.github)
    project.live = data.get('live', project.live)
    if 'tags' in data:
        project.tags = ",".join(data['tags'])
    db.session.commit()
    return jsonify(project.to_dict()), 200

@projects_bp.route('/api/projects/<int:id>', methods=['DELETE'])
def delete_project(id):
    project = Project.query.get_or_404(id)
    db.session.delete(project)
    db.session.commit()
    return jsonify({"message": "Project deleted"}), 200
