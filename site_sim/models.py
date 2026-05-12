"""Database models for XDA Developers mock site."""
import json
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Association table for article-tag many-to-many
article_tags = db.Table(
    'article_tags',
    db.Column('article_id', db.Integer, db.ForeignKey('articles.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tags.id'), primary_key=True)
)


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    slug = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, default='')
    icon = db.Column(db.String(50), default='')
    color = db.Column(db.String(7), default='#f59e0b')

    articles = db.relationship('Article', backref='category_rel', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'icon': self.icon,
            'color': self.color,
            'article_count': self.articles.count()
        }


class Author(db.Model):
    __tablename__ = 'authors'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    slug = db.Column(db.String(150), nullable=False, unique=True)
    bio = db.Column(db.Text, default='')
    avatar_color = db.Column(db.String(7), default='#f59e0b')
    role = db.Column(db.String(100), default='Contributor')
    twitter_handle = db.Column(db.String(100), default='')

    articles = db.relationship('Article', backref='author_rel', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'bio': self.bio,
            'avatar_color': self.avatar_color,
            'role': self.role,
            'twitter_handle': self.twitter_handle,
            'article_count': self.articles.count()
        }


class Tag(db.Model):
    __tablename__ = 'tags'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    slug = db.Column(db.String(100), nullable=False, unique=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug
        }


class Article(db.Model):
    __tablename__ = 'articles'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    slug = db.Column(db.String(300), nullable=False, unique=True)
    excerpt = db.Column(db.Text, default='')
    body = db.Column(db.Text, default='')
    category = db.Column(db.String(100), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    author_id = db.Column(db.Integer, db.ForeignKey('authors.id'))
    published_date = db.Column(db.DateTime, default=datetime.utcnow)
    featured_image_url = db.Column(db.String(500), default='')
    featured_image_color = db.Column(db.String(7), default='#2563eb')
    is_featured = db.Column(db.Boolean, default=False)
    view_count = db.Column(db.Integer, default=0)

    tags = db.relationship('Tag', secondary=article_tags, backref=db.backref('articles', lazy='dynamic'))
    comments = db.relationship('Comment', backref='article_rel', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self, include_body=False):
        result = {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'excerpt': self.excerpt,
            'category': self.category,
            'category_id': self.category_id,
            'author_id': self.author_id,
            'author_name': self.author_rel.name if self.author_rel else '',
            'published_date': self.published_date.isoformat() if self.published_date else '',
            'featured_image_url': self.featured_image_url,
            'featured_image_color': self.featured_image_color,
            'is_featured': self.is_featured,
            'view_count': self.view_count,
            'tags': [t.name for t in self.tags],
            'comment_count': self.comments.count()
        }
        if include_body:
            result['body'] = self.body
        return result


class Comment(db.Model):
    __tablename__ = 'comments'

    id = db.Column(db.Integer, primary_key=True)
    article_id = db.Column(db.Integer, db.ForeignKey('articles.id'), nullable=False)
    username = db.Column(db.String(100), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'article_id': self.article_id,
            'username': self.username,
            'body': self.body,
            'created_at': self.created_at.isoformat() if self.created_at else ''
        }


class Deal(db.Model):
    __tablename__ = 'deals'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text, default='')
    original_price = db.Column(db.Float, nullable=False)
    deal_price = db.Column(db.Float, nullable=False)
    store = db.Column(db.String(100), default='')
    url = db.Column(db.String(500), default='#')
    category = db.Column(db.String(100), default='')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def discount_pct(self):
        if self.original_price and self.original_price > 0:
            return int(round((1 - self.deal_price / self.original_price) * 100))
        return 0

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'original_price': self.original_price,
            'deal_price': self.deal_price,
            'store': self.store,
            'url': self.url,
            'category': self.category,
            'is_active': self.is_active,
            'discount_pct': self.discount_pct,
            'created_at': self.created_at.isoformat() if self.created_at else ''
        }
