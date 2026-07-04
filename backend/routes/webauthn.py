from flask import Blueprint, request, jsonify, session
from webauthn import (
    generate_registration_options,
    verify_registration_response,
    generate_authentication_options,
    verify_authentication_response,
    options_to_json,
)
from webauthn.helpers import base64url_to_bytes
from webauthn.helpers.structs import (
    AttestationConveyancePreference,
    AuthenticatorSelectionCriteria,
    UserVerificationRequirement,
    AuthenticatorAttachment,
    ResidentKeyRequirement,
    PublicKeyCredentialDescriptor,
)
from extensions import db
from models import User, WebAuthnCredential
import os

from flask import Blueprint, request, session, jsonify

webauthn_bp = Blueprint('webauthn', __name__)

# Allowed domains for Passkeys
ALLOWED_DOMAINS = {
    "portfolio.dev-gera.tech": "https://portfolio.dev-gera.tech",
    "vue-frontend-portfolio.netlify.app": "https://vue-frontend-portfolio.netlify.app",
    "localhost:5173": "http://localhost:5173"
}

def get_webauthn_config():
    # Use Origin or Referer header as Netlify doesn't pass X-Forwarded-Host in all proxy modes
    raw_origin = request.headers.get("Origin") or request.headers.get("Referer")
    
    if raw_origin:
        # Parse the host from the URL
        host = raw_origin.split("//")[-1].split("/")[0]
    else:
        host = request.headers.get("Host", "localhost")
    
    # Use the domain as the RP_ID
    rp_id = host.split(":")[0]
    
    # Determine the origin (full URL)
    origin = ALLOWED_DOMAINS.get(host)
    if not origin:
        # Construct origin based on host detection
        proto = "http" if "localhost" in host else "https"
        origin = f"{proto}://{host}"
        
    return rp_id, "Jatin Portfolio", origin

@webauthn_bp.route('/api/webauthn/register/options', methods=['POST'])
def register_options():
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    user = User.query.get(session['user_id'])
    
    # Existing credentials
    credentials = WebAuthnCredential.query.filter_by(user_id=user.id).all()
    exclude_credentials = [
        PublicKeyCredentialDescriptor(id=c.credential_id) for c in credentials
    ]
    
    rp_id, rp_name, origin = get_webauthn_config()
    
    options = generate_registration_options(
        rp_id=rp_id,
        rp_name=rp_name,
        user_id=str(user.id).encode(),
        user_name=user.username,
        exclude_credentials=exclude_credentials,
        authenticator_selection=AuthenticatorSelectionCriteria(
            authenticator_attachment=AuthenticatorAttachment.PLATFORM,
            resident_key=ResidentKeyRequirement.PREFERRED,
            user_verification=UserVerificationRequirement.PREFERRED,
        ),
        attestation=AttestationConveyancePreference.NONE,
    )
    
    session['registration_challenge'] = options.challenge
    return options_to_json(options)

@webauthn_bp.route('/api/webauthn/register/verify', methods=['POST'])
def register_verify():
    if 'user_id' not in session or 'registration_challenge' not in session:
        return jsonify({"error": "Unauthorized or missing challenge"}), 401
    
    user = User.query.get(session['user_id'])
    challenge = session.pop('registration_challenge')
    
    rp_id, rp_name, origin = get_webauthn_config()
    
    try:
        registration_verification = verify_registration_response(
            credential=request.json,
            expected_challenge=challenge,
            expected_origin=origin,
            expected_rp_id=rp_id,
        )
        
        # Try to get device name from User-Agent
        user_agent = request.headers.get('User-Agent', 'Unknown Device')
        device_name = "Device"
        if 'Chrome' in user_agent: device_name = 'Chrome on '
        elif 'Firefox' in user_agent: device_name = 'Firefox on '
        elif 'Safari' in user_agent: device_name = 'Safari on '
        
        if 'Macintosh' in user_agent: device_name += 'Mac'
        elif 'Windows' in user_agent: device_name += 'Windows'
        elif 'iPhone' in user_agent: device_name += 'iPhone'
        elif 'Android' in user_agent: device_name += 'Android'
        else: device_name = user_agent[:30]

        # Save credential
        new_cred = WebAuthnCredential(
            user_id=user.id,
            credential_id=registration_verification.credential_id,
            public_key=registration_verification.credential_public_key,
            sign_count=registration_verification.sign_count,
            transports=",".join(request.json.get('response', {}).get('transports', [])),
            name=device_name
        )
        db.session.add(new_cred)
        db.session.commit()
        
        return jsonify({"message": "Registration successful"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@webauthn_bp.route('/api/webauthn/login/options', methods=['POST'])
def login_options():
    # We assume 'admin' for now as it's a single user portfolio
    user = User.query.filter_by(username='admin').first()
    if not user:
        return jsonify({"error": "Admin user not found"}), 404
        
    credentials = WebAuthnCredential.query.filter_by(user_id=user.id).all()
    allow_credentials = [
        PublicKeyCredentialDescriptor(id=c.credential_id) for c in credentials
    ]
    
    if not allow_credentials:
        return jsonify({"error": "No passkeys registered"}), 400
        
    rp_id, rp_name, origin = get_webauthn_config()
    
    options = generate_authentication_options(
        rp_id=rp_id,
        allow_credentials=allow_credentials,
        user_verification=UserVerificationRequirement.PREFERRED,
    )
    
    session['authentication_challenge'] = options.challenge
    return options_to_json(options)

@webauthn_bp.route('/api/webauthn/login/verify', methods=['POST'])
def login_verify():
    if 'authentication_challenge' not in session:
        return jsonify({"error": "Missing challenge"}), 400
        
    challenge = session.pop('authentication_challenge')
    
    rp_id, rp_name, origin = get_webauthn_config()
    
    try:
        # Find credential
        cred_id_bytes = base64url_to_bytes(request.json['id'])
        db_cred = WebAuthnCredential.query.filter_by(credential_id=cred_id_bytes).first()
        if not db_cred:
            return jsonify({"error": "Credential not found"}), 404
            
        authentication_verification = verify_authentication_response(
            credential=request.json,
            expected_challenge=challenge,
            expected_origin=origin,
            expected_rp_id=rp_id,
            credential_public_key=db_cred.public_key,
            credential_current_sign_count=db_cred.sign_count,
        )
        
        # Update sign count
        db_cred.sign_count = authentication_verification.new_sign_count
        db.session.commit()
        
        # Log user in
        user = User.query.get(db_cred.user_id)
        session['user_id'] = user.id
        
        return jsonify({"message": "Login successful", "user": user.username}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@webauthn_bp.route('/api/webauthn/credentials', methods=['GET'])
def list_credentials():
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    credentials = WebAuthnCredential.query.filter_by(user_id=session['user_id']).all()
    return jsonify([c.to_dict() for c in credentials])

@webauthn_bp.route('/api/webauthn/credentials/<int:id>', methods=['DELETE'])
def delete_credential(id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    cred = WebAuthnCredential.query.get(id)
    if not cred or cred.user_id != session['user_id']:
        return jsonify({"error": "Credential not found"}), 404
    
    db.session.delete(cred)
    db.session.commit()
    return jsonify({"message": "Credential deleted"}), 200
