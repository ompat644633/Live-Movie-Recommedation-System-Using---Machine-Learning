/**
 * AI LIVE MOVIE RECOMMENDATION SYSTEM - CLIENT JAVASCRIPT
 */

document.addEventListener('DOMContentLoaded', () => {
    initThemeToggle();
    initLiveSearch();
    initStarRatings();
    initUserActions();
    initFilters();
    initHeroCarousel();
    initScrollRows();
    initRecentlyViewed();
    initRecentlyViewedTracking();
    initRegisterForm();
});

/**
 * Live Auto-complete Search Bar & Navigation
 */
function initLiveSearch() {
    const searchInput = document.getElementById('movieSearchInput');
    const dropdown = document.getElementById('searchResultsDropdown');

    if (!searchInput || !dropdown) return;

    let debounceTimer;

    searchInput.addEventListener('input', (e) => {
        const query = e.target.value.trim();
        clearTimeout(debounceTimer);

        if (query.length < 2) {
            dropdown.classList.remove('active');
            dropdown.innerHTML = '';
            return;
        }

        debounceTimer = setTimeout(() => {
            fetch(`/api/search?q=${encodeURIComponent(query)}`)
                .then(res => res.json())
                .then(data => {
                    const hasPeople = data.people && data.people.length > 0;
                    const hasMovies = data.results && data.results.length > 0;
                    if (hasPeople || hasMovies) {
                        renderDropdown(data, query);
                    } else {
                        dropdown.innerHTML = `
                            <div class="dropdown-item">
                                <p>No exact match. Press <strong>Enter</strong> to search for "${query}".</p>
                            </div>
                        `;
                        dropdown.classList.add('active');
                    }
                })
                .catch(err => console.error('Search fetch error:', err));
        }, 250);
    });

    searchInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            const query = searchInput.value.trim();
            if (query) {
                window.location.href = `/search?q=${encodeURIComponent(query)}`;
            }
        }
    });

    document.addEventListener('click', (e) => {
        if (!searchInput.contains(e.target) && !dropdown.contains(e.target)) {
            dropdown.classList.remove('active');
        }
    });

    function renderDropdown(data, currentQuery) {
        const people = data.people || [];
        const movies = data.results || [];

        let html = '';

        if (people.length > 0) {
            html += `
                <div class="dropdown-group-label"><i class="fa-solid fa-user-group"></i> People</div>
            `;
            html += people.map(person => `
                <a href="/person/${encodeURIComponent(person.name)}" class="dropdown-item">
                    <span class="dropdown-person-avatar">${escapeHtml(person.name.charAt(0).toUpperCase())}</span>
                    <div class="dropdown-info">
                        <h4>${escapeHtml(person.name)}</h4>
                        <p><i class="fa-solid fa-id-badge"></i> ${escapeHtml(person.role_label)} · ${person.movie_count} movie${person.movie_count === 1 ? '' : 's'}</p>
                    </div>
                </a>
            `).join('');
        }

        if (movies.length > 0) {
            html += `<div class="dropdown-group-label"><i class="fa-solid fa-clapperboard"></i> Movies</div>`;
            html += movies.map(movie => `
                <a href="/movie/${movie.id}" class="dropdown-item">
                    <img src="${movie.poster_url}" alt="${movie.title}" referrerpolicy="no-referrer" onerror="this.src='https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=300'">
                    <div class="dropdown-info">
                        <h4>${movie.title} (${movie.release_year || '2024'})</h4>
                        <p>⭐ IMDb ${movie.imdb_rating || '8.5'} | 🍅 RT ${movie.rt_tomatometer || '88'}% | ${movie.genres || ''}</p>
                    </div>
                </a>
            `).join('');
        }

        html += `
            <a href="/search?q=${encodeURIComponent(currentQuery)}" class="dropdown-item" style="background: rgba(102, 252, 241, 0.1); justify-content: center; font-weight: 700; color: var(--accent-cyan);">
                <i class="fa-solid fa-sparkles"></i> View All Search Results for "${currentQuery}" ↗
            </a>
        `;

        dropdown.innerHTML = html;
        dropdown.classList.add('active');
    }

    function escapeHtml(str) {
        return String(str == null ? '' : str)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    }
}

