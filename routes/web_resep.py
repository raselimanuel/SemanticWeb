"""Route fitur resep, bahan, dan teknik masak (pemilik: Russell).

Memakai kueri kompetensi (CQ) milik Aldias di queries/cq/.
"""
from flask import Blueprint, redirect, render_template, request, url_for

from core import graph, helpers, sparql
from core.graph import K

bp = Blueprint("web_resep", __name__)

FITUR = [
    {
        "judul": "Resep yang memakai bahan",
        "deskripsi": "Cari resep yang memakai suatu bahan secara langsung (tanpa reasoning).",
        "endpoint": "web_resep.resep_per_bahan",
        "pilihan": "Bahan",
        "param": "id",
        "inferensi": False,
        "urutan": 10,
        "pemilik": "Russell",
    },
    {
        "judul": "Bahan langsung resep",
        "deskripsi": "Daftar bahan yang tertulis langsung pada resep di file .owl (tanpa reasoning).",
        "endpoint": "web_resep.bahan_resep",
        "pilihan": "Resep",
        "param": "id",
        "inferensi": False,
        "urutan": 20,
        "pemilik": "Russell",
    },
    {
        "judul": "Bahan resep (dengan inferensi)",
        "deskripsi": "Bahan langsung maupun tidak langsung lewat bahan olahan (transitif mengandung).",
        "endpoint": "web_resep.bahan_resep_inferensi",
        "pilihan": "Resep",
        "param": "id",
        "inferensi": True,
        "urutan": 30,
        "pemilik": "Russell",
    },
    {
        "judul": "Resep per teknik masak",
        "deskripsi": "Daftar resep berdasarkan teknik masaknya lewat properti invers diterapkanPada.",
        "endpoint": "web_resep.resep_per_teknik",
        "pilihan": "TeknikMasak",
        "param": "id",
        "inferensi": True,
        "urutan": 40,
        "pemilik": "Russell",
    },
]


@bp.route("/resep-per-bahan")
def resep_per_bahan():
    bahan = helpers.entitas_dari_input(request.args.get("id"), kelas="Bahan")
    if bahan is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq01_resep_per_bahan", inferensi=False, bahan=bahan)
    baris_berstatus = [{"nilai": b["resep"], "inferensi": False} for b in hasil.baris]
    nama_bahan = helpers.label(bahan)
    return render_template(
        "web/hasil_resep.html",
        judul=f"Resep yang memakai {nama_bahan}",
        keterangan=(
            "Hanya fakta eksplisit di file .owl (tanpa reasoning). "
            "Resep yang memakai bahan ini lewat bahan olahan belum muncul di sini."
        ),
        ringkas_judul="Mode tanpa reasoning",
        ringkas_isi=(
            f"Menampilkan resep yang langsung mencantumkan {nama_bahan} di file .owl "
            "(resep yang memakainya lewat bahan olahan belum ikut tampil)."
        ),
        tautan_banding={
            "url": url_for("web_perbandingan.perbandingan", cq="cq1", param=helpers.local_name(bahan)),
            "label": f"Bandingkan hasil {nama_bahan} dengan reasoning OWL 2 RL →",
        },
        label_kolom="Resep",
        baris_berstatus=baris_berstatus,
        jml_inferensi=0,
        integrasi=[
            {"peran": "Ontologi & Inti (Gibran)", "ket": "graf asli data/kuliner_manado.owl di core/graph.py, validasi input core/helpers.py, dan eksekusi core/sparql.py."},
            {"peran": "Kueri SPARQL (Aldias)", "ket": "kueri CQ1 (queries/cq/cq01_resep_per_bahan.rq) dijalankan pada graf tanpa reasoning."},
            {"peran": "Antarmuka Web (Russell)", "ket": "route /resep-per-bahan di routes/web_resep.py yang menampilkan hasil serta menautkan tiap resep ke /entitas/<id> (Gibran)."},
        ],
        hasil=hasil,
    )


@bp.route("/bahan-resep")
def bahan_resep():
    resep = helpers.entitas_dari_input(request.args.get("id"), kelas="Resep")
    if resep is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq02_bahan_per_resep", inferensi=False, resep=resep)
    baris_berstatus = [{"nilai": b["bahan"], "inferensi": False} for b in hasil.baris]
    nama_resep = helpers.label(resep)
    return render_template(
        "web/hasil_resep.html",
        judul=f"Bahan langsung untuk {nama_resep}",
        keterangan=(
            "Hanya bahan yang tertulis langsung pada resep di file .owl "
            "(tanpa reasoning OWL 2 RL)."
        ),
        ringkas_judul="Mode tanpa reasoning",
        ringkas_isi=(
            f"Hanya bahan utama yang tertulis langsung pada {nama_resep} di file .owl; "
            "bahan penyusun di dalam bahan olahan belum diuraikan."
        ),
        tautan_banding={
            "url": url_for("web_resep.bahan_resep_inferensi", id=helpers.local_name(resep)),
            "label": f"Lihat semua bahan {nama_resep} dengan inferensi →",
        },
        label_kolom="Bahan",
        baris_berstatus=baris_berstatus,
        jml_inferensi=0,
        integrasi=[
            {"peran": "Ontologi & Inti (Gibran)", "ket": "graf asli data/kuliner_manado.owl di core/graph.py, validasi core/helpers.py, dan eksekusi core/sparql.py."},
            {"peran": "Kueri SPARQL (Aldias)", "ket": "kueri CQ2 (queries/cq/cq02_bahan_per_resep.rq) dijalankan tanpa reasoning (inferensi=False)."},
            {"peran": "Antarmuka Web (Russell)", "ket": "route /bahan-resep di routes/web_resep.py untuk menampilkan bahan langsung resep dan tautan ke versi inferensi."},
        ],
        hasil=hasil,
    )


