from flask import Blueprint, request, jsonify
from extensions import db
from models import CodingProfile

coding_profiles_bp = Blueprint('coding_profiles', __name__)

@coding_profiles_bp.route('/api/coding-profiles', methods=['GET'])
def get_coding_profiles():
    profiles = CodingProfile.query.all()
    return jsonify([p.to_dict() for p in profiles])

@coding_profiles_bp.route('/api/coding-profiles', methods=['POST'])
def add_coding_profile():
    data = request.json
    new_profile = CodingProfile(
        platform=data['platform'],
        username=data['username'],
        url=data['url'],
        icon=data.get('icon', '')
    )
    db.session.add(new_profile)
    db.session.commit()
    return jsonify(new_profile.to_dict()), 201

@coding_profiles_bp.route('/api/coding-profiles/<int:id>', methods=['PUT'])
def update_coding_profile(id):
    profile = CodingProfile.query.get_or_404(id)
    data = request.json
    profile.platform = data.get('platform', profile.platform)
    profile.username = data.get('username', profile.username)
    profile.url = data.get('url', profile.url)
    profile.icon = data.get('icon', profile.icon)
    db.session.commit()
    return jsonify(profile.to_dict()), 200

@coding_profiles_bp.route('/api/coding-profiles/<int:id>', methods=['DELETE'])
def delete_coding_profile(id):
    profile = CodingProfile.query.get_or_404(id)
    db.session.delete(profile)
    db.session.commit()
    return jsonify({"message": "Profile deleted"}), 200