/**
 * Star Rating Control (1 to 5 Stars)
 */
function initStarRatings() {
    const starContainer = document.getElementById('starRatingContainer');
    if (!starContainer) return;

    const movieId = starContainer.dataset.movieId;
    const stars = starContainer.querySelectorAll('.star');

    stars.forEach(star => {
        star.addEventListener('click', () => {
            const ratingVal = parseInt(star.dataset.value);
            
            fetch('/api/ratings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ movie_id: movieId, rating: ratingVal })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    updateStarUI(ratingVal);
                    showToast('Rating saved successfully!');
                } else if (data.message === 'Login required') {
                    window.location.href = '/login';
                }
            })
            .catch(err => console.error('Rating error:', err));
        });

        star.addEventListener('mouseover', () => {
            const val = parseInt(star.dataset.value);
            highlightStars(val);
        });

        star.addEventListener('mouseleave', () => {
            const activeVal = parseInt(starContainer.dataset.userRating || 0);
            highlightStars(activeVal);
        });
    });

    function highlightStars(count) {
        stars.forEach(s => {
            const v = parseInt(s.dataset.value);
            if (v <= count) {
                s.classList.add('active');
            } else {
                s.classList.remove('active');
            }
        });
    }

    function updateStarUI(val) {
        starContainer.dataset.userRating = val;
        highlightStars(val);
    }
}

/**
 * Watchlist & Favorite AJAX Actions
 */
function initUserActions() {
    const favBtn = document.getElementById('toggleFavoriteBtn');
    const watchlistBtn = document.getElementById('toggleWatchlistBtn');

    if (favBtn) {
        favBtn.addEventListener('click', () => {
            const movieId = favBtn.dataset.movieId;
            fetch('/api/favorites', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ movie_id: movieId })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    favBtn.classList.toggle('active');
                    favBtn.innerHTML = data.is_favorite ? '❤️ In Favorites' : '🤍 Add to Favorites';
                    showToast(data.is_favorite ? 'Added to Favorites!' : 'Removed from Favorites.');
                } else if (data.message === 'Login required') {
                    window.location.href = '/login';
                }
            });
        });
    }

    if (watchlistBtn) {
        watchlistBtn.addEventListener('click', () => {
            const movieId = watchlistBtn.dataset.movieId;
            fetch('/api/watchlist', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ movie_id: movieId, status: 'Plan to Watch' })
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    watchlistBtn.classList.toggle('active');
                    watchlistBtn.innerHTML = data.in_watchlist ? '✓ In Watchlist' : '+ Add to Watchlist';
                    showToast(data.in_watchlist ? 'Added to Watchlist!' : 'Removed from Watchlist.');
                } else if (data.message === 'Login required') {
                    window.location.href = '/login';
                }
            });
        });
    }
}

/**
 * Recommendation Filter Pills on Homepage
 * Groups: genre, rating, awards, year, language, style (anime)
 */
