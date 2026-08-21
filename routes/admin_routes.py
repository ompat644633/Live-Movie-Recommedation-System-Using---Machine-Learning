"""Admin panel routes."""
from flask import Blueprint, render_template, session, redirect, url_for
from services import admin_service

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/admin')
def admin():
    if session.get('role') != 'admin':
        return redirect(url_for('main.index'))

    stats, users, movies = admin_service.get_admin_context()
    return render_template('admin.html', stats=stats, users=users, movies=movies)
