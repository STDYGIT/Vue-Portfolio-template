from flask import Blueprint, request, jsonify
from extensions import db
from models import Education

education_bp = Blueprint('education', __name__)

@education_bp.route('/api/education', methods=['GET'])
def get_education():
    edu = Education.query.all()
    return jsonify([e.to_dict() for e in edu])

@education_bp.route('/api/education', methods=['POST'])
def add_education():
    data = request.json
    new_edu = Education(
        institute=data['institute'],
        degree=data['degree'],
        start_date=data['start_date'],
        end_date=data.get('end_date', 'Present'),
        status=data.get('status', 'Ongoing'),
        description=data.get('description', ''),
        logo=data.get('logo', ''),
        profile_link=data.get('profile_link', '')
    )
    db.session.add(new_edu)
    db.session.commit()
    return jsonify(new_edu.to_dict()), 201

@education_bp.route('/api/education/<int:id>', methods=['PUT'])
def update_education(id):
    edu = Education.query.get_or_404(id)
    data = request.json
    edu.institute = data.get('institute', edu.institute)
    edu.degree = data.get('degree', edu.degree)
    edu.start_date = data.get('start_date', edu.start_date)
    edu.end_date = data.get('end_date', edu.end_date)
    edu.status = data.get('status', edu.status)
    edu.description = data.get('description', edu.description)
    edu.logo = data.get('logo', edu.logo)
    edu.profile_link = data.get('profile_link', edu.profile_link)
    db.session.commit()
    return jsonify(edu.to_dict()), 200

@education_bp.route('/api/education/<int:id>', methods=['DELETE'])
def delete_education(id):
    edu = Education.query.get_or_404(id)
    db.session.delete(edu)
    db.session.commit()
    return jsonify({"message": "Education deleted"}), 200
