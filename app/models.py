import datetime
import os
from .extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    points = db.Column(db.Integer, default=0)
    photo = db.Column(db.String(512), nullable=True)   # <-- novo campo
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    posts = db.relationship("Post", back_populates="user", cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "points": self.points,
            "photo": self.photo  # <-- inclui a foto (nome do arquivo) na serialização
        }

# Post, Photo inalterados (mantive como você já tinha)
class Post(db.Model):
    __tablename__ = "posts"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    date = db.Column(db.String(32))
    hour = db.Column(db.String(16))
    location = db.Column(db.String(512))
    species = db.Column(db.String(256))
    description = db.Column(db.Text)
    lat = db.Column(db.Float, nullable=True)
    lng = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    # photos stored as filenames in separate table (one-to-many)
    photos = db.relationship("Photo", back_populates="post", cascade="all, delete-orphan")

    user = db.relationship("User", back_populates="posts")

    def to_dict(self):
        return {
            "id": self.id,
            "user": self.user.username if self.user else None,
            "date": self.date,
            "hour": self.hour,
            "location": self.location,
            "species": self.species,
            "description": self.description,
            "lat": self.lat,
            "lng": self.lng,
            "photos": [p.filename for p in self.photos]
        }

class Photo(db.Model):
    __tablename__ = "photos"
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    filename = db.Column(db.String(512), nullable=False)

    post = db.relationship("Post", back_populates="photos")