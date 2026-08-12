import os
from flask import Flask

from config import Config
from extensions import mongo, login_manager


def create_app(config_class=Config):
    app = Flask(__name__)

    app.config.from_object(config_class)

    # Create upload folder
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Initialize MongoDB
    mongo.init_app(app)

    # Initialize Login Manager
    login_manager.init_app(app)

    # Register blueprints
    from customer_routes import customer_bp
    from carpenter_routes import carpenter_bp

    app.register_blueprint(customer_bp)
    app.register_blueprint(carpenter_bp)

    # Seed default categories
    with app.app_context():
        try:
            _seed_default_categories()
        except Exception as e:
            app.logger.warning(f"Could not seed default categories on startup: {e}")

    return app


def _seed_default_categories():
    categories = mongo.db.categories

    defaults = [
        {
            "name": "Door Design",
            "slug": "door-design",
            "description": "Custom entry, interior, and cabinet doors."
        },
        {
            "name": "Window Design",
            "slug": "window-design",
            "description": "Wooden window frames and detailing."
        },
        {
            "name": "Interior Design",
            "slug": "interior-design",
            "description": "Wardrobes, shelving, ceilings, and furnishing."
        },
        {
            "name": "Others",
            "slug": "others",
            "description": "Everything else -- furniture, custom pieces, and more."
        }
    ]

    for category in defaults:

        existing = categories.find_one(
            {"slug": category["slug"]}
        )

        if not existing:
            categories.insert_one(category)


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)