function initFilters() {
    const groups = document.querySelectorAll('.filter-pills');
    const cards = document.querySelectorAll('.movie-grid .movie-card');
    const summary = document.getElementById('filterSummary');
    const empty = document.getElementById('filterEmpty');
    const clearBtn = document.getElementById('clearFilters');

    if (!groups.length || !cards.length) return;

    function yearMatch(card, range) {
        const y = parseInt(card.dataset.year, 10) || 0;
        if (range === '2020') return y >= 2020;
        if (range === '2010s') return y >= 2010 && y <= 2019;
        if (range === '2000s') return y >= 2000 && y <= 2009;
        if (range === '1990s') return y >= 1990 && y <= 1999;
        if (range === 'older') return y > 0 && y < 1990;
        return true;
    }

    function matches(card, value, group) {
        if (value === 'all') return true;
        switch (group) {
            case 'genre':
                return (card.dataset.genres || '').toLowerCase().includes(value.toLowerCase());
            case 'rating':
                return parseFloat(card.dataset.imdb || 0) >= parseFloat(value);
            case 'awards':
                return value === 'oscar' ? card.dataset.oscar === '1' : false;
            case 'year':
                return yearMatch(card, value);
            case 'language':
                return (card.dataset.language || '').toLowerCase().includes(value.toLowerCase());
            case 'style':
                return value === 'anime' ? card.dataset.anime === '1' : false;
            default:
                return true;
        }
    }

    function applyFilters() {
        let visible = 0;
        const active = {};
        groups.forEach(g => {
            const pill = g.querySelector('.pill.active');
            active[g.dataset.filterGroup] = pill ? pill.dataset.value : 'all';
        });

        cards.forEach(card => {
            let show = true;
            for (const group in active) {
                if (!matches(card, active[group], group)) {
                    show = false;
                    break;
                }
            }
            card.style.display = show ? 'flex' : 'none';
            if (show) visible++;
        });

        if (summary) summary.textContent = `Showing ${visible} of ${cards.length} movies`;
        if (empty) empty.style.display = visible ? 'none' : 'flex';
    }

    groups.forEach(g => {
        g.querySelectorAll('.pill').forEach(pill => {
            pill.addEventListener('click', () => {
                g.querySelectorAll('.pill').forEach(p => p.classList.remove('active'));
                pill.classList.add('active');
                applyFilters();
            });
        });
    });

    if (clearBtn) {
        clearBtn.addEventListener('click', () => {
            groups.forEach(g => {
                g.querySelectorAll('.pill').forEach(p => p.classList.toggle('active', p.dataset.value === 'all'));
            });
            applyFilters();
        });
    }
}

/**
 * Hero Carousel (Featured Live Recommendations) with arrows + swipe
 */
function initHeroCarousel() {
    const carousel = document.getElementById('heroCarousel');
    if (!carousel) return;

    const slides = carousel.querySelectorAll('.hero-slide');
    const dots = carousel.querySelectorAll('.hero-dot');
    if (!slides.length) return;

    let current = 0;

    function show(index) {
        current = (index + slides.length) % slides.length;
        slides.forEach((s, i) => s.classList.toggle('active', i === current));
        dots.forEach((d, i) => d.classList.toggle('active', i === current));
    }

    const prevBtn = carousel.querySelector('.hero-arrow-prev');
    const nextBtn = carousel.querySelector('.hero-arrow-next');
    if (prevBtn) prevBtn.addEventListener('click', () => show(current - 1));
    if (nextBtn) nextBtn.addEventListener('click', () => show(current + 1));

    dots.forEach((dot, i) => dot.addEventListener('click', () => show(i)));

    // Keyboard navigation
    carousel.setAttribute('tabindex', '0');
    carousel.addEventListener('keydown', (e) => {
        if (e.key === 'ArrowLeft') { show(current - 1); e.preventDefault(); }
        if (e.key === 'ArrowRight') { show(current + 1); e.preventDefault(); }
    });

    // Touch swipe
    let startX = null;
    carousel.addEventListener('touchstart', (e) => {
        startX = e.touches[0].clientX;
    }, { passive: true });

    carousel.addEventListener('touchend', (e) => {
        if (startX === null) return;
        const deltaX = e.changedTouches[0].clientX - startX;
        if (Math.abs(deltaX) > 50) {
            show(current + (deltaX < 0 ? 1 : -1));
        }
        startX = null;
    }, { passive: true });

    // Mouse drag swipe
    let mouseDown = false;
    let mouseStartX = null;
    carousel.addEventListener('mousedown', (e) => {
        mouseDown = true;
        mouseStartX = e.clientX;
    });
    window.addEventListener('mouseup', (e) => {
        if (!mouseDown || mouseStartX === null) return;
        const deltaX = e.clientX - mouseStartX;
        if (Math.abs(deltaX) > 50) {
            show(current + (deltaX < 0 ? 1 : -1));
        }
        mouseDown = false;
        mouseStartX = null;
    });
}

