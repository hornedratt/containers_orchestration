import os
import random
from datetime import date

import psycopg
from psycopg.rows import dict_row
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024


def connect():
    return psycopg.connect(host=os.environ['DB_HOST'], port=os.environ['DB_PORT'],
                           dbname=os.environ['DB_NAME'], user=os.environ['DB_USER'],
                           password=os.environ['DB_PASSWORD'], connect_timeout=3,
                           row_factory=dict_row)


def catalog():
    with connect() as conn:
        return conn.execute('SELECT title, year, genre FROM public.movies ORDER BY id').fetchall()


def page(movies, *, genre='', pick=None, error='', status=200):
    return render_template('index.html', catalog=movies, genres=sorted({m['genre'] for m in movies}),
                           genre=genre, pick=pick, error=error, current_year=date.today().year), status


@app.errorhandler(psycopg.Error)
def database_error(error):
    app.logger.warning('Database error: %s', type(error).__name__)
    return 'База данных недоступна', 503


@app.get('/health')
def health():
    with connect() as conn:
        conn.execute('SELECT id FROM public.movies LIMIT 1').fetchall()
    return {'status': 'ok', 'database': 'ready'}


@app.get('/')
def index():
    return page(catalog(), genre=request.args.get('genre', ''))


@app.get('/draw')
def draw():
    movies = catalog()
    genre = request.args.get('genre', '')
    pool = [m for m in movies if not genre or m['genre'] == genre]
    if not pool:
        return page(movies, error='В этом жанре пока нет фильмов. Выберите другой жанр или добавьте фильм.')
    previous = request.args.get('previous')
    remaining = [m for m in pool if f"{m['year']}:{m['title']}" != previous]
    if remaining:
        pool = remaining
    return page(movies, genre=genre, pick=random.choice(pool))


@app.post('/movies')
def add_movie():
    title = request.form.get('title', '').strip()
    genre = request.form.get('genre', '').strip()
    year = request.form.get('year', type=int)
    movies = catalog()
    if not (0 < len(title) <= 160 and 0 < len(genre) <= 60 and year is not None and 1888 <= year <= date.today().year and '\x00' not in title + genre):
        return page(movies, error='Введите название, жанр и год выхода фильма.', status=400)
    genre = next ( (m['genre'] for m in movies if m['genre'].casefold() == genre.casefold()), genre)
    try:
        with connect() as conn:
            conn.execute('INSERT INTO public.movies (title, year, genre) VALUES (%s, %s, %s)', (title, year, genre))
    except psycopg.errors.UniqueViolation:
        return page(catalog(), error='Фильм с таким названием и годом уже есть в каталоге.', status=409)
    return redirect(url_for('index', genre=genre, added=1), code=303)


if __name__ == '__main__':
    from waitress import serve
    serve(app, host=os.environ.get('MOVIE_HOST', '127.0.0.1'), port=int(os.environ.get('PORT', '8000')))
