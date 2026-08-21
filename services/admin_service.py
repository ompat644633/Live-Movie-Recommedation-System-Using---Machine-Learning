"""Admin panel business logic."""
from models import admin as admin_model


def get_admin_context():
    return admin_model.get_admin_context()
