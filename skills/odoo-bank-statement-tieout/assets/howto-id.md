# Cara pakai (Bahasa Indonesia)

Salin ke sheet "Cara pakai (ID)" di workbook, satu paragraf per baris. Ganti <...> dengan jurnal dan akun proyek.

Tujuan: setiap baris mutasi bank <jurnal> dari <awal periode> sampai <akhir periode> dipetakan ke transaksi di Odoo.
Baris setelah <akhir periode> hanya informasi (Period = "<bulan> (info)"): bulan masih terbuka dan mutasinya belum lengkap.

Satu sheet per bank. Kolom Status:
  Matched = sudah direkonsiliasi dengan faktur, tagihan, pembayaran atau jurnal. Kolom Document(s) menunjukkan dokumennya.
  Matched (partial) = sudah dikaitkan, tetapi masih ada sisa (kolom Residual). Biasanya salah nominal, biaya bank atau kurs. Periksa.
  Transfer = perpindahan dana antar rekening sendiri (<akun transfer internal>); kedua sisinya sudah dipasangkan.
  Transfer open = <akun transfer internal>, belum ada pasangan. Document(s) berisi usulan pasangan (nominal sama, rekening lain, maksimal <N> hari). Hanya usulan, belum terhubung.
  Receipt unmatched = uang masuk pelanggan di <akun penerimaan belum dicocokkan> yang belum cocok dengan faktur. Faktur terbuka dengan nominal sama ditampilkan sebagai kandidat; jika tidak ada, "menunggu akuntan".
  Suspense = <akun suspense>, belum diklasifikasi. Kolom Account berisi saran akun, Confidence tingkat keyakinannya. Jika sudah ada draft, nomornya muncul di Document(s) dengan awalan DRAFT.
  Cancelled = entri dibatalkan di Odoo, tidak berpengaruh ke buku besar.
  Review = tidak cocok dengan pola di atas; periksa langsung di Odoo.

Kolom "On statement file": Yes = baris ada di file bank; No = baris ada di Odoo tetapi tidak ada di file bank (misalnya pembayaran yang diketik manual sebagai baris bank). Periksa baris "No" lebih dulu.

Link: Prod URL membuka entri di produksi; Local URL membuka salinan lokal (id sama, karena salinan lokal adalah restore dari dump produksi).

Yang diisi Finance: kolom DECISION pada baris yang butuh tindakan.
  Confirm = draft atau usulan sudah benar. Change = benar sebagian: tulis perubahannya di Note (mitra, akun). Reject = salah, draft dihapus.
  Draft: faktur untuk uang masuk, tagihan vendor untuk uang keluar. Mitra "<mitra placeholder>" berarti mitra belum diketahui: isi mitra yang benar di Odoo sebelum Confirm.
  <Baris pajak: "Tidak ada pajak di draft mana pun; perusahaan belum terdaftar pajak." atau aturan pajak yang sudah dikonfirmasi.>

Alur: Finance mengisi DECISION -> akuntan menyetujui -> pemilik memberi go untuk produksi -> baru draft diposting dan direkonsiliasi. Peta ini tidak memposting apa pun.
Peta ini hanya membaca data. Jalankan ulang setelah ada perubahan di Odoo; status dan link diperbarui.

Pemeriksaan: sheet Summary memuat dua lapis. "Map = Odoo" harus OK semua. "Odoo = bank files" mencantumkan setiap GAP antara Odoo dan file bank; GAP adalah temuan yang perlu diselesaikan, bukan kesalahan workbook ini.
