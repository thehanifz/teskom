"""
create_templates.py
Generate semua 6 template DOCX testcomm:
  - cc_tdm_ot.docx / cc_tdm_t.docx
  - cc_ip_ot.docx  / cc_ip_t.docx
  - df_ot.docx     / df_t.docx

Semua tag Jinja2 ditulis dalam SATU RUN agar tidak terpecah oleh Word.
Foto multi pakai {%p for %} loop.
"""

from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_DIR = "templates/docx"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ══════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════

def set_page_margin(doc, top=20, bottom=20, left=25, right=25):
    s = doc.sections[0]
    s.top_margin    = Mm(top)
    s.bottom_margin = Mm(bottom)
    s.left_margin   = Mm(left)
    s.right_margin  = Mm(right)

def set_cell_bg(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"),  "clear")
    tcPr.append(shd)

def set_widths(table, widths_mm):
    for row in table.rows:
        for i, w in enumerate(widths_mm):
            if i < len(row.cells):
                row.cells[i].width = Mm(w)

def add_run(para, text, bold=False, size=10, color=None, italic=False):
    run = para.add_run(text)
    run.bold      = bold
    run.italic    = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return run

def col_header(cell, text, bg="1F4E79"):
    cell.text = ""
    run = cell.paragraphs[0].add_run(text)
    run.bold = True
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string("FFFFFF")
    cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_bg(cell, bg)

def section_title(doc, num, text):
    p   = doc.add_paragraph()
    run = p.add_run(f"{num}.  {text}")
    run.bold      = True
    run.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(4)

def sub_title(doc, letter, text):
    p   = doc.add_paragraph(style="List Paragraph")
    run = p.add_run(f"{letter}.  {text}")
    run.bold      = True
    run.font.size = Pt(10)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(4)

def cell_tag(cell, tag, align=WD_ALIGN_PARAGRAPH.CENTER):
    """Tulis tag Jinja2 dalam SATU RUN di sel tabel."""
    cell.text = ""
    run = cell.paragraphs[0].add_run(tag)
    run.font.size = Pt(10)
    cell.paragraphs[0].alignment = align

def para_tag(doc, tag, size=10, align=WD_ALIGN_PARAGRAPH.LEFT):
    """Tulis tag Jinja2 dalam SATU RUN di paragraf."""
    p   = doc.add_paragraph()
    p.alignment = align
    run = p.add_run(tag)
    run.font.size = Pt(size)
    return p


# ══════════════════════════════════════════════════════
# BAI — Berita Acara Instalasi
# ══════════════════════════════════════════════════════

def bai_title(doc):
    p   = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Berita Acara Instalasi – Aktivasi (BAI – BAA)")
    run.bold      = True
    run.font.size = Pt(12)
    p.paragraph_format.space_after = Pt(10)

def bai_opening(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    # Satu run per bagian teks + tag agar tidak terpecah
    p.add_run("Pada Hari ini ").font.size = Pt(10)
    r = p.add_run("{{ hari }}"); r.bold = True; r.font.size = Pt(10)
    p.add_run("  Tanggal ").font.size = Pt(10)
    r = p.add_run("{{ tgl }}"); r.bold = True; r.font.size = Pt(10)
    p.add_run("  Bulan ").font.size = Pt(10)
    r = p.add_run("{{ bln }}"); r.bold = True; r.font.size = Pt(10)
    p.add_run("  Tahun ").font.size = Pt(10)
    r = p.add_run("{{ thn }}"); r.bold = True; r.font.size = Pt(10)
    p.add_run(" telah dilakukan pekerjaan Aktivasi layanan ").font.size = Pt(10)
    r = p.add_run("{{ nama_layanan }}"); r.bold = True; r.font.size = Pt(10)
    p.add_run(" dengan hasil BAIK, Adapun spesifikasi sebagai berikut :").font.size = Pt(10)

def bai_spesifikasi(doc, is_ot, jenis):
    tbl = doc.add_table(rows=0, cols=3)
    tbl.style = "Table Grid"

    rows_data = [
        ("Nama Pelanggan",    "{{ user }}"),
        ("No. PA",            "{{ no_pa }}"),
        ("Nama Layanan",      "{{ nama_layanan }}"),
        ("Service ID",        "{{ sid }}"),
        ("Bandwidth",         "{{ bandwidth }}"),
        ("No Surat Permohonan", "{{ no_surat }}"),
        ("Tanggal Surat",     "{{ tgl_surat }}"),
        ("Alamat/Lokasi Terminating", "{{ nama_t }}"),
        ("Nama Perangkat & SN",       "{{ perangkat_t }}"),
        ("Kanal/Port",        "{{ kanal_t }}"),
    ]

    if is_ot:
        rows_data += [
            ("Alamat/Lokasi Originating", "{{ nama_o }}"),
            ("Nama Perangkat & SN",       "{{ perangkat_o }}"),
            ("Kanal/Port",                "{{ kanal_o }}"),
        ]

    if jenis == "CC_IP":
        rows_data.insert(4, ("Interface", "{{ interface }}"))

    if jenis == "DARK_FIBER":
        rows_data.append(("Jarak OTDR", "{{ jarak_otdr }}"))

    for label, tag in rows_data:
        row = tbl.add_row()
        row.cells[0].text = label
        row.cells[1].text = ":"
        # Tag dalam satu run
        row.cells[2].text = ""
        row.cells[2].paragraphs[0].add_run(tag).font.size = Pt(10)
        for cell in row.cells:
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(10)

    set_widths(tbl, [65, 5, 100])

def bai_pelanggan(doc):
    doc.add_paragraph()
    p = doc.add_paragraph()
    add_run(p, "Yang Diwakili oleh Pelanggan", bold=True, size=10)
    for label in ["Nama", "Jabatan", "Alamat Kantor", "Nomor Telp/Hp, Email"]:
        p2 = doc.add_paragraph()
        add_run(p2, f"{label}\t: …………………………………..") 

def bai_perwakilan(doc):
    doc.add_paragraph()
    p = doc.add_paragraph()
    add_run(p, "Dan Penyedia Layanan PT Indonesia Comnets Plus", bold=True, size=10)
    p2 = doc.add_paragraph()
    p2.add_run("Nama Project Manager\t: ").font.size = Pt(10)
    p2.add_run("{{ project_team }}").font.size = Pt(10)

def bai_penutup(doc):
    doc.add_paragraph()
    p = doc.add_paragraph()
    add_run(p,
        "Demikian Berita Acara ini dibuat dalam rangkap 2 (dua) asli, yang sama bunyinya "
        "dan mempunyai kekuatan Hukum yang sama setelah ditanda tangani kedua belah pihak.",
        size=10)
    doc.add_paragraph()

def bai_ttd(doc):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.style = "Table Grid"
    col_header(tbl.cell(0,0), "Pelanggan",                  "2E75B6")
    col_header(tbl.cell(0,1), "PT. Indonesia Comnets Plus", "1F4E79")
    tbl.cell(1,0).text = "(\t\t\t\t\t)"
    tbl.cell(1,1).text = ""
    tbl.cell(1,1).paragraphs[0].add_run("( {{ project_team }} )").font.size = Pt(10)
    for i in range(2):
        tbl.cell(1,i).paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_widths(tbl, [85, 85])


# ══════════════════════════════════════════════════════
# DATA INSTALASI
# ══════════════════════════════════════════════════════

def data_instalasi(doc):
    section_title(doc, "1", "DATA INSTALASI")
    tbl = doc.add_table(rows=3, cols=6)
    tbl.style = "Table Grid"

    data = [
        [("Tanggal Instalasi", "{{ tgl }} {{ bln }} {{ thn }}"),
         ("Tanggal Testcomm",  "{{ tgl }} {{ bln }} {{ thn }}")],
        [("No Project Activation", "{{ no_pa }}"),
         ("Nama Pelanggan",        "{{ user }}")],
        [("Project Team Leader", "{{ project_team }}"),
         ("Vendor Instalasi",    "{{ vendor_instalasi }}")],
    ]
    for r_idx, row_data in enumerate(data):
        for c_idx, (label, tag) in enumerate(row_data):
            tbl.cell(r_idx, c_idx*3+0).text = label
            tbl.cell(r_idx, c_idx*3+1).text = ":"
            tbl.cell(r_idx, c_idx*3+2).text = ""
            tbl.cell(r_idx, c_idx*3+2).paragraphs[0].add_run(tag).font.size = Pt(9)
            for cell in [tbl.cell(r_idx, c_idx*3+0), tbl.cell(r_idx, c_idx*3+1)]:
                for run in cell.paragraphs[0].runs:
                    run.font.size = Pt(9)

    set_widths(tbl, [38,4,42,38,4,44])


# ══════════════════════════════════════════════════════
# INSTALASI PERANGKAT
# ══════════════════════════════════════════════════════

def instalasi_perangkat(doc):
    section_title(doc, "2", "INSTALASI PERANGKAT")
    tbl = doc.add_table(rows=0, cols=4)
    tbl.style = "Table Grid"

    def hdr_row():
        row = tbl.add_row()
        row.cells[0].text = "ITEM"
        row.cells[1].merge(row.cells[2]).text = "Hasil (OK/NOK)"
        row.cells[3].text = "CATATAN"
        for cell in row.cells:
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in cell.paragraphs[0].runs:
                run.bold = True; run.font.size = Pt(9)
            set_cell_bg(cell, "D9D9D9")

    def sub_hdr():
        row = tbl.add_row()
        row.cells[1].text = "POP"; row.cells[2].text = "CUST"
        for i in [1,2]:
            row.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in row.cells[i].paragraphs[0].runs:
                run.bold = True; run.font.size = Pt(9)

    def grp(text):
        row = tbl.add_row()
        row.cells[0].merge(row.cells[3]).text = text
        for run in tbl.rows[-1].cells[0].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)
        set_cell_bg(tbl.rows[-1].cells[0], "F2F2F2")

    def item(text, pop="", cust=""):
        row = tbl.add_row()
        row.cells[0].text = text
        row.cells[1].text = pop; row.cells[2].text = cust
        for i in [1,2]:
            row.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for cell in row.cells:
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(9)

    hdr_row(); sub_hdr()
    grp("Pemasangan Perangkat")
    item("1.  Pemasangan/mounting di rak")
    item("2.  Pemasangan Grounding")
    item("3.  Label Perangkat")
    grp("Pemasangan Power")
    item("1.  Menggunakan DC supply")
    item("2.  Menggunakan source AC output Inverter")
    item("3.  Instalasi kabel power dari perangkat ke DC-DB / AC-DB / AC outled")
    item("4.  Label (pada port perangkat & DCDB/ACDB/AC outled)")
    grp("Pemasangan Patchcord Optik")
    item("1.  Instalasi Dilengkapi dengan pengaman (flexible spiral)", "ok","ok")
    item("2.  Instalasi Patchcord dari perangkat ke OTB/ODF", "ok","ok")
    item("3.  Spare di gulung rapi", "ok","ok")
    item("4.  Label (di sisi perangkat → OTB/ODF dan nomor core)", "ok","ok")
    item("5.  Label (di sisi OTB/ODF → perangkat dan far end)", "ok","ok")
    item("6.  Core di ODF")
    set_widths(tbl, [100,15,15,40])


# ══════════════════════════════════════════════════════
# HASIL PENGETESAN — per jenis layanan
# ══════════════════════════════════════════════════════

def hasil_cc_tdm(doc):
    section_title(doc, "3", "HASIL PENGETESAN DAN PENGUKURAN")
    sub_title(doc, "a", "POP - USER")
    tbl = doc.add_table(rows=0, cols=5)
    tbl.style = "Table Grid"

    rh = tbl.add_row()
    for i, h in enumerate(["Pengetesan","Nilai Acuan / Minimal","Hasil Test","","CATATAN"]):
        rh.cells[i].text = h
        rh.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in rh.cells[i].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)
        set_cell_bg(rh.cells[i], "D9D9D9")

    rs = tbl.add_row()
    rs.cells[2].text = "OK"; rs.cells[3].text = "NOK"
    for i in [2,3]:
        rs.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in rs.cells[i].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)

    def grp(text):
        row = tbl.add_row()
        row.cells[0].merge(row.cells[4]).text = text
        for run in tbl.rows[-1].cells[0].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)
        set_cell_bg(tbl.rows[-1].cells[0], "F2F2F2")

    def item(name, acuan="", ok="-", nok="-", note=""):
        row = tbl.add_row()
        row.cells[0].text = name; row.cells[1].text = acuan
        row.cells[2].text = ok;   row.cells[3].text = nok
        row.cells[4].text = note
        for i in [2,3]:
            row.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for cell in row.cells:
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(9)

    grp("CLEAR CHANNEL")
    item("Bit Error Rate (BER)")
    item("Error Second (ES)",           "0%")
    item("Severely Error Second (SES)", "0%")
    set_widths(tbl, [55,40,15,15,45])

    doc.add_paragraph()
    sub_title(doc, "b", "Fiber Optic")
    tbl2 = doc.add_table(rows=0, cols=4)
    tbl2.style = "Table Grid"

    rh2 = tbl2.add_row()
    rh2.cells[0].text = "Pengukuran"
    rh2.cells[1].merge(rh2.cells[2]).text = "Hasil"
    rh2.cells[3].text = "CATATAN"
    for cell in rh2.cells:
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cell.paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)
        set_cell_bg(cell, "D9D9D9")

    rs2 = tbl2.add_row()
    rs2.cells[1].text = "POP"; rs2.cells[2].text = "CUST"
    for i in [1,2]:
        rs2.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in rs2.cells[i].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)

    for name in ["Optical Power Meter (dbm)", "Jarak OTDR (m)"]:
        row = tbl2.add_row()
        row.cells[0].text = name
        row.cells[1].text = "ok"; row.cells[2].text = "ok"
        for i in [1,2]:
            row.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for cell in row.cells:
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(9)
    set_widths(tbl2, [80,20,20,50])

