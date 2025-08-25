import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import csv
import datetime
import numpy as np

# === Fuzzy Logic Module ===
try:
    import skfuzzy as fuzz
    from skfuzzy import control as ctrl
    FUZZY_AVAILABLE = True
except ImportError:
    FUZZY_AVAILABLE = False
    print("Warning: scikit-fuzzy not installed. Using simple rule-based system.")

def setup_fuzzy_system():
    """Setup fuzzy logic system if scikit-fuzzy is available"""
    if not FUZZY_AVAILABLE:
        return None
    
    # Input variables
    kemampuan = ctrl.Antecedent(np.arange(0, 101, 1), 'kemampuan')
    minat = ctrl.Antecedent(np.arange(0, 11, 1), 'minat')
    nilai = ctrl.Antecedent(np.arange(0, 101, 1), 'nilai')
    
    # Output variable
    kebutuhan = ctrl.Consequent(np.arange(0, 101, 1), 'kebutuhan')

    # Membership functions for kemampuan (ability)
    kemampuan['kurang'] = fuzz.trimf(kemampuan.universe, [0, 0, 50])
    kemampuan['sedang'] = fuzz.trimf(kemampuan.universe, [30, 50, 70])
    kemampuan['baik'] = fuzz.trimf(kemampuan.universe, [60, 100, 100])

    # Membership functions for minat (interest)
    minat['rendah'] = fuzz.trimf(minat.universe, [0, 0, 5])
    minat['cukup'] = fuzz.trimf(minat.universe, [3, 5, 7])
    minat['tinggi'] = fuzz.trimf(minat.universe, [6, 10, 10])

    # Membership functions for nilai (grade)
    nilai['rendah'] = fuzz.trimf(nilai.universe, [0, 0, 50])
    nilai['sedang'] = fuzz.trimf(nilai.universe, [40, 60, 80])
    nilai['tinggi'] = fuzz.trimf(nilai.universe, [70, 100, 100])

    # Membership functions for kebutuhan (learning need)
    kebutuhan['intensif'] = fuzz.trimf(kebutuhan.universe, [0, 0, 50])
    kebutuhan['reguler'] = fuzz.trimf(kebutuhan.universe, [30, 50, 70])
    kebutuhan['mandiri'] = fuzz.trimf(kebutuhan.universe, [60, 100, 100])

    # Rules
    rules = [
        ctrl.Rule(kemampuan['kurang'] & minat['rendah'] & nilai['rendah'], kebutuhan['intensif']),
        ctrl.Rule(kemampuan['kurang'] & minat['cukup'] & nilai['rendah'], kebutuhan['intensif']),
        ctrl.Rule(kemampuan['sedang'] & minat['cukup'] & nilai['sedang'], kebutuhan['reguler']),
        ctrl.Rule(kemampuan['baik'] & minat['tinggi'] & nilai['tinggi'], kebutuhan['mandiri']),
        ctrl.Rule(kemampuan['sedang'] & minat['tinggi'] & nilai['tinggi'], kebutuhan['reguler']),
        ctrl.Rule(kemampuan['kurang'] & minat['tinggi'] & nilai['sedang'], kebutuhan['intensif']),
        ctrl.Rule(kemampuan['baik'] & minat['rendah'] & nilai['rendah'], kebutuhan['reguler']),
        ctrl.Rule(kemampuan['baik'] & minat['cukup'] & nilai['tinggi'], kebutuhan['mandiri']),
        ctrl.Rule(kemampuan['sedang'] & minat['cukup'] & nilai['tinggi'], kebutuhan['reguler']),
        ctrl.Rule(kemampuan['kurang'] & minat['rendah'] & nilai['sedang'], kebutuhan['intensif']),
    ]

    kebutuhan_ctrl = ctrl.ControlSystem(rules)
    return kebutuhan_ctrl

def simple_rule_based_prediction(nilai_kemampuan, nilai_minat, nilai_nilai):
    """Simple rule-based system as fallback"""
    score = (nilai_kemampuan * 0.4) + (nilai_minat * 8) + (nilai_nilai * 0.2)
    normalized_score = min(100, max(0, score))
    return normalized_score

def prediksi_kebutuhan(nilai_kemampuan, nilai_minat, nilai_nilai):
    """Predict learning needs using fuzzy logic or rule-based system"""
    if FUZZY_AVAILABLE:
        try:
            kebutuhan_ctrl = setup_fuzzy_system()
            kebutuhan_simulasi = ctrl.ControlSystemSimulation(kebutuhan_ctrl)
            kebutuhan_simulasi.input['kemampuan'] = nilai_kemampuan
            kebutuhan_simulasi.input['minat'] = nilai_minat
            kebutuhan_simulasi.input['nilai'] = nilai_nilai
            kebutuhan_simulasi.compute()
            return kebutuhan_simulasi.output['kebutuhan']
        except Exception as e:
            print(f"Fuzzy logic error: {e}. Using simple rule-based system.")
            return simple_rule_based_prediction(nilai_kemampuan, nilai_minat, nilai_nilai)
    else:
        return simple_rule_based_prediction(nilai_kemampuan, nilai_minat, nilai_nilai)

# === PDF Generator Module ===
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("Warning: reportlab not installed. PDF generation will create text file instead.")

