from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "laporan"
IMG_DIR = OUT_DIR / "assets"
OUT_DOCX = OUT_DIR / "Laporan_Final_Project_IAE_Microservices_Food_Order.docx"


def ensure_dirs():
    OUT_DIR.mkdir(exist_ok=True)
    IMG_DIR.mkdir(exist_ok=True)


def font(size=28, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for item in candidates:
        if Path(item).exists():
            return ImageFont.truetype(item, size)
    return ImageFont.load_default()


def wrap_text(draw, text, fnt, max_width):
    words = text.split()
    lines = []
    line = ""
    for word in words:
        trial = (line + " " + word).strip()
        bbox = draw.textbbox((0, 0), trial, font=fnt)
        if bbox[2] <= max_width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def box(draw, xy, text, fill, outline="#2f3a4a", text_fill="#0f172a", radius=16, title=False):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=2)
    fnt = font(24 if title else 20, bold=title)
    lines = wrap_text(draw, text, fnt, (x2 - x1) - 28)
    total_h = len(lines) * (fnt.size + 6)
    y = y1 + ((y2 - y1) - total_h) / 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=fnt)
        x = x1 + ((x2 - x1) - (bbox[2] - bbox[0])) / 2
        draw.text((x, y), line, fill=text_fill, font=fnt)
        y += fnt.size + 6


def arrow(draw, start, end, color="#334155", width=4):
    draw.line([start, end], fill=color, width=width)
    ex, ey = end
    sx, sy = start
    if abs(ex - sx) >= abs(ey - sy):
        direction = 1 if ex > sx else -1
        pts = [(ex, ey), (ex - direction * 16, ey - 9), (ex - direction * 16, ey + 9)]
    else:
        direction = 1 if ey > sy else -1
        pts = [(ex, ey), (ex - 9, ey - direction * 16), (ex + 9, ey - direction * 16)]
    draw.polygon(pts, fill=color)


def save_architecture_diagram():
    img = Image.new("RGB", (1600, 950), "#f8fafc")
    d = ImageDraw.Draw(img)
    title_f = font(36, bold=True)
    d.text((60, 40), "Arsitektur Sistem Microservices Food Order", fill="#0f172a", font=title_f)
    d.text((60, 90), "Docker Compose menjalankan service backend, database, Hasura, RabbitMQ, dan worker secara terpisah.", fill="#475569", font=font(20))

    box(d, (70, 170, 330, 260), "Client / Postman / Browser", "#dbeafe", title=True)
    box(d, (440, 150, 710, 240), "User Service\nLaravel + REST + GraphQL", "#dcfce7")
    box(d, (440, 310, 710, 400), "Food Service\nLaravel + REST + GraphQL", "#dcfce7")
    box(d, (440, 470, 710, 560), "Order Service\nLaravel + REST + GraphQL", "#dcfce7")

    box(d, (850, 150, 1100, 240), "PostgreSQL\nuser_db", "#fef3c7")
    box(d, (850, 310, 1100, 400), "PostgreSQL\nfood_db", "#fef3c7")
    box(d, (850, 470, 1100, 560), "PostgreSQL\norder_db", "#fef3c7")

    box(d, (1210, 190, 1480, 300), "Hasura\nAuto GraphQL dari PostgreSQL", "#fae8ff")
    box(d, (840, 660, 1090, 760), "RabbitMQ\nQueue: iae_orders", "#ffedd5")
    box(d, (1210, 650, 1480, 770), "Order Worker\nProcessOrder Job", "#e0f2fe")

    arrow(d, (330, 215), (440, 195))
    arrow(d, (330, 215), (440, 355))
    arrow(d, (330, 215), (440, 515))
    arrow(d, (710, 195), (850, 195))
    arrow(d, (710, 355), (850, 355))
    arrow(d, (710, 515), (850, 515))
    arrow(d, (1100, 195), (1210, 245))
    arrow(d, (1100, 355), (1210, 245))
    arrow(d, (1100, 515), (1210, 245))
    arrow(d, (710, 515), (840, 710))
    arrow(d, (1090, 710), (1210, 710))
    arrow(d, (1210, 710), (710, 515))
    arrow(d, (1210, 710), (710, 355))

    path = IMG_DIR / "diagram_arsitektur.png"
    img.save(path)
    return path


