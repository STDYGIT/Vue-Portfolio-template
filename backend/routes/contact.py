import os
import resend
from flask import Blueprint, request, jsonify

contact_bp = Blueprint('contact', __name__)

@contact_bp.route('/api/contact', methods=['POST'])
def send_contact_email():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    message = data.get('message')

    if not name or not email or not message:
        return jsonify({"error": "Missing required fields"}), 400

    resend.api_key = os.environ.get('RESEND_API_KEY')
    contact_email = os.environ.get('CONTACT_EMAIL', 'test@example.com')

    html_template = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 30px; border: 1px solid #e5e7eb; border-radius: 12px; background-color: #ffffff; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
        <h2 style="color: #111827; border-bottom: 2px solid #f3f4f6; padding-bottom: 15px; margin-top: 0; font-weight: 600;">🚀 New Portfolio Connection</h2>
        
        <div style="margin: 25px 0;">
            <p style="margin: 8px 0; font-size: 15px;"><strong style="color: #6b7280; width: 60px; display: inline-block;">Name:</strong> <span style="color: #111827; font-weight: 500;">{name}</span></p>
            <p style="margin: 8px 0; font-size: 15px;"><strong style="color: #6b7280; width: 60px; display: inline-block;">Email:</strong> <a href="mailto:{email}" style="color: #3b82f6; text-decoration: none; font-weight: 500;">{email}</a></p>
        </div>
        
        <div style="background-color: #f9fafb; padding: 20px; border-radius: 8px; border-left: 4px solid #111827; margin-top: 25px;">
            <h4 style="margin-top: 0; color: #4b5563; font-size: 13px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 10px;">Message</h4>
            <p style="margin: 0; color: #1f2937; line-height: 1.6; white-space: pre-wrap; font-size: 15px;">{message}</p>
        </div>
        
        <div style="margin-top: 35px; padding-top: 20px; border-top: 1px solid #f3f4f6; font-size: 12px; color: #9ca3af; text-align: center;">
            Sent securely via your developer portfolio &bull; dev-gera.tech
        </div>
    </div>
    """

    try:
        r = resend.Emails.send({
            "from": "Portfolio Contact <contact@dev-gera.tech>",
            "to": contact_email,
            "subject": f"New connection from {name}",
            "html": html_template
        })
        return jsonify({"success": True, "id": r.get('id')}), 200
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Resend error: {str(e)}")
        return jsonify({"error": str(e)}), 500
