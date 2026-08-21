"""Main web routes: homepage, movie detail, search."""
from flask import Blueprint, render_template, request, redirect, url_for, session
from services import movie_service, streaming_service

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    context = movie_service.get_homepage_context(session)
    return render_template('index.html', **context)


@main_bp.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    context = movie_service.get_movie_detail_context(movie_id, session.get('user_id'))
    if context is None:
        return redirect(url_for('main.index'))
    context['streaming'] = streaming_service.get_streaming(
        movie_id,
        context['movie'].get('title'),
        context['movie'].get('release_year'),
    )
    return render_template('movie_detail.html', **context)


@main_bp.route('/search')
@main_bp.route('/movie_detail')
def search():
    query = request.args.get('q', '').strip() or request.args.get('search', '').strip()
    if not query:
        return redirect(url_for('main.index'))

    try:
        context = movie_service.resolve_search(query, session.get('user_id'))
    except Exception as e:
        # Never let an online-fetch failure surface as a 500; show an empty page.
        print(f'[search] resolve failed for {query!r}: {e}')
        context = {
            'db_results': [],
            'people': [],
            'matched_movie': None,
            'related_movies': [],
        }
    if context.get('person_found'):
        return redirect(url_for('main.person_detail', name=query, fetched=1))
    context['query'] = query
    return render_template('search_results.html', **context)

@main_bp.route('/person/<path:name>')
def person_detail(name):
    """Show every movie a director / actor / writer appears in."""
    context = movie_service.get_person_context(name)
    if context is None:
        return redirect(url_for('main.search', q=name))
    if request.args.get('fetched') == '1':
        # The person was added online by the search request we just came from.
        context['fetched_online'] = True
        if not context.get('person_photo'):
            from services.person_fetcher import fetch_person_profile
            profile = fetch_person_profile(name)
            if profile and profile.get('photo_url'):
                context['person_photo'] = profile['photo_url']
    return render_template('person.html', **context)
