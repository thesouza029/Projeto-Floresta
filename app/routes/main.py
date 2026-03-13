from flask import Blueprint, render_template, session, redirect, url_for
from ..models import Post

main_bp = Blueprint("main", __name__, template_folder="../templates")

@main_bp.route("/")
def home():
    # se o usuário já está logado, redireciona para /app
    if session.get('user'):
        return redirect(url_for('app.app_home'))

    # pega os 3 posts mais recentes para a home (visitors)
    posts = Post.query.order_by(Post.created_at.desc()).limit(3).all()
    posts_json = [p.to_dict() for p in posts]
    return render_template("index.html", post_bank=posts, post_bank_json=posts_json)