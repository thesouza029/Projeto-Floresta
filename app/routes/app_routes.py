import os
import uuid
import requests
from flask import Blueprint, render_template, request, redirect, url_for, session, current_app, jsonify
from werkzeug.utils import secure_filename
from ..extensions import db
from ..models import Post, Photo, User

app_bp = Blueprint("app", __name__, template_folder="../templates", url_prefix="")

def allowed_file(filename):
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in current_app.config.get("ALLOWED_EXT", set())

@app_bp.route("/app")
def app_home():
    if not session.get("user"):
        return redirect(url_for("user.login"))
    # lista todos os posts
    posts = Post.query.order_by(Post.created_at.desc()).all()
    posts_json = [p.to_dict() for p in posts]
    return render_template("user/app/app.html", user=session.get("user"), post_bank=posts, post_bank_json=posts_json)

@app_bp.route("/add_post", methods=["GET", "POST"])
def add_post():
    if not session.get("user"):
        return redirect(url_for("user.login"))

    if request.method == "POST":
        date = request.form.get("date")
        hour = request.form.get("hour")
        location = request.form.get("location")
        species = request.form.get("species")
        description = request.form.get("description")
        lat = request.form.get("lat") or None
        lng = request.form.get("lng") or None

        # busca user do DB
        user_db = User.query.filter_by(email=session['user']['email']).first()
        if not user_db:
            return redirect(url_for("user.login"))

        post = Post(user=user_db, date=date, hour=hour, location=location,
                    species=species, description=description)

        try:
            post.lat = float(lat) if lat else None
            post.lng = float(lng) if lng else None
        except ValueError:
            post.lat = post.lng = None

        db.session.add(post)
        db.session.flush()  # garante post.id

        # salva arquivos
        files = request.files.getlist("photos")
        uploaded = []
        for f in files:
            if f and f.filename and allowed_file(f.filename):
                filename = secure_filename(f.filename)
                unique = f"{uuid.uuid4().hex}_{filename}"
                dest = os.path.join(current_app.config['UPLOAD_FOLDER'], unique)
                f.save(dest)
                photo = Photo(post_id=post.id, filename=unique)
                db.session.add(photo)
                uploaded.append(unique)

        # pontua usuário
        user_db.points = user_db.points + 1
        # atualiza sessao
        session['user']['points'] = user_db.points

        db.session.commit()
        return redirect(url_for("app.app_home"))

    return render_template("user/app/form_add_post.html", user=session.get("user"))

@app_bp.route("/ranking")
def ranking():
    users = User.query.order_by(User.points.desc()).all()
    return render_template("user/app/ranking.html", ranking=users)

@app_bp.route("/map")
def map_view():
    posts = Post.query.filter(Post.lat.isnot(None), Post.lng.isnot(None)).all()
    posts_json = [p.to_dict() for p in posts]
    return render_template("user/app/map.html", post_bank=posts, post_bank_json=posts_json)

@app_bp.route("/geocode")
def geocode():
    q = request.args.get("q")
    if not q:
        return jsonify({"error": "missing q"}), 400

    try:
        resp = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": q,
                "format": "json",
                "limit": 3,
                "countrycodes": "br",
                "addressdetails": 1
            },
            headers={"User-Agent": "ProjetoReflorestamento/1.0 (contato@example.com)"},
            timeout=8
        )
        resp.raise_for_status()

        data = resp.json()
        if not data:
            return jsonify([])

        return jsonify(data)

    except Exception as e:
        return jsonify({"error": "request_failed", "detail": str(e)}), 500

@app_bp.route('/blog')
def blog():
    user = session.get('user')
    return render_template("user/app/blog.html", user=user, post_bank=Post.query.order_by(Post.created_at.desc()).all())

@app_bp.route("/what_plant")
def what_plant():
    return render_template("user/app/what_plant.html", user=session.get("user"))