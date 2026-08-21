"""User dashboard and evaluation routes."""
from flask import Blueprint, render_template, session, redirect, url_for
from services import dashboard_service
from recommendation.evaluation import evaluate

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/evaluation')
def evaluation_page():
    try:
        metrics = evaluate()
    except Exception as e:
        metrics = {'error': f"{type(e).__name__}: {e}"}
    return render_template('evaluation.html', metrics=metrics)


@dashboard_bp.route('/dashboard')
def dashboard():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('auth.login'))

    context = dashboard_service.get_dashboard_context(user_id)
    return render_template('dashboard.html', **context)
