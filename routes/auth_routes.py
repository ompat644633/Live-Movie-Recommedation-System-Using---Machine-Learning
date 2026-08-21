"""Authentication routes: login, register, logout."""
import re

from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from models import user as user_model
from services import auth_service

auth_bp = Blueprint('auth', __name__)

_EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = auth_service.authenticate(request.form.get('username'), request.form.get('password'))
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('main.index'))
        return render_template('login.html', error="Invalid username or password.")
    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        email = (request.form.get('email') or '').strip()
        password = request.form.get('password') or ''
        confirm = request.form.get('confirm_password') or ''

        if not username or not email or not password:
            return render_template('register.html', error="Please fill in all fields.")
        if not _EMAIL_RE.match(email):
            return render_template('register.html', error="Please enter a valid email address.")
        if len(username) < 3:
            return render_template('register.html', error="Username must be at least 3 characters.")
        if len(password) < 6:
            return render_template('register.html', error="Password must be at least 6 characters.")
        if password != confirm:
            return render_template('register.html', error="Passwords do not match.")
        if user_model.get_user_by_username(username):
            return render_template('register.html', error="Username is already registered.")
        if user_model.get_user_by_email(email):
            return render_template('register.html', error="Email is already registered.")

        success, error = auth_service.register_user(username, email, password)
        if not success:
            return render_template('register.html', error=error or "Could not create the account.")

        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/register/check-username')
def register_check_username():
    """AJAX helper so the form can flag a taken username before submitting."""
    username = (request.args.get('username') or '').strip()
    if not username:
        return jsonify({'available': False})
    return jsonify({'available': user_model.get_user_by_username(username) is None})


@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main.index'))