def save_workflow_diagram():
    img = Image.new("RGB", (1600, 900), "#f8fafc")
    d = ImageDraw.Draw(img)
    d.text((60, 40), "Workflow Integrasi Create Order", fill="#0f172a", font=font(36, bold=True))
    steps = [
        ("1. Client kirim mutation createOrder", "#dbeafe"),
        ("2. Order Service validasi User Service", "#dcfce7"),
        ("3. Order Service validasi Food Service", "#dcfce7"),
        ("4. Order dibuat status pending", "#fef3c7"),
        ("5. Job masuk RabbitMQ", "#ffedd5"),
        ("6. Order Worker memproses job", "#e0f2fe"),
        ("7. Food qty dikurangi", "#fef3c7"),
        ("8. Order status menjadi created", "#dcfce7"),
        ("9. Hasura membaca hasil dari PostgreSQL", "#fae8ff"),
    ]
    positions = [
        (70, 160, 360, 250),
        (470, 160, 760, 250),
        (870, 160, 1160, 250),
        (1240, 160, 1530, 250),
        (1240, 380, 1530, 470),
        (870, 380, 1160, 470),
        (470, 380, 760, 470),
        (70, 380, 360, 470),
        (470, 640, 1160, 750),
    ]
    for (text, fill), pos in zip(steps, positions):
        box(d, pos, text, fill)
    for i in range(3):
        arrow(d, ((positions[i][2]), 205), ((positions[i+1][0]), 205))
    arrow(d, (1385, 250), (1385, 380))
    for i in range(4, 7):
        arrow(d, ((positions[i][0]), 425), ((positions[i+1][2]), 425))
    arrow(d, (215, 470), (610, 640))
    arrow(d, (915, 640), (1385, 470))
    path = IMG_DIR / "diagram_workflow_order.png"
    img.save(path)
    return path


def save_deployment_diagram():
    img = Image.new("RGB", (1600, 850), "#f8fafc")
    d = ImageDraw.Draw(img)
    d.text((60, 40), "Deployment Docker Compose", fill="#0f172a", font=font(36, bold=True))
    containers = [
        ("iae-user-service\n:8001", 70, 150, "#dcfce7"),
        ("iae-food-service\n:8002", 370, 150, "#dcfce7"),
        ("iae-order-service\n:8003", 670, 150, "#dcfce7"),
        ("iae-order-worker", 970, 150, "#e0f2fe"),
        ("iae-user-db\nPostgreSQL :5433", 70, 360, "#fef3c7"),
        ("iae-food-db\nPostgreSQL :5434", 370, 360, "#fef3c7"),
        ("iae-order-db\nPostgreSQL :5435", 670, 360, "#fef3c7"),
        ("iae-rabbitmq\n:5672 / :15672", 970, 360, "#ffedd5"),
        ("iae-hasura\n:8081", 1270, 150, "#fae8ff"),
        ("iae-hasura-metadata-db", 1270, 360, "#fef3c7"),
    ]
    for text, x, y, fill in containers:
        box(d, (x, y, x + 250, y + 110), text, fill)
    arrow(d, (195, 260), (195, 360))
    arrow(d, (495, 260), (495, 360))
    arrow(d, (795, 260), (795, 360))
    arrow(d, (1095, 260), (1095, 360))
    arrow(d, (1395, 260), (1395, 360))
    arrow(d, (1270, 205), (920, 415))
    arrow(d, (1270, 205), (620, 415))
    arrow(d, (1270, 205), (320, 415))
    path = IMG_DIR / "diagram_deployment.png"
    img.save(path)
    return path


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(71, 85, 105)


def add_screenshot_placeholder(doc, title, notes):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_shading(cell, "F1F5F9")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"[TEMPAT SCREENSHOT]\n{title}\n")
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = RGBColor(15, 23, 42)
    r2 = p.add_run(notes)
    r2.font.size = Pt(9)
    r2.font.color.rgb = RGBColor(71, 85, 105)
    add_caption(doc, f"Screenshot: {title}")


def add_code(doc, text):
    p = doc.add_paragraph()
    p.style = "No Spacing"
    run = p.add_run(text)
    run.font.name = "Consolas"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    run.font.size = Pt(9)


def add_heading(doc, text, level):
    doc.add_heading(text, level=level)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        set_cell_shading(hdr[i], "DBEAFE")
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
    return table