@bp.route("/bahan-resep/inferensi")
def bahan_resep_inferensi():
    resep = helpers.entitas_dari_input(request.args.get("id"), kelas="Resep")
    if resep is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq02_bahan_per_resep", inferensi=True, resep=resep)
    baris_berstatus = [
        {
            "nilai": b["bahan"],
            "inferensi": graph.adalah_inferensi(resep, K.mengandung, b["bahan"]),
        }
        for b in hasil.baris
    ]
    jml_inferensi = sum(1 for b in baris_berstatus if b["inferensi"])
    nama_resep = helpers.label(resep)
    return render_template(
        "web/hasil_resep.html",
        judul=f"Semua bahan untuk {nama_resep} (dengan inferensi)",
        keterangan=(
            "Mencakup bahan langsung dan bahan tidak langsung (lewat bahan olahan) "
            "hasil inferensi sifat transitif properti mengandung."
        ),
        ringkas_judul="Aksioma owl:TransitiveProperty (mengandung)",
        ringkas_isi=(
            "Bahan olahan diuraikan otomatis hingga bahan dasarnya (disorot jingga); "
            "berguna untuk mengetahui kandungan lengkap termasuk pengecekan alergi/pantangan."
        ),
        tautan_banding={
            "url": url_for("web_resep.bahan_resep", id=helpers.local_name(resep)),
            "label": f"← Lihat bahan langsung {nama_resep} (tanpa reasoning)",
        },
        label_kolom="Bahan",
        baris_berstatus=baris_berstatus,
        jml_inferensi=jml_inferensi,
        integrasi=[
            {"peran": "Ontologi & Reasoning (Gibran)", "ket": "aksioma transitif mengandung di data/kuliner_manado.owl, graf inferensi OWL 2 RL, dan penandaan core.graph.adalah_inferensi()."},
            {"peran": "Kueri SPARQL (Aldias)", "ket": "kueri CQ2 (queries/cq/cq02_bahan_per_resep.rq) dijalankan dengan reasoning (inferensi=True)."},
            {"peran": "Antarmuka Web (Russell)", "ket": "route /bahan-resep/inferensi di routes/web_resep.py yang menyorot bahan hasil inferensi dengan warna dan lencana khusus."},
        ],
        hasil=hasil,
    )


@bp.route("/resep-per-teknik")
def resep_per_teknik():
    teknik = helpers.entitas_dari_input(request.args.get("id"), kelas="TeknikMasak")
    if teknik is None:
        return redirect(url_for("utama.index"))
    hasil = sparql.jalankan("cq/cq04_resep_per_teknik", inferensi=True, teknik=teknik)
    baris_berstatus = [
        {
            "nilai": b["resep"],
            "inferensi": graph.adalah_inferensi(teknik, K.diterapkanPada, b["resep"]),
        }
        for b in hasil.baris
    ]
    jml_inferensi = sum(1 for b in baris_berstatus if b["inferensi"])
    nama_teknik = helpers.label(teknik)
    return render_template(
        "web/hasil_resep.html",
        judul=f"Resep dengan teknik masak {nama_teknik}",
        keterangan=(
            "Diperoleh melalui properti invers diterapkanPada "
            "(kebalikan dari dimasakDengan) hasil reasoning OWL 2 RL."
        ),
        ringkas_judul="Aksioma owl:inverseOf (diterapkanPada)",
        ringkas_isi=(
            "File .owl hanya mencatat arah Resep dimasakDengan TeknikMasak; "
            f"reasoner menurunkan arah kebalikannya sehingga resep teknik {nama_teknik} dapat ditemukan."
        ),
        tautan_banding={
            "url": url_for("web_perbandingan.perbandingan", cq="cq4", param=helpers.local_name(teknik)),
            "label": f"Lihat perbandingan {nama_teknik} tanpa vs dengan reasoning →",
        },
        label_kolom="Resep",
        baris_berstatus=baris_berstatus,
        jml_inferensi=jml_inferensi,
        integrasi=[
            {"peran": "Ontologi & Reasoning (Gibran)", "ket": "aksioma invers diterapkanPada (owl:inverseOf dimasakDengan) di data/kuliner_manado.owl dan graf inferensi OWL 2 RL di core/graph.py."},
            {"peran": "Kueri SPARQL (Aldias)", "ket": "kueri CQ4 (queries/cq/cq04_resep_per_teknik.rq) memakai relasi invers diterapkanPada."},
            {"peran": "Antarmuka Web (Russell)", "ket": "route /resep-per-teknik di routes/web_resep.py yang menampilkan daftar resep dan menautkannya ke /entitas/<id> (Gibran)."},
        ],
        hasil=hasil,
    )