/**
 * Horizontal scroll rows (Top Rated, Recent, etc.) with arrow buttons
 */
function initScrollRows() {
    document.querySelectorAll('[data-scroll]').forEach(scrollEl => {
        const section = scrollEl.closest('.section-row');
        if (!section) return;
        const prevBtn = section.querySelector('.scroll-btn-prev');
        const nextBtn = section.querySelector('.scroll-btn-next');

        if (prevBtn) {
            prevBtn.addEventListener('click', () => {
                scrollEl.scrollBy({ left: -600, behavior: 'smooth' });
            });
        }
        if (nextBtn) {
            nextBtn.addEventListener('click', () => {
                scrollEl.scrollBy({ left: 600, behavior: 'smooth' });
            });
        }
    });
}

function escapeHtml(str) {
    return String(str).replace(/[&<>"']/g, (c) => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[c]));
}

function escapeAttr(str) {
    return String(str).replace(/"/g, '&quot;');
}

/**
 * Dark / Light Theme Toggle
 */
function initThemeToggle() {
    const btn = document.getElementById('themeToggle');
    if (!btn) return;

    const icon = btn.querySelector('i');

    function applyIcon(theme) {
        icon.className = theme === 'light' ? 'fa-solid fa-moon' : 'fa-solid fa-sun';
    }

    applyIcon(document.documentElement.getAttribute('data-theme') || 'dark');

    btn.addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark';
        const next = current === 'light' ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem('cineai-theme', next);
        applyIcon(next);
    });
}

/**
 * Register form (single-step): client-side validation, live username check
 * and confirm-password matching before submitting.
 */
function initRegisterForm() {
    const form = document.getElementById('registerForm');
    if (!form) return;

    const usernameInput = document.getElementById('regUsername');
    const passwordInput = document.getElementById('regPassword');
    const confirmInput = document.getElementById('regConfirmPassword');
    const submitBtn = document.getElementById('registerSubmitBtn');
    const clientError = document.getElementById('registerClientError');
    const usernameHint = document.getElementById('usernameHint');

    function setClientError(msg) {
        clientError.textContent = msg || '';
        clientError.style.display = msg ? 'block' : 'none';
    }

    if (usernameInput && usernameHint) {
        let checkTimer;
        usernameInput.addEventListener('input', () => {
            clearTimeout(checkTimer);
            const value = usernameInput.value.trim();
            if (value.length < 3) {
                usernameHint.textContent = '';
                usernameHint.className = 'form-hint';
                return;
            }
            checkTimer = setTimeout(() => {
                fetch(`/register/check-username?username=${encodeURIComponent(value)}`)
                    .then(res => res.json())
                    .then(data => {
                        usernameHint.textContent = data.available ? 'Username is available' : 'Username is already taken';
                        usernameHint.className = data.available ? 'form-hint form-hint-ok' : 'form-hint form-hint-error';
                    })
                    .catch(() => {});
            }, 400);
        });
    }

    form.addEventListener('submit', (e) => {
        const username = (usernameInput ? usernameInput.value : '').trim();
        const email = (form.querySelector('[name="email"]') ? form.querySelector('[name="email"]').value : '').trim();
        const password = passwordInput ? passwordInput.value : '';
        const confirm = confirmInput ? confirmInput.value : '';

        if (!username || !email || !password || !confirm) {
            e.preventDefault();
            setClientError('Please fill in all fields.');
            return;
        }
        if (username.length < 3) {
            e.preventDefault();
            setClientError('Username must be at least 3 characters.');
            return;
        }
        if (password.length < 6) {
            e.preventDefault();
            setClientError('Password must be at least 6 characters.');
            return;
        }
        if (password !== confirm) {
            e.preventDefault();
            setClientError('Passwords do not match.');
            return;
        }
        setClientError('');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = `<span class="spinner-ring"></span> Creating Account...`;
        }
    });
}