def build_doc():
    ensure_dirs()
    arch = save_architecture_diagram()
    workflow = save_workflow_diagram()
    deployment = save_deployment_diagram()

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(0.8)
    sec.bottom_margin = Inches(0.8)
    sec.left_margin = Inches(0.9)
    sec.right_margin = Inches(0.9)

    styles = doc.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(11)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("LAPORAN FINAL PROJECT\nINTEGRASI APLIKASI ENTERPRISE")
    r.bold = True
    r.font.size = Pt(18)
    title2 = doc.add_paragraph()
    title2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title2.add_run("Pengembangan Sistem Food Order Berbasis Microservices")
    r.bold = True
    r.font.size = Pt(15)

    doc.add_paragraph()
    add_table(
        doc,
        ["Komponen", "Keterangan"],
        [
            ["Mata Kuliah", "Integrasi Aplikasi Enterprise"],
            ["Judul Project", "Microservices Food Order"],
            ["Teknologi Utama", "Laravel, PostgreSQL, Hasura, RabbitMQ, Docker Compose"],
            ["Repository GitHub", "https://github.com/cacaaw/Tugas-UTS-IAE"],
            ["Anggota Kelompok", "[Isi nama anggota dan NIM]"],
            ["Dosen Pengampu", "[Isi nama dosen]"],
            ["Tanggal", "[Isi tanggal pengumpulan]"],
        ],
    )
    doc.add_page_break()

    add_heading(doc, "BAB I PENDAHULUAN", 1)
    add_heading(doc, "1.1 Latar Belakang Aplikasi", 2)
    doc.add_paragraph(
        "Project yang dikembangkan adalah sistem pemesanan makanan berbasis microservices. "
        "Aplikasi ini memodelkan proses bisnis sederhana pada layanan food order, mulai dari pengelolaan data pengguna, "
        "pengelolaan menu makanan dan stok, hingga pembuatan transaksi pesanan. Sistem dibagi menjadi beberapa service "
        "agar setiap bagian memiliki tanggung jawab yang jelas dan dapat dikembangkan secara terpisah."
    )
    doc.add_paragraph(
        "Tiga service utama yang digunakan adalah User Service, Food Service, dan Order Service. User Service menangani data pengguna "
        "dan proses login. Food Service menangani data makanan, harga, deskripsi, dan jumlah stok. Order Service bertugas membuat pesanan, "
        "memvalidasi user dan makanan melalui service lain, serta mengirim proses lanjutan ke message broker agar order dapat diproses secara asynchronous."
    )
    add_heading(doc, "1.2 Hubungan Project dengan Mata Kuliah Integrasi Aplikasi Enterprise", 2)
    doc.add_paragraph(
        "Mata kuliah Integrasi Aplikasi Enterprise membahas bagaimana beberapa aplikasi atau sistem yang berbeda dapat saling berkomunikasi "
        "dan bekerja sebagai satu kesatuan proses bisnis. Project ini mengimplementasikan konsep tersebut melalui arsitektur microservices, "
        "REST API, GraphQL, Docker, database terpisah, dan message broker."
    )
    doc.add_paragraph(
        "Integrasi terjadi ketika Order Service memanggil User Service untuk memastikan user valid, memanggil Food Service untuk memastikan makanan tersedia, "
        "mengirim job ke RabbitMQ untuk diproses oleh worker, serta menyediakan data melalui Hasura yang membaca database PostgreSQL. Dengan demikian, project ini "
        "tidak hanya membuat API terpisah, tetapi juga menunjukkan orkestrasi proses antar service."
    )
    add_heading(doc, "1.3 Pentingnya Integrasi Aplikasi Enterprise", 2)
    doc.add_paragraph(
        "Dalam lingkungan enterprise, sistem biasanya tidak berdiri sendiri. Sebuah proses bisnis sering membutuhkan data dari banyak aplikasi seperti sistem user, "
        "inventori, transaksi, pembayaran, pelaporan, dan monitoring. Tanpa integrasi yang baik, data akan tersebar, proses menjadi lambat, dan perubahan sistem sulit dilakukan."
    )
    doc.add_paragraph(
        "Mata kuliah ini penting karena memperkenalkan cara membangun aplikasi yang modular, scalable, dan terintegrasi. Dengan memahami integrasi aplikasi, mahasiswa dapat "
        "merancang sistem yang lebih realistis untuk kebutuhan perusahaan, termasuk penggunaan API, GraphQL, container, database terpisah, dan message broker untuk komunikasi asynchronous."
    )
    add_heading(doc, "1.4 Tujuan Project", 2)
    for item in [
        "Membangun sistem backend modular menggunakan pendekatan microservices.",
        "Mengimplementasikan REST API untuk komunikasi antar service.",
        "Mengimplementasikan GraphQL manual menggunakan Laravel Lighthouse.",
        "Mengimplementasikan GraphQL auto-generated menggunakan Hasura.",
        "Menggunakan RabbitMQ sebagai message broker untuk pemrosesan order asynchronous.",
        "Menggunakan Docker Compose agar seluruh service dapat dijalankan secara konsisten oleh anggota kelompok.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_page_break()
    add_heading(doc, "BAB II IMPLEMENTASI PROJECT", 1)
    add_heading(doc, "2.1 Persiapan Environment", 2)
    doc.add_paragraph(
        "Environment project disiapkan menggunakan Docker Compose. Dengan pendekatan ini, seluruh service dapat dijalankan melalui satu perintah tanpa perlu konfigurasi manual "
        "di masing-masing laptop anggota. Hal ini mengurangi risiko perbedaan environment, misalnya project berjalan di satu laptop tetapi gagal di laptop lain."
    )
    add_code(doc, "docker compose up -d --build\n.\\docker_seed_all.ps1\ndocker compose ps")
    add_screenshot_placeholder(doc, "Menjalankan Docker Compose dan melihat daftar container", "Masukkan screenshot terminal yang menampilkan semua container: user-service, food-service, order-service, order-worker, PostgreSQL DB, Hasura, dan RabbitMQ.")

    add_heading(doc, "2.2 Pembuatan Microservices", 2)
    doc.add_paragraph(
        "Project terdiri dari tiga microservice utama. Setiap service merupakan aplikasi Laravel yang memiliki route REST API, schema GraphQL, resolver, model, dan database masing-masing."
    )
    add_table(
        doc,
        ["Service", "Port", "Database", "Tanggung Jawab"],
        [
            ["User Service", "8001", "user_db", "Mengelola user, login, dan riwayat order user."],
            ["Food Service", "8002", "food_db", "Mengelola menu makanan, harga, deskripsi, dan stok."],
            ["Order Service", "8003", "order_db", "Mengelola transaksi order dan integrasi ke User/Food Service."],
        ],
    )
    add_screenshot_placeholder(doc, "Struktur folder tiga Laravel service", "Masukkan screenshot Explorer/VS Code yang menunjukkan folder user-service, food-service, dan order-service.")

    add_heading(doc, "2.3 Implementasi REST API", 2)
    doc.add_paragraph(
        "REST API digunakan sebagai API layer dasar untuk komunikasi antar service. Order Service menggunakan endpoint REST dari User Service dan Food Service untuk memvalidasi data sebelum membuat order."
    )
    add_table(
        doc,
        ["Service", "Contoh Endpoint REST", "Fungsi"],
        [
            ["User Service", "GET /api/users/{id}", "Mengambil data user berdasarkan ID."],
            ["Food Service", "GET /api/foods/{id}", "Mengambil data makanan dan stok."],
            ["Order Service", "POST /api/orders", "Membuat order dan mengirim job ke RabbitMQ."],
            ["Semua Service", "GET /api/health", "Health check service."],
        ],
    )
    add_screenshot_placeholder(doc, "Health check REST API", "Masukkan screenshot terminal/Postman yang menunjukkan /api/health dari ketiga service berhasil.")

    add_heading(doc, "2.4 Implementasi GraphQL Manual dengan Laravel Lighthouse", 2)
    doc.add_paragraph(
        "Selain REST API, masing-masing service juga memiliki GraphQL manual. Implementasi ini menggunakan Laravel Lighthouse dengan file schema.graphql dan resolver khusus pada folder app/GraphQL."
    )
    add_table(
        doc,
        ["Service", "Endpoint GraphQL", "Contoh Query/Mutation"],
        [
            ["User Service", "http://localhost:8001/graphql", "users, user, login, createUser"],
            ["Food Service", "http://localhost:8002/graphql", "foods, food, createFood, deductStock"],
            ["Order Service", "http://localhost:8003/graphql", "orders, order, createOrder, retryOrder"],
        ],
    )
    add_code(doc, 'mutation { createOrder(user_id: 1, food_id: 1, quantity: 2) { success message order { id status } } }')
    add_screenshot_placeholder(doc, "Mutation createOrder melalui GraphQL manual", "Masukkan screenshot Postman request 'Order GraphQL - Create Order Async' dengan response success true dan status pending.")

    add_heading(doc, "2.5 Implementasi Hasura GraphQL", 2)
    doc.add_paragraph(
        "Hasura digunakan untuk memenuhi requirement GraphQL auto-generated. Hasura membaca tabel PostgreSQL dari user_db, food_db, dan order_db, lalu menyediakan query GraphQL otomatis untuk tabel users, foods, dan orders."
    )
    add_code(doc, "Hasura Console: http://localhost:8081/console\nAdmin secret: iae_admin")
    add_screenshot_placeholder(doc, "Hasura Console dan tabel yang ter-track", "Masukkan screenshot Hasura Console yang menunjukkan source PostgreSQL dan tabel users, foods, orders.")
    add_screenshot_placeholder(doc, "Query Hasura untuk users, foods, orders", "Masukkan screenshot hasil query Hasura yang menampilkan data users, foods, dan orders.")

    add_heading(doc, "2.6 Implementasi RabbitMQ dan Worker", 2)
    doc.add_paragraph(
        "RabbitMQ digunakan sebagai message broker. Ketika order dibuat, Order Service tidak langsung menyelesaikan seluruh proses secara synchronous. Order dibuat dengan status pending, kemudian job ProcessOrder dikirim ke queue iae_orders. Order Worker mengambil job tersebut, mengurangi stok makanan melalui Food Service, dan mengubah status order menjadi created."
    )
    add_code(doc, "docker compose logs --tail=120 order-worker")
    add_screenshot_placeholder(doc, "RabbitMQ Management UI", "Masukkan screenshot RabbitMQ UI di http://localhost:15672 yang menunjukkan queue iae_orders.")
    add_screenshot_placeholder(doc, "Log order-worker memproses job", "Masukkan screenshot log ProcessOrder RUNNING dan DONE.")

    doc.add_page_break()
    add_heading(doc, "BAB III WORKFLOW INTEGRASI DAN ARSITEKTUR SISTEM", 1)
    add_heading(doc, "3.1 Diagram Arsitektur Sistem", 2)
    doc.add_paragraph(
        "Diagram berikut menunjukkan komponen utama sistem dan bagaimana service saling terhubung dalam satu environment Docker Compose."
    )
    doc.add_picture(str(arch), width=Inches(6.4))
    add_caption(doc, "Gambar 3.1 Diagram arsitektur microservices food order")

    add_heading(doc, "3.2 Diagram Deployment Docker Compose", 2)
    doc.add_picture(str(deployment), width=Inches(6.4))
    add_caption(doc, "Gambar 3.2 Diagram deployment container Docker Compose")

    add_heading(doc, "3.3 Workflow Create Order", 2)
    doc.add_picture(str(workflow), width=Inches(6.4))
    add_caption(doc, "Gambar 3.3 Workflow integrasi create order")
    doc.add_paragraph(
        "Workflow dimulai ketika client mengirim mutation createOrder ke Order Service. Order Service memvalidasi user melalui User Service dan makanan melalui Food Service. Jika data valid, order dibuat dengan status pending. Setelah itu, job dikirim ke RabbitMQ dan diproses oleh order-worker. Worker akan memanggil Food Service untuk mengurangi stok dan memperbarui status order menjadi created."
    )

    add_heading(doc, "3.4 Tool, Service, dan Dependency", 2)
    add_table(
        doc,
        ["Komponen", "Teknologi", "Keterangan"],
        [
            ["Backend Framework", "Laravel", "Framework utama untuk tiga service."],
            ["GraphQL Manual", "Laravel Lighthouse", "Membuat schema, query, mutation, dan resolver manual."],
            ["GraphQL Auto", "Hasura", "Auto-generate GraphQL dari tabel PostgreSQL."],
            ["Database", "PostgreSQL", "Database terpisah untuk user_db, food_db, dan order_db."],
            ["Message Broker", "RabbitMQ", "Queue asynchronous untuk proses order."],
            ["Container", "Docker Compose", "Menjalankan semua service dan dependency secara konsisten."],
            ["Testing API", "Postman", "Dokumentasi dan pengujian REST, GraphQL, Hasura, RabbitMQ."],
        ],
    )

    add_heading(doc, "3.5 Alur Komunikasi Antar Service", 2)
    add_table(
        doc,
        ["Sumber", "Tujuan", "Jenis Komunikasi", "Fungsi"],
        [
            ["Client/Postman", "Order Service", "GraphQL/REST", "Membuat order."],
            ["Order Service", "User Service", "REST synchronous", "Validasi user."],
            ["Order Service", "Food Service", "REST synchronous", "Validasi food dan stok."],
            ["Order Service", "RabbitMQ", "Message queue", "Mengirim job ProcessOrder."],
            ["Order Worker", "RabbitMQ", "Message queue", "Mengambil job order."],
            ["Order Worker", "Food Service", "REST synchronous", "Mengurangi stok food."],
            ["Hasura", "PostgreSQL", "Database connection", "Membaca data untuk GraphQL auto-generated."],
        ],
    )

    add_heading(doc, "3.6 Skenario Demo Integrasi", 2)
    for item in [
        "Menjalankan semua container dengan docker compose.",
        "Melakukan health check untuk User, Food, dan Order Service.",
        "Membuka Hasura Console dan menjalankan query users, foods, dan orders.",
        "Menjalankan mutation createOrder melalui Postman ke Order GraphQL.",
        "Melihat log order-worker dan queue RabbitMQ.",
        "Kembali ke Hasura untuk memastikan order created dan stok food berkurang.",
    ]:
        doc.add_paragraph(item, style="List Number")

    doc.add_page_break()
    add_heading(doc, "BAB IV PEMBAGIAN KERJA DAN LAMPIRAN", 1)
    add_heading(doc, "4.1 Pembagian Kerja Kelompok", 2)
    add_table(
        doc,
        ["Nama Anggota", "NIM", "Tanggung Jawab"],
        [
            ["[Nama Anggota 1]", "[NIM]", "User Service, schema GraphQL user, REST user, dokumentasi."],
            ["[Nama Anggota 2]", "[NIM]", "Food Service, schema GraphQL food, stok makanan, seeder."],
            ["[Nama Anggota 3]", "[NIM]", "Order Service, RabbitMQ, Hasura, Docker Compose, integrasi antar service."],
        ],
    )

    add_heading(doc, "4.2 Repository dan Lampiran", 2)
    add_table(
        doc,
        ["Lampiran", "Link / Lokasi"],
        [
            ["Repository GitHub", "https://github.com/cacaaw/Tugas-UTS-IAE"],
            ["Postman Collection", "postman/Service-to-Service-UTS.postman_collection.json"],
            ["Hasura Console", "http://localhost:8081/console"],
            ["RabbitMQ UI", "http://localhost:15672"],
            ["Dokumentasi Docker/Hasura/RabbitMQ", "HASURA_RABBITMQ_DOCKER.md"],
            ["Video Demo", "[Isi link video demo jika ada]"],
        ],
    )
    add_heading(doc, "4.3 Catatan Pengujian", 2)
    doc.add_paragraph(
        "Pengujian dilakukan dengan menjalankan Docker Compose, melakukan seed data, memeriksa health check, menjalankan query Hasura, menjalankan mutation createOrder, dan memeriksa hasil akhir order serta stok food. Hasil pengujian menunjukkan integrasi antar service berjalan sesuai rancangan."
    )
    add_heading(doc, "4.4 Kesimpulan", 2)
    doc.add_paragraph(
        "Project ini menunjukkan penerapan konsep Integrasi Aplikasi Enterprise melalui microservices, REST API, GraphQL manual, Hasura GraphQL, Docker, PostgreSQL, dan RabbitMQ. Sistem telah memisahkan tanggung jawab antar service dan memperlihatkan alur integrasi synchronous maupun asynchronous. Dengan demikian, project ini memenuhi fokus pembelajaran mengenai pembangunan sistem enterprise yang modular dan terintegrasi."
    )

    add_heading(doc, "Lampiran A - Checklist Screenshot", 1)
    for item in [
        "Screenshot docker compose ps.",
        "Screenshot health check tiga service.",
        "Screenshot Hasura Console dan tabel users, foods, orders.",
        "Screenshot query Hasura users/foods/orders.",
        "Screenshot Postman GraphQL createOrder.",
        "Screenshot RabbitMQ queue iae_orders.",
        "Screenshot log order-worker ProcessOrder DONE.",
        "Screenshot hasil akhir order created dan stok food berkurang.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    add_heading(doc, "Lampiran B - Prompt Jika Ingin Memperpanjang Narasi", 1)
    add_code(
        doc,
        "Tolong kembangkan bagian [nama subbab] untuk laporan tugas Integrasi Aplikasi Enterprise. "
        "Konteks project: sistem Food Order berbasis microservices dengan Laravel, PostgreSQL, Hasura, RabbitMQ, Docker Compose. "
        "Gunakan gaya bahasa akademik bahasa Indonesia, jelaskan hubungan dengan integrasi aplikasi enterprise, dan hindari klaim yang tidak ada di project."
    )

    doc.save(OUT_DOCX)
    return OUT_DOCX


if __name__ == "__main__":
    output = build_doc()
    print(output)