def hasil_cc_ip(doc):
    section_title(doc, "3", "HASIL PENGETESAN DAN PENGUKURAN")
    sub_title(doc, "a", "POP - USER")
    tbl = doc.add_table(rows=0, cols=5)
    tbl.style = "Table Grid"

    rh = tbl.add_row()
    for i, h in enumerate(["Pengetesan","Nilai Acuan / Minimal","Hasil Test","","CATATAN"]):
        rh.cells[i].text = h
        rh.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in rh.cells[i].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)
        set_cell_bg(rh.cells[i], "D9D9D9")

    rs = tbl.add_row()
    rs.cells[2].text = "OK"; rs.cells[3].text = "NOK"
    for i in [2,3]:
        rs.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in rs.cells[i].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)

    def grp(text):
        row = tbl.add_row()
        row.cells[0].merge(row.cells[4]).text = text
        for run in tbl.rows[-1].cells[0].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)
        set_cell_bg(tbl.rows[-1].cells[0], "F2F2F2")

    def item(name, acuan="", note=""):
        row = tbl.add_row()
        row.cells[0].text = name; row.cells[1].text = acuan
        row.cells[2].text = "-";  row.cells[3].text = "-"
        row.cells[4].text = note
        for i in [2,3]:
            row.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for cell in row.cells:
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(9)

    grp("IPVPN")
    item("Ping test",       "100% atau 0% loss")
    item("Response Time",   "<250 ms (average <100ms)")
    item("Throughput",      "90%")
    item("Paket Loss",      "<1%")
    grp("METRONET")
    item("Delay atau Latency", "<10ms", "Masing-masing kanal 15 menit")
    item("Throughput",         "90% dari bandwidth")
    grp("INTERNET")
    item("Round Trip",         "<10ms (max)", "32 bytes ke POP via Ping standar")
    set_widths(tbl, [55,40,15,15,45])

