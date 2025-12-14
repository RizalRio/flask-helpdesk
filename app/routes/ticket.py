import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename # 👈 Import Wajib buat keamanan file
from app import db
from app.models import Ticket, TicketComment
from textblob import TextBlob
from deep_translator import GoogleTranslator


ticket_bp = Blueprint("ticket", __name__)
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}

@ticket_bp.route("/tickets/create", methods=["GET", "POST"])
@login_required
def create_ticket():
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        
        # 👇 1. Ambil Priority dari Form (Pilihan Manual User)
        user_priority = request.form["priority"]
        
        # 👇 2. LOGIC UPLOAD GAMBAR (Kode yang tadi, biarkan saja)
        filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                upload_path = current_app.config['UPLOAD_FOLDER']
                if not os.path.exists(upload_path):
                    os.makedirs(upload_path)
                file.save(os.path.join(upload_path, filename))

       # 👇 3. LOGIC AI SENTIMENT ANALYSIS (VERSI FIXED 🇮🇩)
        try:
            # Langkah 1: Translate Indo -> Inggris pakai deep-translator
            # source='auto' biar dia deteksi sendiri (bisa Indo, Jawa, dll)
            translated_text = GoogleTranslator(source='auto', target='en').translate(description)
            
            print(f"🌍 Original: {description}")
            print(f"🇺🇸 Translated: {translated_text}") # Cek di terminal

            # Langkah 2: Analisis teks yang SUDAH jadi Inggris
            analysis = TextBlob(translated_text)
            sentiment_score = analysis.sentiment.polarity 
            
        except Exception as e:
            print(f"❌ Gagal Translate/Analisis: {e}")
            sentiment_score = 0 # Kalau error, anggap netral
            
        final_priority = user_priority 

        # Logic: Kalau marah banget (Score < -0.3) -> Auto HIGH
        if sentiment_score < -0.3:
            final_priority = "HIGH"
            flash("Sistem mendeteksi urgensi tinggi! Prioritas dinaikkan ke HIGH otomatis. 🤖", "info")
        
        # Debugging (Boleh dihapus nanti)
        print(f"Pesan: {description}")
        print(f"Sentiment Score: {sentiment_score}")
        print(f"Final Priority: {final_priority}")

        # Simpan ke Database
        ticket = Ticket(
            title=title,
            description=description,
            priority=final_priority, # Pakai prioritas hasil AI
            image_file=filename,
            user_id=current_user.id
        )

        db.session.add(ticket)
        db.session.commit()

        flash("Ticket berhasil dibuat 🎫", "success")
        return redirect(url_for("ticket.list_ticket"))

    return render_template("ticket/create.html")

@ticket_bp.route("/tickets")
@login_required
def list_ticket():
    # Menampilkan tiket user sendiri, urut dari yang terbaru
    tickets = Ticket.query.filter_by(
        user_id=current_user.id
    ).order_by(Ticket.created_at.desc()).all()

    return render_template("ticket/list.html", tickets=tickets)

@ticket_bp.route("/tickets/<int:ticket_id>")
@login_required
def detail_ticket(ticket_id):
    # Pastikan user cuma bisa lihat tiket miliknya sendiri
    ticket = Ticket.query.filter_by(
        id=ticket_id,
        user_id=current_user.id
    ).first_or_404()

    return render_template("ticket/detail.html", ticket=ticket)

@ticket_bp.route("/tickets/<int:ticket_id>/comment", methods=["POST"])
@login_required
def add_comment(ticket_id):
    # Validasi kepemilikan tiket sebelum komen
    ticket = Ticket.query.filter_by(
        id=ticket_id,
        user_id=current_user.id
    ).first_or_404()

    message = request.form["message"]

    comment = TicketComment(
        ticket_id=ticket.id,
        user_id=current_user.id,
        message=message
    )

    db.session.add(comment)
    db.session.commit()

    # Flash message opsional, biar user tau komennya masuk
    flash("Komentar terkirim! 💬", "success") 

    return redirect(url_for("ticket.detail_ticket", ticket_id=ticket.id))