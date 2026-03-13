import uuid
import os
from flask import Blueprint, render_template, request, redirect, url_for, session, current_app, flash
from werkzeug.utils import secure_filename
from ..extensions import db
from ..models import User

user_bp = Blueprint("user", __name__, template_folder="../templates", url_prefix="")

def allowed_file(filename):
    if not filename:
        return False
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in current_app.config.get("ALLOWED_EXT", {"png","jpg","jpeg","gif","webp"})

@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        photo_file = request.files.get("photo")

        if not username or not email or not password:
            flash("Preencha todos os campos", "error")
            return render_template("user/register.html")

        if User.query.filter_by(email=email).first():
            flash("E-mail já cadastrado", "error")
            return render_template("user/register.html")

        # cria usuário
        user = User(username=username, email=email)
        user.set_password(password)

        # processa foto (opcional)
        if photo_file and photo_file.filename:
            if allowed_file(photo_file.filename):
                filename = secure_filename(photo_file.filename)
                unique = f"{uuid.uuid4().hex}_{filename}"
                dest = os.path.join(current_app.config['UPLOAD_FOLDER'], unique)
                photo_file.save(dest)
                user.photo = unique
            else:
                flash("Tipo de arquivo inválido para a foto. Use png/jpg/jpeg/gif/webp.", "error")
                return render_template("user/register.html")

        db.session.add(user)
        db.session.commit()
        flash("Conta criada com sucesso. Faça login.", "success")
        return redirect(url_for('user.login'))

    return render_template("user/register.html")

@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            # salva versão serializável do user na sessão
            session['user'] = user.to_dict()
            return redirect(url_for('app.app_home'))
        flash("Credenciais inválidas", "error")
        return render_template("user/login.html")
    return render_template("user/login.html")

@user_bp.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("main.home"))