def hasil_dark_fiber(doc):
    section_title(doc, "3", "HASIL PENGETESAN DAN PENGUKURAN")
    sub_title(doc, "a", "POP - USER")
    tbl = doc.add_table(rows=0, cols=4)
    tbl.style = "Table Grid"

    rh = tbl.add_row()
    rh.cells[0].text = "Pengukuran"
    rh.cells[1].merge(rh.cells[2]).text = "Hasil"
    rh.cells[3].text = "CATATAN"
    for cell in rh.cells:
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cell.paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)
        set_cell_bg(cell, "D9D9D9")

    rs = tbl.add_row()
    rs.cells[1].text = "POP"; rs.cells[2].text = "CUST"
    for i in [1,2]:
        rs.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in rs.cells[i].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)

    for name, note in [
        ("Optical Power Meter (dbm)", ""),
        ("Jarak OTDR (m)", "{{ jarak_otdr }}"),
    ]:
        row = tbl.add_row()
        row.cells[0].text = name
        row.cells[1].text = "ok"; row.cells[2].text = "ok"
        row.cells[3].text = ""
        row.cells[3].paragraphs[0].add_run(note).font.size = Pt(9)
        for i in [1,2]:
            row.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for cell in row.cells[:3]:
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(9)
    set_widths(tbl, [80,20,20,50])


