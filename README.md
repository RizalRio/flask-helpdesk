# 🎧 Intelligent Helpdesk System

Sistem Helpdesk berbasis Web dengan fitur AI Sentiment Analysis untuk menentukan prioritas tiket secara otomatis. Dibangun menggunakan Flask (Python).

## 🔥 Fitur Utama

- **Role Management**: Panel khusus untuk Admin dan User.
- **Ticket System**: Buat, lacak, dan update status tiket (Open, In Progress, Closed).
- **💬 Diskusi Interaktif**: Kolom komentar dengan tampilan ala _Chat Bubble_.
- **📸 Upload Bukti**: Support upload screenshot error (Auto-resize & Validation).
- **🧠 AI Auto-Priority**: Mendeteksi sentimen kemarahan user (Bahasa Indonesia) dan otomatis menaikkan prioritas tiket ke **HIGH**.
- **🔍 Advanced Search**: Cari tiket berdasarkan judul, deskripsi, atau nama user.

## 🛠️ Teknologi

- **Backend**: Flask, SQLAlchemy, Flask-Login.
- **Database**: PostgreSQL / SQLite (Configurable).
- **AI/NLP**: TextBlob, Deep-Translator.
- **Frontend**: Bootstrap 5, Jinja2 Template, Plus Jakarta Sans Font.

## 🚀 Cara Menjalankan (Localhost)

1.  **Clone Repository & Masuk Folder**

    ```bash
    git clone [https://github.com/username/helpdesk-app.git](https://github.com/username/helpdesk-app.git)
    cd helpdesk-app
    ```

2.  **Buat Virtual Environment**

    ```bash
    python -m venv venv
    # Windows:
    venv\Scripts\activate
    # Mac/Linux:
    source venv/bin/activate
    ```

3.  **Install Dependencies**

    ```bash
    pip install -r requirements.txt
    ```

    _(Pastikan install: flask, flask-sqlalchemy, flask-login, flask-migrate, textblob, deep-translator, python-dotenv, psycopg2-binary)_

4.  **Setup Environment Variables**
    Buat file `.env` dan isi:

    ```env
    SECRET_KEY=rahasia-banget
    DATABASE_URL=sqlite:///app.db  # Atau link PostgreSQL kamu
    ```

5.  **Setup Database**

    ```bash
    flask db init
    flask db migrate -m "Initial migration"
    flask db upgrade
    ```

6.  **Buat Admin (Lewat Terminal)**

    ```bash
    flask shell
    >>> from app import db
    >>> from app.models import User
    >>> from werkzeug.security import generate_password_hash
    >>> admin = User(username="Admin", email="admin@mail.com", password_hash=generate_password_hash("admin123"), role="admin")
    >>> db.session.add(admin)
    >>> db.session.commit()
    >>> exit()
    ```

7.  **Jalankan Aplikasi**
    ```bash
    python run.py
    ```
    Buka browser di `http://127.0.0.1:5000`

---

&copy; 2025 Rizal Rio Andiran.