def generate_pdf(nama, kemampuan, minat, nilai, hasil):
    """Generate enhanced PDF report or text file if reportlab not available"""
    # Create directory if it doesn't exist
    if not os.path.exists("data"):
        os.makedirs("data")
    if not os.path.exists("data/laporan"):
        os.makedirs("data/laporan")
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if REPORTLAB_AVAILABLE:
        try:
            # Generate enhanced PDF
            file_path = f"data/laporan/laporan_{nama}_{timestamp}.pdf"
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            story = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Title'],
                fontSize=18,
                spaceAfter=30,
                alignment=1,  # Center
            )
            
            header_style = ParagraphStyle(
                'CustomHeader',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=12,
            )
            
            # Title
            story.append(Paragraph("LAPORAN ANALISIS KEBUTUHAN PEMBELAJARAN", title_style))
            story.append(Paragraph("BAHASA INGGRIS", title_style))
            story.append(Paragraph("SMP Satap 1 Kayangan", styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Student info
            story.append(Paragraph("INFORMASI SISWA", header_style))
            
            # Create data table
            data = [
                ['Parameter', 'Nilai', 'Kategori'],
                ['Nama Siswa', nama or 'Tidak diisi', ''],
                ['Kemampuan Dasar', f'{kemampuan}/100', get_ability_category(kemampuan)],
                ['Minat Belajar', f'{minat}/10', get_interest_category(minat)],
                ['Nilai Sebelumnya', f'{nilai}/100', get_grade_category(nilai)],
                ['Tanggal Analisis', datetime.datetime.now().strftime("%d %B %Y"), ''],
                ['Waktu Analisis', datetime.datetime.now().strftime("%H:%M WIB"), '']
            ]
            
            table = Table(data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(table)
            story.append(Spacer(1, 20))
            
            # Result section
            story.append(Paragraph("HASIL ANALISIS", header_style))
            
            # Extract score from hasil string
            try:
                score_str = hasil.split("(Skor: ")[1].split(")")[0]
                score = float(score_str)
            except:
                score = 50  # default
            
            result_category = get_result_category(score)
            
            result_data = [
                ['Kategori Pembelajaran', result_category],
                ['Skor Analisis', f'{score:.1f}/100'],
                ['Rekomendasi Utama', get_main_recommendation(result_category)]
            ]
            
            result_table = Table(result_data, colWidths=[2*inch, 3.5*inch])
            result_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            
            story.append(result_table)
            story.append(Spacer(1, 20))
            
            # Detailed recommendations
            story.append(Paragraph("REKOMENDASI PEMBELAJARAN DETAIL", header_style))
            
            recommendations = get_detailed_recommendations(result_category)
            for rec in recommendations:
                story.append(Paragraph(f"• {rec}", styles['Normal']))
                story.append(Spacer(1, 6))
            
            story.append(Spacer(1, 20))
            
            # Footer
            story.append(Paragraph("CATATAN TAMBAHAN", header_style))
            story.append(Paragraph(
                "Laporan ini dibuat berdasarkan sistem pakar fuzzy logic untuk menentukan "
                "kebutuhan pembelajaran bahasa Inggris. Hasil analisis dapat digunakan sebagai "
                "acuan dalam merancang strategi pembelajaran yang sesuai dengan kondisi siswa.",
                styles['Normal']
            ))
            
            story.append(Spacer(1, 30))
            story.append(Paragraph(f"Dibuat pada: {datetime.datetime.now().strftime('%d %B %Y, %H:%M WIB')}", 
                                  styles['Normal']))
            
            # Build PDF
            doc.build(story)
            print(f"PDF berhasil dibuat: {file_path}")
            return file_path
        except Exception as e:
            print(f"Error creating PDF: {e}, creating text file instead...")
            # Fall back to text file
            pass
        
    # Generate enhanced text file as fallback
    file_path = f"data/laporan/laporan_{nama or 'siswa'}_{timestamp}.txt"
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write("LAPORAN ANALISIS KEBUTUHAN PEMBELAJARAN BAHASA INGGRIS\n")
        f.write("SMP Satap 1 Kayangan\n")
        f.write("="*60 + "\n\n")
        
        f.write("INFORMASI SISWA:\n")
        f.write("-"*30 + "\n")
        f.write(f"Nama Siswa          : {nama or 'Tidak diisi'}\n")
        f.write(f"Kemampuan Dasar     : {kemampuan}/100 ({get_ability_category(kemampuan)})\n")
        f.write(f"Minat Belajar       : {minat}/10 ({get_interest_category(minat)})\n")
        f.write(f"Nilai Sebelumnya    : {nilai}/100 ({get_grade_category(nilai)})\n")
        f.write(f"Tanggal Analisis    : {datetime.datetime.now().strftime('%d %B %Y')}\n")
        f.write(f"Waktu Analisis      : {datetime.datetime.now().strftime('%H:%M WIB')}\n\n")
        
        # Extract score
        try:
            score_str = hasil.split("(Skor: ")[1].split(")")[0]
            score = float(score_str)
        except:
            score = 50
        
        result_category = get_result_category(score)
        
        f.write("HASIL ANALISIS:\n")
        f.write("-"*30 + "\n")
        f.write(f"Kategori            : {result_category}\n")
        f.write(f"Skor Analisis       : {score:.1f}/100\n")
        f.write(f"Rekomendasi Utama   : {get_main_recommendation(result_category)}\n\n")
        
        f.write("REKOMENDASI PEMBELAJARAN DETAIL:\n")
        f.write("-"*30 + "\n")
        recommendations = get_detailed_recommendations(result_category)
        for i, rec in enumerate(recommendations, 1):
            f.write(f"{i}. {rec}\n")
        
        f.write("\n" + "="*60 + "\n")
        f.write("CATATAN: Laporan ini dibuat berdasarkan sistem pakar fuzzy logic\n")
        f.write("untuk menentukan kebutuhan pembelajaran bahasa Inggris.\n")
        f.write(f"Dibuat pada: {datetime.datetime.now().strftime('%d %B %Y, %H:%M WIB')}\n")
    
    print(f"Text file berhasil dibuat: {file_path}")
    return file_path

def get_ability_category(score):
    if score < 40:
        return "Kurang"
    elif score < 70:
        return "Sedang"
    else:
        return "Baik"

def get_interest_category(score):
    if score < 4:
        return "Rendah"
    elif score < 7:
        return "Cukup"
    else:
        return "Tinggi"

def get_grade_category(score):
    if score < 60:
        return "Kurang"
    elif score < 80:
        return "Cukup"
    else:
        return "Baik"

def get_result_category(score):
    if score < 40:
        return "INTENSIF"
    elif score < 70:
        return "REGULER"
    else:
        return "MANDIRI"

def get_main_recommendation(category):
    recommendations = {
        "INTENSIF": "Membutuhkan bimbingan intensif dan perhatian khusus",
        "REGULER": "Cocok dengan pembelajaran standar dengan dukungan tambahan",
        "MANDIRI": "Dapat belajar mandiri dengan tantangan yang lebih tinggi"
    }
    return recommendations.get(category, "Perlu evaluasi lebih lanjut")

def get_detailed_recommendations(category):
    if category == "INTENSIF":
        return [
            "Berikan bimbingan intensif dan perhatian khusus dari guru",
            "Fokus pada penguasaan dasar-dasar bahasa Inggris (vocabulary, grammar)",
            "Lakukan latihan rutin dengan supervisi ketat dan feedback langsung",
            "Gunakan media pembelajaran yang menarik dan interaktif",
            "Evaluasi progress setiap minggu untuk monitoring perkembangan",
            "Berikan motivasi dan dukungan psikologis secara konsisten"
        ]
    elif category == "REGULER":
        return [
            "Ikuti kurikulum pembelajaran standar sekolah",
            "Kombinasikan metode belajar mandiri dengan bimbingan guru",
            "Lakukan latihan soal secara berkala untuk penguatan materi",
            "Ikuti program les tambahan jika diperlukan",
            "Evaluasi bulanan untuk monitoring kemajuan belajar",
            "Libatkan dalam kegiatan kelompok dan diskusi kelas"
        ]
    else:  # MANDIRI
        return [
            "Dorong untuk belajar secara mandiri dengan minimal supervisi",
            "Fokus pada pengembangan skill lanjutan (conversation, writing)",
            "Berikan tantangan dengan materi yang lebih kompleks",
            "Manfaatkan sebagai peer tutor untuk membantu teman",
            "Ikuti program pengayaan dan ekstrakurikuler bahasa",
            "Persiapkan untuk mengikuti kompetisi bahasa Inggris"
        ]

# === Main Application ===
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Warning: matplotlib not installed. Graph feature will be disabled.")

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Warning: PIL not installed. Logo will not be displayed.")

class EnhancedEnglishLearningExpertSystem:
    def __init__(self):
        self.root = tk.Tk()
        self.data_file = "data/analisis_data.csv"
        self.setup_ui()
        self.load_saved_data()
        
    def setup_ui(self):
        """Setup the enhanced user interface"""
        self.root.title("Sistem Pakar Pembelajaran Bahasa Inggris - SMP Satap 1 Kayangan")
        self.root.configure(bg="#1e1e1e")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        # Center the window
        self.center_window()
        
        # Header
        self.create_header()
        
        # Main content frame
        main_frame = tk.Frame(self.root, bg="#1e1e1e")
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Left panel for input
        left_panel = tk.Frame(main_frame, bg="#1e1e1e", width=400)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Right panel for results
        right_panel = tk.Frame(main_frame, bg="#1e1e1e")
        right_panel.pack(side="right", fill="both", expand=True)
        
        # Create components
        self.create_input_frame(left_panel)
        self.create_button_frame(left_panel)
        self.create_result_frame(right_panel)
        
        # Footer
        self.create_footer()
        
        # Initialize results counter
        self.result_counter = 0
        
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = 1200
        height = 800
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        
    def create_header(self):
        """Create enhanced header with logo and title"""
        header_frame = tk.Frame(self.root, bg="#2b2b2b", relief="raised", bd=2)
        header_frame.pack(fill="x", padx=20, pady=(20, 0))
        
        # Logo and title container
        title_container = tk.Frame(header_frame, bg="#2b2b2b")
        title_container.pack(pady=15)
        
        # School logo/icon
        tk.Label(title_container, text="🏫", font=("Arial", 48), bg="#2b2b2b", fg="white").pack(side="left", padx=20)
        
        # Title text
        title_text_frame = tk.Frame(title_container, bg="#2b2b2b")
        title_text_frame.pack(side="left", fill="both", expand=True)
        
        tk.Label(title_text_frame, text="SMP Satap 1 Kayangan", 
                font=("Arial", 20, "bold"), bg="#2b2b2b", fg="white").pack(anchor="w")
        
        tk.Label(title_text_frame, text="Sistem Pakar Penentuan Kebutuhan Pembelajaran Bahasa Inggris",
                font=("Arial", 14, "bold"), bg="#2b2b2b", fg="#00ffd5").pack(anchor="w", pady=(5, 0))
                
        tk.Label(title_text_frame, text="🚀 Enhanced Version - Analisis Cerdas untuk Pembelajaran Optimal",
                font=("Arial", 11), bg="#2b2b2b", fg="#ffa500").pack(anchor="w", pady=(2, 0))
        
    def create_input_frame(self, parent):
        """Create enhanced input fields frame"""
        input_frame = tk.LabelFrame(parent, text="📝 Input Data Siswa", 
                                   bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"),
                                   relief="groove", bd=3)
        input_frame.pack(pady=20, fill="x")
        
        # Variables
        self.var_kemampuan = tk.IntVar(value=50)
        self.var_minat = tk.IntVar(value=5)
        self.var_nilai = tk.IntVar(value=50)
        self.var_nama = tk.StringVar(value="")
        
        # Student name
        tk.Label(input_frame, text="👤 Nama Siswa:", 
                bg="#2b2b2b", fg="white", font=("Arial", 11)).grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        name_entry = tk.Entry(input_frame, textvariable=self.var_nama, width=25, font=("Arial", 10))
        name_entry.grid(row=0, column=1, pady=10, padx=10, sticky="ew")
        
        # Kemampuan
        tk.Label(input_frame, text="🧠 Kemampuan Dasar (0-100):", 
                bg="#2b2b2b", fg="white", font=("Arial", 11)).grid(row=1, column=0, pady=10, padx=10, sticky="w")
        
        kemampuan_frame = tk.Frame(input_frame, bg="#2b2b2b")
        kemampuan_frame.grid(row=1, column=1, pady=10, padx=10, sticky="ew")
        
        self.kemampuan_scale = tk.Scale(kemampuan_frame, from_=0, to=100, orient="horizontal",
                                       variable=self.var_kemampuan, bg="#2b2b2b", fg="white",
                                       highlightbackground="#2b2b2b", length=200)
        self.kemampuan_scale.pack(side="left")
        
        self.kemampuan_entry = tk.Entry(kemampuan_frame, textvariable=self.var_kemampuan, width=5)
        self.kemampuan_entry.pack(side="left", padx=5)
        
        # Kemampuan indicator
        self.kemampuan_label = tk.Label(kemampuan_frame, text="Sedang", bg="#2b2b2b", fg="#ffa500", font=("Arial", 9, "bold"))
        self.kemampuan_label.pack(side="left", padx=5)
        
        # Minat
        tk.Label(input_frame, text="❤️ Minat Belajar (0-10):", 
                bg="#2b2b2b", fg="white", font=("Arial", 11)).grid(row=2, column=0, pady=10, padx=10, sticky="w")
        
        minat_frame = tk.Frame(input_frame, bg="#2b2b2b")
        minat_frame.grid(row=2, column=1, pady=10, padx=10, sticky="ew")
        
        self.minat_scale = tk.Scale(minat_frame, from_=0, to=10, orient="horizontal",
                                   variable=self.var_minat, bg="#2b2b2b", fg="white",
                                   highlightbackground="#2b2b2b", length=200)
        self.minat_scale.pack(side="left")
        
        self.minat_entry = tk.Entry(minat_frame, textvariable=self.var_minat, width=5)
        self.minat_entry.pack(side="left", padx=5)
        
        # Minat indicator
        self.minat_label = tk.Label(minat_frame, text="Cukup", bg="#2b2b2b", fg="#ffa500", font=("Arial", 9, "bold"))
        self.minat_label.pack(side="left", padx=5)
        
        # Nilai
        tk.Label(input_frame, text="📊 Nilai Sebelumnya (0-100):", 
                bg="#2b2b2b", fg="white", font=("Arial", 11)).grid(row=3, column=0, pady=10, padx=10, sticky="w")
        
        nilai_frame = tk.Frame(input_frame, bg="#2b2b2b")
        nilai_frame.grid(row=3, column=1, pady=10, padx=10, sticky="ew")
        
        self.nilai_scale = tk.Scale(nilai_frame, from_=0, to=100, orient="horizontal",
                                   variable=self.var_nilai, bg="#2b2b2b", fg="white",
                                   highlightbackground="#2b2b2b", length=200)
        self.nilai_scale.pack(side="left")
        
        self.nilai_entry = tk.Entry(nilai_frame, textvariable=self.var_nilai, width=5)
        self.nilai_entry.pack(side="left", padx=5)
        
        # Nilai indicator
        self.nilai_label = tk.Label(nilai_frame, text="Cukup", bg="#2b2b2b", fg="#ffa500", font=("Arial", 9, "bold"))
        self.nilai_label.pack(side="left", padx=5)
        
        # Configure grid weights
        input_frame.grid_columnconfigure(1, weight=1)
        
        # Bind scale changes to update labels
        self.kemampuan_scale.config(command=self.update_kemampuan_label)
        self.minat_scale.config(command=self.update_minat_label)
        self.nilai_scale.config(command=self.update_nilai_label)
        
        # Update initial labels
        self.update_kemampuan_label(50)
        self.update_minat_label(5)
        self.update_nilai_label(50)
        
    def update_kemampuan_label(self, value):
        """Update kemampuan category label"""
        val = int(float(value))
        if val < 40:
            self.kemampuan_label.config(text="Kurang", fg="#ff4444")
        elif val < 70:
            self.kemampuan_label.config(text="Sedang", fg="#ffa500")
        else:
            self.kemampuan_label.config(text="Baik", fg="#00ff88")
            
    def update_minat_label(self, value):
        """Update minat category label"""
        val = int(float(value))
        if val < 4:
            self.minat_label.config(text="Rendah", fg="#ff4444")
        elif val < 7:
            self.minat_label.config(text="Cukup", fg="#ffa500")
        else:
            self.minat_label.config(text="Tinggi", fg="#00ff88")
            
    def update_nilai_label(self, value):
        """Update nilai category label"""
        val = int(float(value))
        if val < 60:
            self.nilai_label.config(text="Kurang", fg="#ff4444")
        elif val < 80:
            self.nilai_label.config(text="Cukup", fg="#ffa500")
        else:
            self.nilai_label.config(text="Baik", fg="#00ff88")
    
    def create_button_frame(self, parent):
        """Create button frame"""
        btn_frame = tk.LabelFrame(parent, text="🎛️ Kontrol Aplikasi", 
                                 bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"),
                                 relief="groove", bd=3)
        btn_frame.pack(pady=20, fill="x")
        
        # Process button
        self.btn_proses = tk.Button(btn_frame, text="🔍 Proses Analisis", width=30, height=2,
                                   command=self.proses, bg="#00ffaa", fg="black",
                                   font=("Arial", 10, "bold"))
        self.btn_proses.pack(pady=5, padx=10, fill="x")
        
        # PDF button
        self.btn_pdf = tk.Button(btn_frame, text="📄 Cetak Laporan", width=30, height=2,
                                command=self.cetak_pdf, bg="#ffcc00", fg="black",
                                font=("Arial", 10, "bold"))
        self.btn_pdf.pack(pady=5, padx=10, fill="x")
        
        # Graph button (if matplotlib available)
        if MATPLOTLIB_AVAILABLE:
            self.btn_grafik = tk.Button(btn_frame, text="📊 Lihat Grafik", width=30, height=2,
                                       command=self.tampilkan_grafik, bg="#3399ff", fg="white",
                                       font=("Arial", 10, "bold"))
            self.btn_grafik.pack(pady=5, padx=10, fill="x")
        
        # Reset button
        self.btn_reset = tk.Button(btn_frame, text="🔄 Reset", width=30, height=2,
                                  command=self.reset_form, bg="#ff6666", fg="white",
                                  font=("Arial", 10, "bold"))
        self.btn_reset.pack(pady=5, padx=10, fill="x")
        
        # Export/Import buttons
        btn_frame2 = tk.Frame(btn_frame, bg="#2b2b2b")
        btn_frame2.pack(fill="x", padx=10, pady=5)
        
        self.btn_export = tk.Button(btn_frame2, text="📤 Export CSV", width=14,
                                   command=self.export_csv, bg="#ff9900", fg="white",
                                   font=("Arial", 9, "bold"))
        self.btn_export.pack(side="left", padx=2)
        
        self.btn_import = tk.Button(btn_frame2, text="📥 Import CSV", width=14,
                                   command=self.import_csv, bg="#9900ff", fg="white",
                                   font=("Arial", 9, "bold"))
        self.btn_import.pack(side="right", padx=2)
        
    def create_result_frame(self, parent):
        """Create enhanced result display frame"""
        result_frame = tk.LabelFrame(parent, text="📊 Hasil Analisis & Data", 
                                    bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"),
                                    relief="groove", bd=3)
        result_frame.pack(fill="both", expand=True)
        
        # Current result display
        current_result_frame = tk.Frame(result_frame, bg="#2b2b2b")
        current_result_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(current_result_frame, text="📋 Hasil Analisis Terakhir:", 
                bg="#2b2b2b", fg="white", font=("Arial", 11, "bold")).pack(anchor="w")
        
        self.hasil_var = tk.StringVar(value="Belum diproses")
        self.result_button = tk.Button(current_result_frame, textvariable=self.hasil_var, 
                                     font=("Arial", 14, "bold"), bg="#666666", fg="white",
                                     command=self.show_result_details, cursor="hand2",
                                     relief="raised", bd=3, height=2)
        self.result_button.pack(fill="x", pady=5)
        
        # Description area
        desc_frame = tk.Frame(result_frame, bg="#2b2b2b")
        desc_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.desc_text = tk.Text(desc_frame, height=3, bg="#1e1e1e", fg="white",
                                font=("Arial", 10), wrap="word", cursor="hand2")
        self.desc_text.pack(fill="x")
        self.desc_text.insert("1.0", "Klik 'Proses Analisis' untuk melakukan analisis kebutuhan pembelajaran.\n\n💡 Tips: Anda juga bisa klik teks ini untuk memulai analisis!")
        self.desc_text.config(state="disabled")
        self.desc_text.bind("<Button-1>", self.desc_text_clicked)
        
        # Results table frame
        table_frame = tk.LabelFrame(result_frame, text="📈 Riwayat Analisis Siswa", 
                                   bg="#2b2b2b", fg="white", font=("Arial", 11, "bold"))
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Create enhanced Treeview
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background="#3b3b3b", foreground="white", 
                       fieldbackground="#3b3b3b", borderwidth=0)
        style.configure("Treeview.Heading", background="#4b4b4b", foreground="white",
                       font=("Arial", 10, "bold"))
        
        # Table container with scrollbars
        table_container = tk.Frame(table_frame, bg="#2b2b2b")
        table_container.pack(fill="both", expand=True, padx=5, pady=5)
        
        columns = ("No", "Nama", "Kemampuan", "Minat", "Nilai", "Skor", "Kategori", "Waktu")
        self.results_tree = ttk.Treeview(table_container, columns=columns, show="headings", height=10)
        
        # Define column headings and widths
        column_widths = {"No": 40, "Nama": 100, "Kemampuan": 80, "Minat": 60, 
                        "Nilai": 60, "Skor": 70, "Kategori": 80, "Waktu": 120}
        
        for col in columns:
            self.results_tree.heading(col, text=col, anchor="center")
            self.results_tree.column(col, width=column_widths.get(col, 80), anchor="center", minwidth=50)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.results_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_container, orient="horizontal", command=self.results_tree.xview)
        self.results_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack table and scrollbars
        self.results_tree.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # Table control buttons
        table_btn_frame = tk.Frame(table_frame, bg="#2b2b2b")
        table_btn_frame.pack(fill="x", pady=5, padx=5)
        
        # Row 1 of buttons
        btn_row1 = tk.Frame(table_btn_frame, bg="#2b2b2b")
        btn_row1.pack(fill="x", pady=2)
        
        tk.Button(btn_row1, text="🔍 Detail", command=self.show_selected_detail,
                 bg="#3399ff", fg="white", font=("Arial", 9), width=12).pack(side="left", padx=2)
        
        tk.Button(btn_row1, text="🗑️ Hapus Dipilih", command=self.delete_selected,
                 bg="#ff6666", fg="white", font=("Arial", 9), width=12).pack(side="left", padx=2)
        
        tk.Button(btn_row1, text="🗑️ Hapus Semua", command=self.delete_all,
                 bg="#ff4444", fg="white", font=("Arial", 9), width=12).pack(side="left", padx=2)
        
        tk.Button(btn_row1, text="📊 Statistik", command=self.show_statistics,
                 bg="#00cc99", fg="white", font=("Arial", 9), width=12).pack(side="right", padx=2)
        
    def create_footer(self):
        """Create enhanced footer"""
        footer_frame = tk.Frame(self.root, bg="#2b2b2b", relief="raised", bd=1)
        footer_frame.pack(side="bottom", fill="x", padx=20, pady=(0, 20))
        
        # Footer content
        footer_content = tk.Frame(footer_frame, bg="#2b2b2b")
        footer_content.pack(pady=8)
        
        tk.Label(footer_content, text="© 2024 SMP Satap 1 Kayangan - Sistem Pakar Pembelajaran Bahasa Inggris",
                font=("Arial", 10, "bold"), bg="#2b2b2b", fg="white").pack()
        
        tk.Label(footer_content, text="🔬 Powered by Fuzzy Logic | 💾 Auto-Save Enabled | 📱 Enhanced UI",
                font=("Arial", 8), bg="#2b2b2b", fg="#888888").pack()
    
    def load_saved_data(self):
        """Load previously saved data"""
        if not os.path.exists("data"):
            os.makedirs("data")
            
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    next(reader)  # Skip header
                    for row in reader:
                        if len(row) >= 8:
                            self.results_tree.insert("", "end", values=row)
                            self.result_counter = max(self.result_counter, int(row[0]))
                print(f"Data berhasil dimuat dari {self.data_file}")
            except Exception as e:
                print(f"Error loading data: {e}")
    
    def save_data(self):
        """Save current data to CSV"""
        try:
            if not os.path.exists("data"):
                os.makedirs("data")
                
            with open(self.data_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Write header
                writer.writerow(["No", "Nama", "Kemampuan", "Minat", "Nilai", "Skor", "Kategori", "Waktu"])
                
                # Write data
                for item in self.results_tree.get_children():
                    values = self.results_tree.item(item)['values']
                    writer.writerow(values)
            print("Data berhasil disimpan")
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def desc_text_clicked(self, event):
        """Handle click on description text"""
        if self.hasil_var.get() == "Belum diproses":
            self.proses()
    
    def proses(self):
        """Process the analysis with enhanced features"""
        try:
            nama = self.var_nama.get().strip()
            kem = self.var_kemampuan.get()
            minat = self.var_minat.get()
            nilai = self.var_nilai.get()
            
            # Validate inputs
            if not (0 <= kem <= 100):
                raise ValueError("Kemampuan harus antara 0-100")
            if not (0 <= minat <= 10):
                raise ValueError("Minat harus antara 0-10")
            if not (0 <= nilai <= 100):
                raise ValueError("Nilai harus antara 0-100")
            
            # Get prediction
            hasil = prediksi_kebutuhan(kem, minat, nilai)
            
            # Determine status and color
            if hasil < 40:
                status = "INTENSIF"
                color = "#ff4444"
            elif hasil < 70:
                status = "REGULER"
                color = "#ffaa00"
            else:
                status = "MANDIRI"
                color = "#00ff88"
            
            # Update result display
            self.hasil_var.set(f"{status} (Skor: {hasil:.1f})")
            self.result_button.config(bg=color)
            
            # Add to results table
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            self.result_counter += 1
            
            # Insert new row
            new_item = self.results_tree.insert("", "end", values=(
                self.result_counter, nama or "Tidak diisi", kem, minat, nilai, 
                f"{hasil:.1f}", status, current_time
            ))
            
            # Auto-select and scroll to the new row
            self.results_tree.selection_set(new_item)
            self.results_tree.see(new_item)
            
            # Update description
            self.desc_text.config(state="normal")
            self.desc_text.delete("1.0", "end")
            self.desc_text.insert("1.0", 
                f"✅ Analisis selesai untuk {nama or 'siswa'}! Kategori: {status}\n\n"
                f"💡 Klik tombol hasil di atas untuk detail lengkap atau gunakan 'Cetak Laporan'.")
            self.desc_text.config(state="disabled")
            
            # Auto-save data
            self.save_data()
            
            # Show success message
            messagebox.showinfo("Sukses", 
                f"Analisis berhasil!\n\n"
                f"Siswa: {nama or 'Tidak diisi'}\n"
                f"Kategori: {status}\n"
                f"Skor: {hasil:.1f}/100\n\n"
                f"Data telah disimpan otomatis.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
    
    def show_result_details(self):
        """Show detailed result information"""
        selected_items = self.results_tree.selection()
        if not selected_items:
            if self.hasil_var.get() == "Belum diproses":
                self.proses()
                return
            else:
                # Get last item if none selected
                children = self.results_tree.get_children()
                if children:
                    selected_items = [children[-1]]
                    self.results_tree.selection_set(selected_items[0])
                else:
                    messagebox.showinfo("Info", "Tidak ada data untuk ditampilkan!")
                    return
        
        # Get data from selected row
        item_data = self.results_tree.item(selected_items[0])['values']
        self.show_detail_window(item_data)
    
    def show_selected_detail(self):
        """Show detail of selected row"""
        selected_items = self.results_tree.selection()
        if not selected_items:
            messagebox.showwarning("Peringatan", "Pilih data yang ingin dilihat detailnya!")
            return
        
        item_data = self.results_tree.item(selected_items[0])['values']
        self.show_detail_window(item_data)
    
    def show_detail_window(self, item_data):
        """Create and show detail window"""
        if not item_data:
            return
            
        no, nama, kemampuan, minat, nilai, skor, kategori, waktu = item_data
        
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"Detail Analisis - {nama}")
        detail_window.configure(bg="#1e1e1e")
        detail_window.geometry("600x500")
        detail_window.resizable(False, False)
        
        # Center the popup
        detail_window.transient(self.root)
        detail_window.grab_set()
        
        # Header
        header_frame = tk.Frame(detail_window, bg="#2b2b2b", relief="raised", bd=2)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(header_frame, text=f"📋 DETAIL ANALISIS SISWA", 
                font=("Arial", 16, "bold"), bg="#2b2b2b", fg="#00ffd5").pack(pady=10)
        
        # Student info
        info_frame = tk.LabelFrame(detail_window, text="👤 Informasi Siswa", 
                                  bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"))
        info_frame.pack(fill="x", padx=10, pady=5)
        
        details = [
            ("No. Analisis", no),
            ("Nama Siswa", nama),
            ("Kemampuan Dasar", f"{kemampuan}/100 ({get_ability_category(int(kemampuan))})"),
            ("Minat Belajar", f"{minat}/10 ({get_interest_category(int(minat))})"),
            ("Nilai Sebelumnya", f"{nilai}/100 ({get_grade_category(int(nilai))})"),
            ("Skor Analisis", f"{skor}/100"),
            ("Kategori", kategori),
            ("Waktu Analisis", waktu)
        ]
        
        for i, (label, value) in enumerate(details):
            row_frame = tk.Frame(info_frame, bg="#2b2b2b")
            row_frame.pack(fill="x", padx=10, pady=2)
            
            tk.Label(row_frame, text=f"{label}:", bg="#2b2b2b", fg="white", 
                    font=("Arial", 11), width=15, anchor="w").pack(side="left")
            tk.Label(row_frame, text=value, bg="#2b2b2b", fg="#00ff88", 
                    font=("Arial", 11, "bold"), anchor="w").pack(side="left", padx=10)
        
        # Recommendations
        rec_frame = tk.LabelFrame(detail_window, text="💡 Rekomendasi Pembelajaran", 
                                 bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"))
        rec_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        rec_text = tk.Text(rec_frame, bg="#1e1e1e", fg="white",
                          font=("Arial", 10), wrap="word")
        rec_scrollbar = tk.Scrollbar(rec_frame, orient="vertical", command=rec_text.yview)
        rec_text.configure(yscrollcommand=rec_scrollbar.set)
        
        rec_text.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        rec_scrollbar.pack(side="right", fill="y")
        
        # Get recommendations based on category
        recommendations = get_detailed_recommendations(kategori)
        rec_content = f"KATEGORI: {kategori}\n\n"
        rec_content += f"REKOMENDASI PEMBELAJARAN:\n"
        rec_content += "="*40 + "\n\n"
        
        for i, rec in enumerate(recommendations, 1):
            rec_content += f"{i}. {rec}\n\n"
        
        rec_content += "\n" + "="*40 + "\n"
        rec_content += "CATATAN:\n"
        rec_content += "Rekomendasi ini dibuat berdasarkan hasil analisis fuzzy logic. "
        rec_content += "Sesuaikan dengan kondisi dan karakteristik individu siswa."
        
        rec_text.insert("1.0", rec_content)
        rec_text.config(state="disabled")
        
        # Buttons
        btn_frame = tk.Frame(detail_window, bg="#1e1e1e")
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Button(btn_frame, text="📄 Cetak Laporan", 
                 command=lambda: self.cetak_individual_pdf(item_data),
                 bg="#ffcc00", fg="black", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="❌ Tutup", command=detail_window.destroy,
                 bg="#ff6666", fg="white", font=("Arial", 10, "bold")).pack(side="right", padx=5)
    
    def delete_selected(self):
        """Delete selected rows from table"""
        selected_items = self.results_tree.selection()
        if not selected_items:
            messagebox.showwarning("Peringatan", "Pilih data yang ingin dihapus!")
            return
        
        if messagebox.askyesno("Konfirmasi", 
                              f"Yakin ingin menghapus {len(selected_items)} data yang dipilih?"):
            for item in selected_items:
                self.results_tree.delete(item)
            
            # Save after deletion
            self.save_data()
            messagebox.showinfo("Sukses", f"{len(selected_items)} data berhasil dihapus!")
            
            # Reset result if no data left
            if not self.results_tree.get_children():
                self.reset_form()
    
    def delete_all(self):
        """Delete all data from table"""
        if not self.results_tree.get_children():
            messagebox.showinfo("Info", "Tidak ada data untuk dihapus!")
            return
            
        total_data = len(self.results_tree.get_children())
        if messagebox.askyesno("Konfirmasi", 
                              f"Yakin ingin menghapus SEMUA {total_data} data?\n\n"
                              "Tindakan ini tidak dapat dibatalkan!"):
            for item in self.results_tree.get_children():
                self.results_tree.delete(item)
            
            self.result_counter = 0
            self.save_data()
            self.reset_form()
            messagebox.showinfo("Sukses", f"Semua {total_data} data berhasil dihapus!")
    
    def show_statistics(self):
        """Show enhanced statistics of all results"""
        data = []
        for item in self.results_tree.get_children():
            values = self.results_tree.item(item)['values']
            data.append({
                'nama': values[1],
                'kemampuan': float(values[2]),
                'minat': float(values[3]),
                'nilai': float(values[4]),
                'skor': float(values[5]),
                'kategori': values[6],
                'waktu': values[7]
            })
        
        if not data:
            messagebox.showinfo("Info", "Tidak ada data untuk statistik!")
            return
        
        self.create_statistics_window(data)
    
    def create_statistics_window(self, data):
        """Create enhanced statistics window"""
        stats_window = tk.Toplevel(self.root)
        stats_window.title("📊 Statistik Hasil Analisis")
        stats_window.configure(bg="#1e1e1e")
        stats_window.geometry("700x600")
        stats_window.resizable(True, True)
        stats_window.transient(self.root)
        stats_window.grab_set()
        
        # Header
        header_frame = tk.Frame(stats_window, bg="#2b2b2b", relief="raised", bd=2)
        header_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(header_frame, text="📊 STATISTIK HASIL ANALISIS", 
                font=("Arial", 16, "bold"), bg="#2b2b2b", fg="#00ffd5").pack(pady=10)
        
        # Notebook for tabs
        notebook = ttk.Notebook(stats_window)
        notebook.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Tab 1: General Statistics
        general_frame = tk.Frame(notebook, bg="#2b2b2b")
        notebook.add(general_frame, text="📈 Statistik Umum")
        
        self.create_general_stats_tab(general_frame, data)
        
        # Tab 2: Category Distribution
        category_frame = tk.Frame(notebook, bg="#2b2b2b")
        notebook.add(category_frame, text="📊 Distribusi Kategori")
        
        self.create_category_stats_tab(category_frame, data)
        
        # Tab 3: Detailed Analysis
        detailed_frame = tk.Frame(notebook, bg="#2b2b2b")
        notebook.add(detailed_frame, text="🔍 Analisis Detail")
        
        self.create_detailed_stats_tab(detailed_frame, data)
        
        # Close button
        tk.Button(stats_window, text="❌ Tutup", command=stats_window.destroy,
                 bg="#ff6666", fg="white", font=("Arial", 12, "bold")).pack(pady=10)
    
    def create_general_stats_tab(self, parent, data):
        """Create general statistics tab"""
        total_data = len(data)
        avg_kemampuan = sum(d['kemampuan'] for d in data) / total_data
        avg_minat = sum(d['minat'] for d in data) / total_data
        avg_nilai = sum(d['nilai'] for d in data) / total_data
        avg_skor = sum(d['skor'] for d in data) / total_data
        
        # Statistics frame
        stats_frame = tk.LabelFrame(parent, text="📊 Ringkasan Statistik", 
                                   bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"))
        stats_frame.pack(fill="x", padx=10, pady=10)
        
        stats_data = [
            ("📚 Total Data Analisis", f"{total_data} siswa", "#00ff88"),
            ("🧠 Rata-rata Kemampuan", f"{avg_kemampuan:.1f}/100", "#3399ff"),
            ("❤️ Rata-rata Minat", f"{avg_minat:.1f}/10", "#ff9900"),
            ("📊 Rata-rata Nilai", f"{avg_nilai:.1f}/100", "#9900ff"),
            ("🎯 Rata-rata Skor Akhir", f"{avg_skor:.1f}/100", "#00ffaa")
        ]
        
        for i, (label, value, color) in enumerate(stats_data):
            row_frame = tk.Frame(stats_frame, bg="#2b2b2b")
            row_frame.pack(fill="x", padx=10, pady=5)
            
            tk.Label(row_frame, text=label, bg="#2b2b2b", fg="white", 
                    font=("Arial", 11), width=25, anchor="w").pack(side="left")
            tk.Label(row_frame, text=value, bg="#2b2b2b", fg=color, 
                    font=("Arial", 11, "bold"), anchor="w").pack(side="left", padx=10)
        
        # Range analysis
        range_frame = tk.LabelFrame(parent, text="📏 Analisis Rentang", 
                                   bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"))
        range_frame.pack(fill="x", padx=10, pady=10)
        
        kemampuan_vals = [d['kemampuan'] for d in data]
        minat_vals = [d['minat'] for d in data]
        nilai_vals = [d['nilai'] for d in data]
        skor_vals = [d['skor'] for d in data]
        
        range_data = [
            ("Kemampuan", min(kemampuan_vals), max(kemampuan_vals), "🧠"),
            ("Minat", min(minat_vals), max(minat_vals), "❤️"),
            ("Nilai", min(nilai_vals), max(nilai_vals), "📊"),
            ("Skor Akhir", min(skor_vals), max(skor_vals), "🎯")
        ]
        
        for param, min_val, max_val, icon in range_data:
            row_frame = tk.Frame(range_frame, bg="#2b2b2b")
            row_frame.pack(fill="x", padx=10, pady=3)
            
            tk.Label(row_frame, text=f"{icon} {param}:", bg="#2b2b2b", fg="white", 
                    font=("Arial", 10), width=15, anchor="w").pack(side="left")
            tk.Label(row_frame, text=f"Min: {min_val:.1f} | Max: {max_val:.1f} | Range: {max_val-min_val:.1f}", 
                    bg="#2b2b2b", fg="#ffaa00", font=("Arial", 10, "bold"), anchor="w").pack(side="left", padx=10)
    
    def create_category_stats_tab(self, parent, data):
        """Create category distribution tab"""
        # Count categories
        intensif_count = sum(1 for d in data if 'INTENSIF' in d['kategori'])
        reguler_count = sum(1 for d in data if 'REGULER' in d['kategori'])
        mandiri_count = sum(1 for d in data if 'MANDIRI' in d['kategori'])
        total_data = len(data)
        
        # Category distribution frame
        cat_frame = tk.LabelFrame(parent, text="📊 Distribusi Kategori Pembelajaran", 
                                 bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"))
        cat_frame.pack(fill="x", padx=10, pady=10)
        
        cat_stats = [
            ("🔴 INTENSIF", intensif_count, f"{(intensif_count/total_data*100):.1f}%", "#ff4444"),
            ("🟡 REGULER", reguler_count, f"{(reguler_count/total_data*100):.1f}%", "#ffaa00"),
            ("🟢 MANDIRI", mandiri_count, f"{(mandiri_count/total_data*100):.1f}%", "#00ff88")
        ]
        
        for kategori, jumlah, persen, color in cat_stats:
            row_frame = tk.Frame(cat_frame, bg="#2b2b2b")
            row_frame.pack(fill="x", padx=10, pady=5)
            
            tk.Label(row_frame, text=kategori, bg="#2b2b2b", fg="white", 
                    font=("Arial", 11), width=20, anchor="w").pack(side="left")
            tk.Label(row_frame, text=f"{jumlah} siswa", bg="#2b2b2b", fg=color, 
                    font=("Arial", 11, "bold"), width=10, anchor="center").pack(side="left", padx=5)
            tk.Label(row_frame, text=persen, bg="#2b2b2b", fg=color, 
                    font=("Arial", 11, "bold"), width=10, anchor="center").pack(side="left", padx=5)
        
        # Recommendations based on distribution
        rec_frame = tk.LabelFrame(parent, text="💡 Rekomendasi Berdasarkan Distribusi", 
                                 bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"))
        rec_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        rec_text = tk.Text(rec_frame, bg="#1e1e1e", fg="white",
                          font=("Arial", 10), wrap="word")
        rec_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Generate recommendations
        dominant_category = max([("INTENSIF", intensif_count), ("REGULER", reguler_count), ("MANDIRI", mandiri_count)], key=lambda x: x[1])
        
        rec_content = f"ANALISIS DISTRIBUSI:\n"
        rec_content += f"Kategori dominan: {dominant_category[0]} ({dominant_category[1]} siswa)\n\n"
        
        if dominant_category[0] == "INTENSIF":
            rec_content += "REKOMENDASI SEKOLAH:\n"
            rec_content += "• Perkuat program remedial dan bimbingan khusus\n"
            rec_content += "• Tambah jam pelajaran bahasa Inggris\n"
            rec_content += "• Sediakan guru pendamping untuk siswa yang kesulitan\n"
            rec_content += "• Gunakan media pembelajaran yang lebih menarik\n"
        elif dominant_category[0] == "MANDIRI":
            rec_content += "REKOMENDASI SEKOLAH:\n"
            rec_content += "• Kembangkan program pengayaan dan tantangan lebih\n"
            rec_content += "• Siapkan kompetisi dan olimpiade bahasa Inggris\n"
            rec_content += "• Manfaatkan siswa mandiri sebagai tutor sebaya\n"
            rec_content += "• Berikan akses ke sumber belajar tingkat lanjut\n"
        else:
            rec_content += "REKOMENDASI SEKOLAH:\n"
            rec_content += "• Pertahankan standar pembelajaran saat ini\n"
            rec_content += "• Fokus pada pembelajaran diferensiasi\n"
            rec_content += "• Seimbangkan antara remedial dan pengayaan\n"
            rec_content += "• Monitor progress siswa secara berkala\n"
        
        rec_text.insert("1.0", rec_content)
        rec_text.config(state="disabled")
    
    def create_detailed_stats_tab(self, parent, data):
        """Create detailed analysis tab"""
        # Top performers frame
        top_frame = tk.LabelFrame(parent, text="🏆 Top 5 Siswa Terbaik", 
                                 bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"))
        top_frame.pack(fill="x", padx=10, pady=5)
        
        # Sort by score (descending)
        sorted_data = sorted(data, key=lambda x: x['skor'], reverse=True)
        
        # Create table for top 5
        top_columns = ("Rank", "Nama", "Skor", "Kategori")
        top_tree = ttk.Treeview(top_frame, columns=top_columns, show="headings", height=5)
        
        for col in top_columns:
            top_tree.heading(col, text=col, anchor="center")
            top_tree.column(col, width=120, anchor="center")
        
        for i, student in enumerate(sorted_data[:5], 1):
            top_tree.insert("", "end", values=(
                f"#{i}", student['nama'], f"{student['skor']:.1f}", student['kategori']
            ))
        
        top_tree.pack(padx=5, pady=5)
        
        # Bottom performers frame
        bottom_frame = tk.LabelFrame(parent, text="⚠️ 5 Siswa yang Perlu Perhatian", 
                                    bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"))
        bottom_frame.pack(fill="x", padx=10, pady=5)
        
        # Create table for bottom 5
        bottom_tree = ttk.Treeview(bottom_frame, columns=top_columns, show="headings", height=5)
        
        for col in top_columns:
            bottom_tree.heading(col, text=col, anchor="center")
            bottom_tree.column(col, width=120, anchor="center")
        
        for i, student in enumerate(sorted_data[-5:], 1):
            bottom_tree.insert("", "end", values=(
                f"#{i}", student['nama'], f"{student['skor']:.1f}", student['kategori']
            ))
        
        bottom_tree.pack(padx=5, pady=5)
        
        # Analysis insights
        insights_frame = tk.LabelFrame(parent, text="🔍 Insights & Analisis", 
                                      bg="#2b2b2b", fg="white", font=("Arial", 12, "bold"))
        insights_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        insights_text = tk.Text(insights_frame, bg="#1e1e1e", fg="white",
                               font=("Arial", 10), wrap="word")
        insights_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Generate insights
        avg_skor = sum(d['skor'] for d in data) / len(data)
        high_performers = len([d for d in data if d['skor'] >= 70])
        low_performers = len([d for d in data if d['skor'] < 40])
        
        insights_content = f"ANALISIS MENDALAM:\n\n"
        insights_content += f"📊 Rata-rata Skor Kelas: {avg_skor:.1f}/100\n"
        insights_content += f"🏆 Siswa Berprestasi Tinggi: {high_performers} siswa ({high_performers/len(data)*100:.1f}%)\n"
        insights_content += f"⚠️ Siswa Perlu Bantuan: {low_performers} siswa ({low_performers/len(data)*100:.1f}%)\n\n"
        
        insights_content += "TEMUAN PENTING:\n"
        if avg_skor >= 70:
            insights_content += "✅ Kelas menunjukkan performa yang sangat baik\n"
        elif avg_skor >= 50:
            insights_content += "⚡ Kelas menunjukkan performa yang cukup baik\n"
        else:
            insights_content += "🔴 Kelas memerlukan intervensi pembelajaran khusus\n"
        
        if high_performers > len(data) * 0.3:
            insights_content += "✅ Banyak siswa dengan kemampuan tinggi\n"
        
        if low_performers > len(data) * 0.3:
            insights_content += "⚠️ Banyak siswa memerlukan bantuan intensif\n"
        
        insights_content += f"\nSISWA TERBAIK: {sorted_data[0]['nama']} (Skor: {sorted_data[0]['skor']:.1f})\n"
        insights_content += f"PERLU PERHATIAN: {sorted_data[-1]['nama']} (Skor: {sorted_data[-1]['skor']:.1f})\n"
        
        insights_text.insert("1.0", insights_content)
        insights_text.config(state="disabled")
    
    def export_csv(self):
        """Export data to CSV"""
        if not self.results_tree.get_children():
            messagebox.showinfo("Info", "Tidak ada data untuk diekspor!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Simpan Data sebagai CSV"
        )
        
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    # Write header
                    writer.writerow(["No", "Nama", "Kemampuan", "Minat", "Nilai", "Skor", "Kategori", "Waktu"])
                    
                    # Write data
                    for item in self.results_tree.get_children():
                        values = self.results_tree.item(item)['values']
                        writer.writerow(values)
                
                messagebox.showinfo("Sukses", f"Data berhasil diekspor ke:\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal mengekspor data: {str(e)}")
    
    def import_csv(self):
        """Import data from CSV"""
        filename = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Pilih File CSV untuk Diimpor"
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    header = next(reader)  # Skip header
                    
                    imported_count = 0
                    for row in reader:
                        if len(row) >= 8:
                            self.results_tree.insert("", "end", values=row)
                            self.result_counter = max(self.result_counter, int(row[0]))
                            imported_count += 1
                
                self.save_data()
                messagebox.showinfo("Sukses", f"{imported_count} data berhasil diimpor dari:\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal mengimpor data: {str(e)}")
    
    def tampilkan_grafik(self):
        """Display analysis graph"""
        if not MATPLOTLIB_AVAILABLE:
            messagebox.showwarning("Warning", "Matplotlib tidak tersedia. Install matplotlib untuk melihat grafik.")
            return
            
        try:
            kem = self.var_kemampuan.get()
            minat = self.var_minat.get()
            nilai = self.var_nilai.get()
            hasil = prediksi_kebutuhan(kem, minat, nilai)
            
            plt.style.use('dark_background')
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
            
            # Input comparison
            categories = ['Kemampuan\n(0-100)', 'Minat\nx8 (0-80)', 'Nilai\n(0-100)']
            values = [kem, minat*8, nilai]
            colors = ['#ff6b6b', '#4ecdc4', '#45b7d1']
            
            bars = ax1.bar(categories, values, color=colors, alpha=0.8)
            ax1.set_title('Input Values', fontsize=14, fontweight='bold')
            ax1.set_ylabel('Score')
            ax1.set_ylim(0, 100)
            ax1.grid(True, alpha=0.3)
            
            # Add value labels on bars
            for bar, value in zip(bars, values):
                ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                        f'{value:.0f}', ha='center', va='bottom', fontweight='bold')
            
            # Result gauge
            theta = np.linspace(0, np.pi, 100)
            radius = 1
            
            # Background semicircle
            ax2.plot(radius * np.cos(theta), radius * np.sin(theta), 'gray', linewidth=8, alpha=0.3)
            
            # Result arc
            result_theta = np.linspace(0, np.pi * (hasil/100), int(hasil))
            if hasil < 40:
                color = '#ff4444'
            elif hasil < 70:
                color = '#ffaa00'
            else:
                color = '#00ff88'
            
            ax2.plot(radius * np.cos(result_theta), radius * np.sin(result_theta), 
                    color, linewidth=8)
            
            # Needle
            needle_angle = np.pi * (1 - hasil/100)
            ax2.arrow(0, 0, 0.8*np.cos(needle_angle), 0.8*np.sin(needle_angle),
                     head_width=0.05, head_length=0.1, fc='white', ec='white')
            
            ax2.set_xlim(-1.2, 1.2)
            ax2.set_ylim(-0.2, 1.2)
            ax2.set_aspect('equal')
            ax2.axis('off')
            ax2.text(0, -0.1, f'Score: {hasil:.1f}', ha='center', fontsize=16, fontweight='bold')
            ax2.set_title('Learning Need Score', fontsize=14, fontweight='bold')
            
            # Historical data if available
            if self.results_tree.get_children():
                scores = []
                categories_hist = []
                for item in self.results_tree.get_children():
                    values = self.results_tree.item(item)['values']
                    scores.append(float(values[5]))
                    categories_hist.append(values[6])
                
                # Score distribution
                ax3.hist(scores, bins=10, color='#4ecdc4', alpha=0.7, edgecolor='white')
                ax3.set_title('Score Distribution', fontsize=14, fontweight='bold')
                ax3.set_xlabel('Score')
                ax3.set_ylabel('Frequency')
                ax3.grid(True, alpha=0.3)
                
                # Category pie chart
                from collections import Counter
                cat_counts = Counter(categories_hist)
                cat_colors = {'INTENSIF': '#ff4444', 'REGULER': '#ffaa00', 'MANDIRI': '#00ff88'}
                
                labels = list(cat_counts.keys())
                sizes = list(cat_counts.values())
                colors_pie = [cat_colors.get(label, '#888888') for label in labels]
                
                ax4.pie(sizes, labels=labels, colors=colors_pie, autopct='%1.1f%%', startangle=90)
                ax4.set_title('Category Distribution', fontsize=14, fontweight='bold')
            else:
                ax3.text(0.5, 0.5, 'No Historical Data', ha='center', va='center', 
                        transform=ax3.transAxes, fontsize=16)
                ax3.set_title('Score Distribution', fontsize=14, fontweight='bold')
                
                ax4.text(0.5, 0.5, 'No Historical Data', ha='center', va='center', 
                        transform=ax4.transAxes, fontsize=16)
                ax4.set_title('Category Distribution', fontsize=14, fontweight='bold')
            
            plt.tight_layout()
            plt.show()
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menampilkan grafik: {str(e)}")
    
    def cetak_pdf(self):
        """Generate PDF report for current analysis"""
        try:
            nama = self.var_nama.get().strip()
            kem = self.var_kemampuan.get()
            minat = self.var_minat.get()
            nilai = self.var_nilai.get()
            hasil = self.hasil_var.get()
            
            if hasil == "Belum diproses":
                messagebox.showwarning("Warning", "Silakan proses analisis terlebih dahulu!")
                return
            
            file_path = generate_pdf(nama, kem, minat, nilai, hasil)
            messagebox.showinfo("Sukses", f"Laporan berhasil dibuat!\nFile: {file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal membuat laporan: {str(e)}")
    
    def cetak_individual_pdf(self, item_data):
        """Generate PDF for individual student from table data"""
        try:
            no, nama, kemampuan, minat, nilai, skor, kategori, waktu = item_data
            hasil_formatted = f"{kategori} (Skor: {skor})"
            
            file_path = generate_pdf(nama, int(kemampuan), int(minat), int(nilai), hasil_formatted)
            messagebox.showinfo("Sukses", f"Laporan individual berhasil dibuat!\nFile: {file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal membuat laporan individual: {str(e)}")
    
    def reset_form(self):
        """Reset the form"""
        self.var_nama.set("")
        self.var_kemampuan.set(50)
        self.var_minat.set(5)
        self.var_nilai.set(50)
        self.hasil_var.set("Belum diproses")
        self.result_button.config(bg="#666666")
        
        self.desc_text.config(state="normal")
        self.desc_text.delete("1.0", "end")
        self.desc_text.insert("1.0", "Klik 'Proses Analisis' untuk melakukan analisis kebutuhan pembelajaran.\n\n💡 Tips: Anda juga bisa klik teks ini untuk memulai analisis!")
        self.desc_text.config(state="disabled")
        
        # Update labels
        self.update_kemampuan_label(50)
        self.update_minat_label(5)
        self.update_nilai_label(50)
    
    def run(self):
        """Run the application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("Aplikasi ditutup oleh user")
        except Exception as e:
            print(f"Error running application: {e}")
        finally:
            # Save data before closing
            self.save_data()

# === Main Execution ===
if __name__ == "__main__":
    try:
        print("🚀 Memulai Sistem Pakar Pembelajaran Bahasa Inggris...")
        print("📚 SMP Satap 1 Kayangan - Enhanced Version")
        print("-" * 50)
        
        app = EnhancedEnglishLearningExpertSystem()
        app.run()
        
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        input("Press Enter to exit...")
    else:
        print("✅ Aplikasi berhasil ditutup. Terima kasih!")