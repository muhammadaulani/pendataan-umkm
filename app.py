import sqlite3
from flask import Flask, render_template, request, redirect, url_for, g

app = Flask(__name__)
app.config['DATABASE'] = 'database.db'

# --- Database Initialization and Helper Functions ---
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row  # This allows accessing columns by name
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS umkm (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_umkm TEXT NOT NULL,
                pemilik TEXT NOT NULL,
                jenis_usaha TEXT,
                alamat TEXT,
                no_telepon TEXT,
                email TEXT,
                tanggal_daftar DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.commit()

# Ensure the database table is created when the app first starts
with app.app_context():
    init_db()

# --- Routes ---

@app.route('/')
def index():
    db = get_db()
    cursor = db.execute('SELECT * FROM umkm ORDER BY tanggal_daftar DESC')
    umkm_list = cursor.fetchall()
    return render_template('index.html', umkm_list=umkm_list)

@app.route('/add', methods=['GET', 'POST'])
def add_umkm():
    if request.method == 'POST':
        nama_umkm = request.form['nama_umkm']
        pemilik = request.form['pemilik']
        jenis_usaha = request.form['jenis_usaha']
        alamat = request.form['alamat']
        no_telepon = request.form['no_telepon']
        email = request.form['email']

        db = get_db()
        db.execute(
            'INSERT INTO umkm (nama_umkm, pemilik, jenis_usaha, alamat, no_telepon, email) VALUES (?, ?, ?, ?, ?, ?)',
            (nama_umkm, pemilik, jenis_usaha, alamat, no_telepon, email)
        )
        db.commit()
        return redirect(url_for('index'))
    return render_template('add_umkm.html')

# --- Run the Application ---
if __name__ == '__main__':
    app.run(debug=True)


---

**File: `templates/index.html`**


<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Data UMKM</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f4f4f4;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: auto;
            background: #fff;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 20px;
        }
        .add-button {
            display: block;
            width: fit-content;
            margin: 0 auto 20px auto;
            padding: 10px 20px;
            background-color: #007bff;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            text-align: center;
        }
        .add-button:hover {
            background-color: #0056b3;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        th {
            background-color: #f2f2f2;
            color: #555;
        }
        tr:nth-child(even) {
            background-color: #f9f9f9;
        }
        .no-data {
            text-align: center;
            color: #777;
            margin-top: 30px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Data UMKM Terdaftar</h1>
        <a href="{{ url_for('add_umkm') }}" class="add-button">Tambah UMKM Baru</a>

        {% if umkm_list %}
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Nama UMKM</th>
                    <th>Pemilik</th>
                    <th>Jenis Usaha</th>
                    <th>Alamat</th>
                    <th>No. Telepon</th>
                    <th>Email</th>
                    <th>Tanggal Daftar</th>
                </tr>
            </thead>
            <tbody>
                {% for umkm in umkm_list %}
                <tr>
                    <td>{{ umkm.id }}</td>
                    <td>{{ umkm.nama_umkm }}</td>
                    <td>{{ umkm.pemilik }}</td>
                    <td>{{ umkm.jenis_usaha }}</td>
                    <td>{{ umkm.alamat }}</td>
                    <td>{{ umkm.no_telepon }}</td>
                    <td>{{ umkm.email }}</td>
                    <td>{{ umkm.tanggal_daftar }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% else %}
        <p class="no-data">Belum ada data UMKM yang terdaftar.</p>
        {% endif %}
    </div>
</body>
</html>


---

**File: `templates/add_umkm.html`**


<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tambah UMKM</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f4f4f4;
            color: #333;
        }
        .container {
            max-width: 600px;
            margin: auto;
            background: #fff;
            padding: 20px 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 25px;
        }
        .form-group {
            margin-bottom: 15px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
            color: #555;
        }
        input[type="text"],
        input[type="email"],
        textarea {
            width: calc(100% - 22px);
            padding: 10px;
            border: 1px solid #ccc;
            border-radius: 4px;
            box-sizing: border-box;
            font-size: 16px;
        }
        textarea {
            resize: vertical;
            min-height: 80px;
        }
        button {
            display: block;
            width: 100%;
            padding: 12px;
            background-color: #28a745;
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 18px;
            cursor: pointer;
            transition: background-color 0.3s ease;
            margin-top: 20px;
        }
        button:hover {
            background-color: #218838;
        }
        .back-link {
            display: block;
            text-align: center;
            margin-top: 20px;
            color: #007bff;
            text-decoration: none;
        }
        .back-link:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Tambah Data UMKM Baru</h1>
        <form method="POST">
            <div class="form-group">
                <label for="nama_umkm">Nama UMKM:</label>
                <input type="text" id="nama_umkm" name="nama_umkm" required>
            </div>
            <div class="form-group">
                <label for="pemilik">Nama Pemilik:</label>
                <input type="text" id="pemilik" name="pemilik" required>
            </div>
            <div class="form-group">
                <label for="jenis_usaha">Jenis Usaha:</label>
                <input type="text" id="jenis_usaha" name="jenis_usaha">
            </div>
            <div class="form-group">
                <label for="alamat">Alamat:</label>
                <textarea id="alamat" name="alamat"></textarea>
            </div>
            <div class="form-group">
                <label for="no_telepon">No. Telepon:</label>
                <input type="text" id="no_telepon" name="no_telepon">
            </div>
            <div class="form-group">
                <label for="email">Email:</label>
                <input type="email" id="email" name="email">
            </div>
            <button type="submit">Simpan Data UMKM</button>
        </form>
        <a href="{{ url_for('index') }}" class="back-link">Kembali ke Daftar UMKM</a>
    </div>
</body>
</html>