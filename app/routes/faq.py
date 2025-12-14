from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import FAQ
from app.utils.decorators import admin_required # Pastikan import decorator admin

faq_bp = Blueprint("faq", __name__)

# 1. HALAMAN FAQ (Bisa diakses User & Admin)
@faq_bp.route("/faq")
@login_required
def index():
    q = request.args.get("q", "")
    
    # Logic Search Sederhana
    if q:
        faqs = FAQ.query.filter(FAQ.question.ilike(f"%{q}%")).all()
    else:
        faqs = FAQ.query.order_by(FAQ.created_at.desc()).all()

    return render_template("faq/index.html", faqs=faqs, q=q)

# 2. HALAMAN MANAGE FAQ (Khusus Admin)
@faq_bp.route("/admin/faq", methods=["GET", "POST"])
@login_required
@admin_required
def manage():
    if request.method == "POST":
        question = request.form["question"]
        answer = request.form["answer"]

        new_faq = FAQ(question=question, answer=answer)
        db.session.add(new_faq)
        db.session.commit()
        
        flash("FAQ berhasil ditambahkan! 📚", "success")
        return redirect(url_for("faq.manage"))

    # Ambil semua FAQ buat ditampilkan di tabel admin
    faqs = FAQ.query.order_by(FAQ.created_at.desc()).all()
    return render_template("faq/manage.html", faqs=faqs)

# 3. DELETE FAQ (Khusus Admin)
@faq_bp.route("/admin/faq/delete/<int:id>")
@login_required
@admin_required
def delete(id):
    faq = FAQ.query.get_or_404(id)
    db.session.delete(faq)
    db.session.commit()
    flash("FAQ berhasil dihapus.", "info")
    return redirect(url_for("faq.manage"))