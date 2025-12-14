from flask import Blueprint, render_template, request, redirect, url_for, flash, make_response
from flask_login import login_required, current_user
from app.utils.decorators import admin_required
from app.models import Ticket, TicketAssignment, User, TicketComment
from app import db
from sqlalchemy import or_
from io import BytesIO
from xhtml2pdf import pisa

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    # 1. Hitung Statistik Status
    total_open = Ticket.query.filter_by(status='OPEN').count()
    total_process = Ticket.query.filter_by(status='IN_PROGRESS').count()
    total_closed = Ticket.query.filter_by(status='CLOSED').count()

    # 2. Hitung Statistik Prioritas
    total_high = Ticket.query.filter_by(priority='HIGH').count()
    total_medium = Ticket.query.filter_by(priority='MEDIUM').count()
    total_low = Ticket.query.filter_by(priority='LOW').count()

    # 3. Hitung Total User & Tiket
    total_users = User.query.filter_by(role='user').count()
    total_tickets = Ticket.query.count()

    return render_template(
        "admin/dashboard.html",
        # Data untuk Chart Status
        status_data=[total_open, total_process, total_closed],
        
        # Data untuk Chart Prioritas
        priority_data=[total_high, total_medium, total_low],
        
        # Data Kartu Ringkasan
        total_tickets=total_tickets,
        total_users=total_users
    )

@admin_bp.route("/admin/tickets")
@login_required
@admin_required
def admin_ticket_list():
    # 1. Ambil parameter dari URL (page, status, search)
    page = request.args.get('page', 1, type=int)
    status = request.args.get("status")
    q = request.args.get("q", "") # Keyword pencarian

    # 2. Mulai Query (Join dengan User supaya bisa cari nama pelapor)
    query = Ticket.query.join(User)

    # 3. Filter Status (Kalau ada)
    if status:
        query = query.filter(Ticket.status == status)

    # 4. Filter Pencarian (Kalau user ngetik sesuatu)
    if q:
        search_term = f"%{q}%"
        query = query.filter(
            or_(
                Ticket.title.ilike(search_term),       # Cari di Judul (Case Insensitive)
                Ticket.description.ilike(search_term), # Cari di Deskripsi
                User.username.ilike(search_term)       # Cari di Nama User
            )
        )

    # 5. Eksekusi Pagination (10 tiket per halaman)
    tickets = query.order_by(Ticket.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )

    return render_template(
        "admin/tickets.html",
        tickets=tickets, # Objek Pagination
        status=status,
        q=q
    )

@admin_bp.route("/admin/tickets/<int:ticket_id>", methods=["GET", "POST"])
@login_required
@admin_required
def admin_ticket_detail(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    admins = User.query.filter_by(role="admin").all()

    if request.method == "POST":
        new_status = request.form["status"]
        ticket.status = new_status
        db.session.commit()

        flash("Status tiket berhasil diupdate ✅", "success")
        return redirect(
            url_for("admin.admin_ticket_detail", ticket_id=ticket.id)
        )
    
    return render_template(
        "admin/ticket_detail.html",
        ticket=ticket,
        admins=admins
    )


@admin_bp.route("/admin/tickets/<int:ticket_id>/comment", methods=["POST"])
@login_required
@admin_required
def admin_add_comment(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)

    message = request.form["message"]

    comment = TicketComment(
        ticket_id=ticket.id,
        user_id=current_user.id,
        message=message
    )

    db.session.add(comment)
    db.session.commit()

    flash("Komentar admin terkirim 👑", "success")
    return redirect(
        url_for("admin.admin_ticket_detail", ticket_id=ticket.id)
    )

@admin_bp.route("/admin/tickets/<int:ticket_id>/assign", methods=["POST"])
@login_required
@admin_required
def assign_admin(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    
    admin_id = request.form["admin_id"]

    target_admin = User.query.get(admin_id)

    if not target_admin or target_admin.role != 'admin':
        flash("Aksi Ditolak: User yang dipilih bukan Admin! ⛔", "danger")
        return redirect(
            url_for("admin.admin_ticket_detail", ticket_id=ticket.id)
        )

    assignment = TicketAssignment(
        ticket_id=ticket.id,
        admin_id=target_admin.id
    )

    db.session.add(assignment)
    db.session.commit()

    flash(f"Admin {target_admin.username} berhasil di-assign 👑", "success")
    return redirect(
        url_for("admin.admin_ticket_detail", ticket_id=ticket.id)
    )

@admin_bp.route("/admin/export/pdf")
@login_required
@admin_required
def export_pdf():
    # 1. Ambil semua data tiket
    tickets = Ticket.query.order_by(Ticket.created_at.desc()).all()

    # 2. Render HTML khusus untuk PDF (tanpa navbar/footer)
    html = render_template("admin/report_pdf.html", tickets=tickets)

    # 3. Konversi HTML ke PDF dalam memory (Buffer)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)

    if not pdf.err:
        # 4. Bikin Response buat Download
        response = make_response(result.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = 'attachment; filename=laporan_helpdesk.pdf'
        return response

    return "Error generating PDF", 500