/**
 * Recently Viewed Movies (client-side history via localStorage)
 * Recorded on every movie detail page; rendered on the homepage for visitors.
 */
const RECENT_KEY = 'cineai-recent';
const RECENT_MAX = 12;

function initRecentlyViewedTracking() {
    const el = document.getElementById('recentMovieJson');
    if (!el) return;
    try {
        const movie = JSON.parse(el.textContent);
        if (movie && movie.id) trackRecentMovie(movie);
    } catch (e) {
        console.error('Recently viewed tracking error:', e);
    }
}

function trackRecentMovie(movie) {
    let list = [];
    try {
        list = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]');
    } catch (e) {
        list = [];
    }
    list = list.filter(m => m && String(m.id) !== String(movie.id));
    list.unshift(movie);
    if (list.length > RECENT_MAX) list = list.slice(0, RECENT_MAX);
    try {
        localStorage.setItem(RECENT_KEY, JSON.stringify(list));
    } catch (e) {
        // storage full / unavailable — ignore
    }
}

function initRecentlyViewed() {
    const section = document.getElementById('recentlyViewedSection');
    if (!section) return;
    const scrollEl = section.querySelector('[data-recent-scroll]');
    if (!scrollEl) return;

    // Server already rendered history for logged-in users
    if (scrollEl.querySelector('.movie-card')) return;

    let list = [];
    try {
        list = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]');
    } catch (e) {
        list = [];
    }
    if (!list.length) return;

    list.forEach(movie => {
        scrollEl.insertBefore(recentMovieCardHtml(movie), scrollEl.querySelector('.scroll-fade-left'));
    });
    section.style.display = '';
}

function recentMovieCardHtml(movie) {
    const title = escapeHtml(movie.title || '');
    const year = movie.release_year || '';
    const imdb = movie.imdb_rating || '8.5';
    const rt = movie.rt_tomatometer || '88';
    const genres = escapeHtml(movie.genres || '');
    const franchise = movie.franchise
        ? `<span class="franchise-tag">${escapeHtml(movie.franchise)}</span>` : '';
    const boxOffice = movie.box_office_worldwide || '$500M+';
    const poster = movie.poster_url || 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600';
    return `
        <div class="movie-card" data-genres="${escapeAttr(genres)}">
            <div class="card-poster">
                <img src="${escapeAttr(poster)}" alt="${title}" referrerpolicy="no-referrer" loading="lazy"
                     onerror="this.src='https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600'">
                <div class="card-ratings-badge">
                    <span class="rating-chip chip-imdb">⭐ ${escapeHtml(imdb)}</span>
                    <span class="rating-chip chip-rt">🍅 ${escapeHtml(rt)}%</span>
                </div>
                <div class="card-overlay">
                    <a href="/movie/${movie.id}" class="btn btn-primary"><i class="fa-solid fa-eye"></i> View Details</a>
                </div>
            </div>
            <div class="card-info">
                <h3 class="card-title">${title}</h3>
                <div class="card-meta">
                    <span>${year}</span>
                    ${franchise}
                    <span><i class="fa-solid fa-sack-dollar" style="color: var(--boxoffice-green);"></i> ${escapeHtml(boxOffice)}</span>
                </div>
                <div class="card-genres">${genres}</div>
            </div>
        </div>
    `;
}

function showToast(message) {
    let toast = document.getElementById('toastNotification');
    if (!toast) {
        toast = document.createElement('div');
        toast.id = 'toastNotification';
        toast.style.cssText = `
            position: fixed;
            bottom: 30px;
            right: 30px;
            background: #66fcf1;
            color: #000;
            padding: 0.8rem 1.5rem;
            border-radius: 25px;
            font-weight: 700;
            box-shadow: 0 5px 20px rgba(0,0,0,0.5);
            z-index: 2000;
            transition: all 0.3s ease;
        `;
        document.body.appendChild(toast);
    }
    toast.innerText = message;
    toast.style.opacity = '1';
    setTimeout(() => {
        toast.style.opacity = '0';
    }, 2500);
}