# ══════════════════════════════════════════════════════
# LOKAL ALARM
# ══════════════════════════════════════════════════════

def lokal_alarm(doc):
    section_title(doc, "4", "LOKAL ALARM PERANGKAT")
    tbl = doc.add_table(rows=0, cols=4)
    tbl.style = "Table Grid"

    rh = tbl.add_row()
    rh.cells[0].text = "Pengukuran"
    rh.cells[1].merge(rh.cells[2]).text = "Hasil"
    rh.cells[3].text = "CATATAN"
    for cell in rh.cells:
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cell.paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)
        set_cell_bg(cell, "D9D9D9")

    rs = tbl.add_row()
    rs.cells[1].text = "POP"; rs.cells[2].text = "CUST"
    for i in [1,2]:
        rs.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in rs.cells[i].paragraphs[0].runs:
            run.bold = True; run.font.size = Pt(9)

    for name in ["Power","Optical","Ethernet (*IP & Media converter)",
                 "Speed (*IP & Media converter)","Duplex (*IP & Media converter)"]:
        row = tbl.add_row()
        row.cells[0].text = name
        row.cells[1].text = "ok"; row.cells[2].text = "ok"
        for i in [1,2]:
            row.cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for cell in row.cells:
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(9)
    set_widths(tbl, [80,20,20,50])


