"""XDA Developers mock site - Flask application."""
import os
from flask import Flask, render_template, request, jsonify, redirect, url_for
from models import db, Article, Author, Category, Tag, Comment, Deal

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(
        os.path.dirname(os.path.abspath(__file__)), 'instance', 'xda.db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'xda-mock-dev-key'

    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance'), exist_ok=True)
    db.init_app(app)

    with app.app_context():
        db.create_all()
        if Article.query.count() == 0:
            from seed_data import seed_database
            seed_database(db)

    # --- Page Routes ---

    @app.route('/')
    def index():
        featured = Article.query.filter_by(is_featured=True).order_by(Article.published_date.desc()).first()
        latest = Article.query.order_by(Article.published_date.desc()).limit(12).all()
        trending = Article.query.order_by(Article.view_count.desc()).limit(6).all()
        categories = Category.query.all()
        return render_template('index.html', featured=featured, latest=latest,
                               trending=trending, categories=categories)

    @app.route('/article/<slug>')
    def article_detail(slug):
        article = Article.query.filter_by(slug=slug).first_or_404()
        article.view_count += 1
        db.session.commit()
        related = Article.query.filter(
            Article.category == article.category, Article.id != article.id
        ).order_by(Article.published_date.desc()).limit(4).all()
        comments = Comment.query.filter_by(article_id=article.id).order_by(Comment.created_at.desc()).all()
        categories = Category.query.all()
        return render_template('article.html', article=article, related=related,
                               comments=comments, categories=categories)

    @app.route('/category/<slug>')
    def category_page(slug):
        cat = Category.query.filter_by(slug=slug).first_or_404()
        page = request.args.get('page', 1, type=int)
        sort = request.args.get('sort', 'date')
        q = Article.query.filter_by(category_id=cat.id)
        if sort == 'views':
            q = q.order_by(Article.view_count.desc())
        elif sort == 'trending':
            q = q.order_by(Article.view_count.desc(), Article.published_date.desc())
        else:
            q = q.order_by(Article.published_date.desc())
        pagination = q.paginate(page=page, per_page=12, error_out=False)
        categories = Category.query.all()
        return render_template('category.html', category=cat, articles=pagination.items,
                               pagination=pagination, sort=sort, categories=categories)

    @app.route('/author/<slug>')
    def author_page(slug):
        author = Author.query.filter_by(slug=slug).first_or_404()
        page = request.args.get('page', 1, type=int)
        pagination = Article.query.filter_by(author_id=author.id).order_by(
            Article.published_date.desc()
        ).paginate(page=page, per_page=12, error_out=False)
        categories = Category.query.all()
        return render_template('author.html', author=author, articles=pagination.items,
                               pagination=pagination, categories=categories)

    @app.route('/search')
    def search_page():
        query = request.args.get('q', '').strip()
        page = request.args.get('page', 1, type=int)
        categories = Category.query.all()
        if not query:
            return render_template('search.html', query='', articles=[], pagination=None, categories=categories)
        q = Article.query.filter(
            db.or_(
                Article.title.ilike(f'%{query}%'),
                Article.excerpt.ilike(f'%{query}%'),
                Article.body.ilike(f'%{query}%')
            )
        ).order_by(Article.published_date.desc())
        pagination = q.paginate(page=page, per_page=12, error_out=False)
        return render_template('search.html', query=query, articles=pagination.items,
                               pagination=pagination, categories=categories)

    @app.route('/deals')
    def deals_page():
        store = request.args.get('store', '')
        cat = request.args.get('category', '')
        q = Deal.query.filter_by(is_active=True)
        if store:
            q = q.filter_by(store=store)
        if cat:
            q = q.filter_by(category=cat)
        deals = q.order_by(Deal.created_at.desc()).all()
        stores = db.session.query(Deal.store).distinct().all()
        deal_categories = db.session.query(Deal.category).distinct().all()
        categories = Category.query.all()
        return render_template('deals.html', deals=deals, stores=[s[0] for s in stores],
                               deal_categories=[c[0] for c in deal_categories],
                               current_store=store, current_category=cat, categories=categories)

    @app.route('/tag/<slug>')
    def tag_page(slug):
        tag = Tag.query.filter_by(slug=slug).first_or_404()
        page = request.args.get('page', 1, type=int)
        pagination = tag.articles.order_by(Article.published_date.desc()).paginate(
            page=page, per_page=12, error_out=False
        )
        categories = Category.query.all()
        return render_template('tag.html', tag=tag, articles=pagination.items,
                               pagination=pagination, categories=categories)

    # --- API Routes ---

    @app.route('/api/articles')
    def api_articles():
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 12, type=int)
        category = request.args.get('category', '')
        search = request.args.get('search', '')
        q = Article.query
        if category:
            q = q.filter_by(category=category)
        if search:
            q = q.filter(db.or_(
                Article.title.ilike(f'%{search}%'),
                Article.excerpt.ilike(f'%{search}%')
            ))
        q = q.order_by(Article.published_date.desc())
        pagination = q.paginate(page=page, per_page=limit, error_out=False)
        return jsonify({
            'articles': [a.to_dict() for a in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        })

    @app.route('/api/comments/<int:article_id>', methods=['GET', 'POST'])
    def api_comments(article_id):
        article = Article.query.get_or_404(article_id)
        if request.method == 'POST':
            data = request.get_json() or request.form
            username = data.get('username', '').strip()
            body = data.get('body', '').strip()
            if not username or not body:
                return jsonify({'error': 'Username and comment body are required'}), 400
            comment = Comment(article_id=article_id, username=username, body=body)
            db.session.add(comment)
            db.session.commit()
            return jsonify(comment.to_dict()), 201
        comments = Comment.query.filter_by(article_id=article_id).order_by(Comment.created_at.desc()).all()
        return jsonify([c.to_dict() for c in comments])

    @app.route('/api/search')
    def api_search():
        query = request.args.get('q', '').strip()
        if not query:
            return jsonify({'results': [], 'total': 0})
        articles = Article.query.filter(
            db.or_(
                Article.title.ilike(f'%{query}%'),
                Article.excerpt.ilike(f'%{query}%')
            )
        ).order_by(Article.published_date.desc()).limit(20).all()
        return jsonify({'results': [a.to_dict() for a in articles], 'total': len(articles)})

    # --- Env Support Routes ---

    @app.route('/env/reset', methods=['POST'])
    def env_reset():
        db.drop_all()
        db.create_all()
        from seed_data import seed_database
        seed_database(db)
        return jsonify({'status': 'ok', 'message': 'Database reset to seed state'})

    @app.route('/env/state')
    def env_state():
        return jsonify({
            'articles': Article.query.count(),
            'authors': Author.query.count(),
            'categories': Category.query.count(),
            'tags': Tag.query.count(),
            'comments': Comment.query.count(),
            'deals': Deal.query.count(),
            'featured_articles': Article.query.filter_by(is_featured=True).count()
        })

    @app.route('/env/article/<int:article_id>/set_featured', methods=['POST'])
    def env_set_featured(article_id):
        article = Article.query.get_or_404(article_id)
        article.is_featured = not article.is_featured
        db.session.commit()
        return jsonify({'id': article.id, 'is_featured': article.is_featured})

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
