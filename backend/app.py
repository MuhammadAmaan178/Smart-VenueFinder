"""
VenueBook Backend Application

Main entry point for the Flask application.
Registers all route blueprints and configures the application.
"""

from flask import Flask, jsonify, g
from flask_cors import CORS

from extensions import socketio
from config import Config
from routes.auth import auth_bp
from routes.venues import venues_bp
from routes.bookings import bookings_bp
from routes.users import users_bp
from routes.notifications import notifications_bp
from routes.owner import owner_bp
from routes.admin import admin_bp
from routes.ai_routes import ai_bp
from socket_handlers import register_socket_handlers

from supabase_manager import SupabaseManager  # Correct import


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)

    # Custom JSON Encoder for Decimal and DateTime
    from flask.json.provider import DefaultJSONProvider
    from datetime import datetime, date
    from decimal import Decimal

    class CustomJSONProvider(DefaultJSONProvider):
        def default(self, obj):
            if isinstance(obj, Decimal):
                return float(obj)
            if isinstance(obj, (datetime, date)):
                return obj.isoformat()
            return super().default(obj)

    app.json = CustomJSONProvider(app)

    # Load configuration
    app.config.from_object(Config)
    
    print(f"[DEBUG] DATABASE_URL loaded: {'Yes' if app.config.get('DATABASE_URL') else 'No'}")

    # Initialize CORS
    CORS(app, origins=Config.CORS_ORIGINS)

    # Initialize SocketIO with threading (more stable in PaaS environments like Hugging Face)
    socketio.init_app(
        app, cors_allowed_origins=Config.CORS_ORIGINS, async_mode="threading"
    )

    # Configure Cloudinary
    from utils.image_utils import configure_cloudinary

    configure_cloudinary(app)

    # Initialize SupabaseManager
    app.supabase_manager = SupabaseManager()
    if app.supabase_manager.initialize():
        print("[OK] Supabase connected successfully!")
    else:
        print(
            "[ERROR] Failed to connect to Supabase. Check your SUPABASE_URL and SUPABASE_KEY."
        )

    # Optional: attach to `g` for request-level access
    @app.before_request
    def attach_supabase_to_g():
        g.supabase = app.supabase_manager.get_client()

    # Root route for health check
    @app.route("/")
    def index():
        return jsonify({
            "status": "success",
            "message": "VenueBook API is running",
            "service": "backend"
        })

    # Debug route to inspect configuration (Safe version)
    @app.route("/api/debug-config")
    def debug_config():
        supabase_url = app.config.get('SUPABASE_URL', '')
        # Mask config for safety
        masked_url = supabase_url[:8] + "..." + supabase_url[-5:] if supabase_url else "None"
        import urllib.parse
        parsed = urllib.parse.urlparse(supabase_url) if supabase_url else None
        
        return jsonify({
            "DATABASE_URL_SET": bool(app.config.get('DATABASE_URL')),
            "SUPABASE_URL_SET": bool(supabase_url),
            "SUPABASE_URL_MASKED": masked_url,
            "PARSED_HOSTNAME": parsed.hostname if parsed else "None",
            "PROJECT_REF": parsed.hostname.split('.')[0] if parsed and parsed.hostname else "None",
            "ENV_KEYS": list(os.environ.keys())
        })

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(venues_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(owner_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(ai_bp, url_prefix="/api/chat")

    # Register socket handlers
    register_socket_handlers(socketio)

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "Internal server error"}), 500

    return app, socketio


# Create the application instance
app, socketio = create_app()


if __name__ == "__main__":
    # Use socketio.run instead of app.run
    socketio.run(app, debug=True, host="0.0.0.0", port=5000, allow_unsafe_werkzeug=True)