# ══════════════════════════════════════════════════════
# LAMPIRAN FOTO
# ══════════════════════════════════════════════════════

def lampiran_asplan(doc):
    """Foto As-Plan — {%p for %} loop, 3 paragraf terpisah."""
    sub_title(doc, "a", "Foto As-Plan")
    doc.add_paragraph().add_run("{%p for img in foto_asplan %}").font.size = Pt(10)
    doc.add_paragraph().add_run("{{ img }}").font.size = Pt(10)
    doc.add_paragraph().add_run("{%p endfor %}").font.size = Pt(10)
    doc.add_paragraph()

def lampiran_bert(doc, is_ot):
    """Foto BERT — multiple upload, {%p for %} loop, 3 paragraf terpisah."""
    sub_title(doc, "b", "Hasil BERT")
    doc.add_paragraph().add_run("{%p for img in foto_bert %}").font.size = Pt(10)
    doc.add_paragraph().add_run("{{ img }}").font.size = Pt(10)
    doc.add_paragraph().add_run("{%p endfor %}").font.size = Pt(10)
    doc.add_paragraph()

def lampiran_ip(doc):
    """Foto Ping & Speedtest — single per foto."""
    sub_title(doc, "b", "Hasil Ping & Speedtest")
    tbl = doc.add_table(rows=2, cols=2)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_header(tbl.cell(0,0), "Ping + IP Config", "1F4E79")
    col_header(tbl.cell(0,1), "Speedtest / TFGen", "2E75B6")
    cell_tag(tbl.cell(1,0), "{{ foto_ping }}")
    cell_tag(tbl.cell(1,1), "{{ foto_speedtest }}")
    set_widths(tbl, [85,85])
    doc.add_paragraph()

def lampiran_otdr(doc):
    """Foto OTDR — multiple upload, {%p for %} loop, 3 paragraf di dalam sel."""
    sub_title(doc, "b", "Hasil OTDR / OPM")
    tbl = doc.add_table(rows=1, cols=1)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    # Paragraf pertama sudah ada di cell, pakai langsung
    cell.paragraphs[0].add_run("{%p for img in foto_otdr %}").font.size = Pt(10)
    # Tambah paragraf 2 dan 3 di dalam sel yang sama
    p2 = cell.add_paragraph()
    p2.add_run("{{ img }}").font.size = Pt(10)
    p3 = cell.add_paragraph()
    p3.add_run("{%p endfor %}").font.size = Pt(10)
    set_widths(tbl, [170])
    doc.add_paragraph()

