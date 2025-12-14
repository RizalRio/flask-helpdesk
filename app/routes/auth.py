from flask import Blueprint, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required
from sqlalchemy import or_  # 👈 1. TAMBAHAN PENTING
from app import db
from app.models import User

auth = Blueprint("auth", __name__)

@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        # 2. LOGIC PERBAIKAN: Cek Email ATAU Username sekaligus
        # Logic: Cari user dimana email == input ATAU username == input
        existing_user = User.query.filter(
            or_(User.email == email, User.username == username)
        ).first()

        if existing_user:
            # Kita kasih pesan yang lebih jelas
            flash("Email atau Username sudah terdaftar! Silakan ganti yang lain.", "danger")
            return redirect(url_for("auth.register"))

        # Kalau aman, lanjut buat user baru
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role="user"
        )

        db.session.add(user)
        db.session.commit()

        flash("Register berhasil, silakan login", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")

@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password):
            flash("Email atau password salah", "danger")
            return redirect(url_for("auth.login"))

        login_user(user)
        flash("Login berhasil", "success")
        return redirect(url_for("dashboard.dashboard"))

    return render_template("auth/login.html")

@auth.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logout berhasil", "info")
    return redirect(url_for("auth.login"))