from flask import Flask
from flask_cors import CORS
from routes.user_routes import user_bp
from routes.admin_routes import admin_bp
from services.auth_service import register_user, login_user
from config import Config # Import Config
from models import db # Import db from models
import pymysql

def ensure_database_exists():
    """Ensures the database exists before Flask starts."""
    uri = Config.SQLALCHEMY_DATABASE_URI
    # Example URI: mysql+pymysql://root:@localhost/hotel_review_analysis
    if uri.startswith('mysql'):
        try:
            # Extract connection details
            parts = uri.split('/')
            db_name = parts[-1]
            # Handle query params if any
            db_name = db_name.split('?')[0]
            
            conn_parts = parts[2].split('@')
            user_pass = conn_parts[0].split(':')
            user = user_pass[0]
            password = user_pass[1] if len(user_pass) > 1 else ""
            
            host_port = conn_parts[1].split(':')
            host = host_port[0]
            port = int(host_port[1]) if len(host_port) > 1 else 3306
            
            connection = pymysql.connect(host=host, port=port, user=user, password=password)
            with connection.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
            connection.close()
            print(f"Database '{db_name}' ensured.")
        except Exception as e:
            print(f"Warning: Could not ensure database existence: {e}")

def create_app():
    """Creates and configures a Flask application instance."""
    ensure_database_exists()
    app = Flask(__name__)
    app.config.from_object(Config) # Load configuration
    
    # Initialize SQLAlchemy
    db.init_app(app)

    # Enable CORS for all routes
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # --- Register Blueprints ---
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)

    # --- Register Auth Routes ---
    # These are kept in the main app as they are central to authentication.
    @app.route('/api/register', methods=['POST'])
    def register():
        return register_user()

    @app.route('/api/login', methods=['POST'])
    def login():
        return login_user()

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all() # Create database tables for our models
    # Note: In a production environment, use a proper WSGI server like Gunicorn or uWSGI
    app.run(debug=True, host='0.0.0.0', port=5000)