def lampiran_dokumentasi(doc, is_ot):
    """Foto dokumentasi perangkat & label."""
    label = "c" if True else "b"  # selalu c karena a=asplan, b=hasil test
    sub_title(doc, "c", "Dokumentasi Perangkat dan Label")
    tbl = doc.add_table(rows=0, cols=2)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    def foto_rows(suffix, label_loc):
        rh = tbl.add_row()
        col_header(rh.cells[0], f"Sisi PLN — {label_loc}", "2E75B6")
        col_header(rh.cells[1], f"Sisi Iconplus — {label_loc}", "1F4E79")
        for field, col in [
            (f"foto_rack_pln_{suffix}",      0),
            (f"foto_rack_icp_{suffix}",      1),
            (f"foto_perangkat_pln_{suffix}", 0),
            (f"foto_perangkat_icp_{suffix}", 1),
            (f"foto_label_pln_{suffix}",     0),
            (f"foto_label_icp_{suffix}",     1),
        ]:
            pass  # pakai pendekatan row per pasang

        pairs = [
            (f"foto_rack_pln_{suffix}",      f"foto_rack_icp_{suffix}",      "Full Rack"),
            (f"foto_perangkat_pln_{suffix}",  f"foto_perangkat_icp_{suffix}", "Perangkat"),
            (f"foto_label_pln_{suffix}",      f"foto_label_icp_{suffix}",     "Label Kabel"),
        ]
        for field_l, field_r, lbl in pairs:
            rl = tbl.add_row()
            rl.cells[0].text = lbl; rl.cells[1].text = lbl
            for cell in rl.cells:
                cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in cell.paragraphs[0].runs:
                    run.bold = True; run.font.size = Pt(9)
                set_cell_bg(cell, "D6E4F0")
            rp = tbl.add_row()
            cell_tag(rp.cells[0], f"{{{{ {field_l} }}}}")
            cell_tag(rp.cells[1], f"{{{{ {field_r} }}}}")

    foto_rows("t", "Terminating")
    if is_ot:
        foto_rows("o", "Originating")

    set_widths(tbl, [85,85])


# ══════════════════════════════════════════════════════
# CREATE TEMPLATE — main builder
# ══════════════════════════════════════════════════════

def create_template(jenis: str, is_ot: bool):
    """
    jenis : "CC_TDM" | "CC_IP" | "DARK_FIBER"
    is_ot : True = OT, False = T
    """
    doc = Document()
    set_page_margin(doc)

    # ── BAI ──
    bai_title(doc)
    bai_opening(doc)
    bai_spesifikasi(doc, is_ot, jenis)
    bai_pelanggan(doc)
    bai_perwakilan(doc)
    bai_penutup(doc)
    bai_ttd(doc)

    doc.add_page_break()

    # ── Hasil Testcomm Header ──
    for text, size in [("PT. INDONESIA COMNETS PLUS", 12),
                       ("HASIL TEST DAN COMMISSIONING", 11)]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.bold = True; run.font.size = Pt(size)
    doc.add_paragraph()

    # ── Section 1 & 2 ──
    data_instalasi(doc)
    doc.add_paragraph()
    instalasi_perangkat(doc)
    doc.add_paragraph()

    # ── Section 3: Hasil Pengetesan ──
    if jenis == "CC_TDM":
        hasil_cc_tdm(doc)
    elif jenis == "CC_IP":
        hasil_cc_ip(doc)
    elif jenis == "DARK_FIBER":
        hasil_dark_fiber(doc)

    doc.add_paragraph()
    lokal_alarm(doc)

    doc.add_page_break()

    # ── Section 5: Lampiran Foto ──
    section_title(doc, "5", "LAMPIRAN HASIL PENGETESAN (DOKUMENTASI)")
    lampiran_asplan(doc)

    if jenis == "CC_TDM":
        lampiran_bert(doc, is_ot)
    elif jenis == "CC_IP":
        lampiran_ip(doc)
    elif jenis == "DARK_FIBER":
        lampiran_otdr(doc)

    lampiran_dokumentasi(doc, is_ot)

    # ── Simpan ──
    tipe_str = "ot" if is_ot else "t"
    jenis_map = {"CC_TDM": "cc_tdm", "CC_IP": "cc_ip", "DARK_FIBER": "df"}
    filename = f"{jenis_map[jenis]}_{tipe_str}.docx"
    path = os.path.join(OUTPUT_DIR, filename)
    doc.save(path)
    print(f"✅ {path}")


if __name__ == "__main__":
    for jenis in ["CC_TDM", "CC_IP", "DARK_FIBER"]:
        for is_ot in [True, False]:
            create_template(jenis, is_ot)
    print("\n✅ Semua 6 template berhasil dibuat!")