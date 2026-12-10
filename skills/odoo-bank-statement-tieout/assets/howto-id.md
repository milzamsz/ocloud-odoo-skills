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

Kolom "On statement file": Yes = baris ada di file bank; No = baris ada di Odoo tetapi tidak ada di file bank (misalnya pembayaran yang diketik manual sebagai baris bank). Periksa baris "No" lebih dulu. Ambiguous = tanggal dan nominal yang sama muncul dengan jumlah berbeda di Odoo dan di file bank. Not covered = file bank tidak mencakup tanggal itu; minta filenya sebelum menilai baris tersebut.

Link: Prod URL membuka entri di produksi; Local URL membuka salinan lokal (id sama, karena salinan lokal adalah restore dari dump produksi).

Yang diisi Finance: kolom DECISION pada baris yang butuh tindakan.
  Confirm = usulan sudah benar. Change = benar sebagian: tulis perubahannya di Note (mitra, akun). Reject = salah, usulan dibatalkan.
  Usulan untuk baris suspense: faktur untuk penjualan yang sudah dipastikan, tagihan vendor untuk pembelian yang sudah dipastikan; transfer, refund dan pinjaman punya usulan sendiri. Mitra "<mitra placeholder>" berarti mitra belum diketahui: sebutkan mitra yang benar sebelum Confirm.
  <Baris pajak: "Tidak ada pajak di dokumen usulan mana pun; perusahaan belum terdaftar pajak." atau aturan pajak yang sudah dikonfirmasi.>

Alur: Finance mengisi DECISION -> akuntan menyetujui -> pemilik mengizinkan produksi -> prosedur koreksi terpisah yang sudah disetujui menjalankan usulan yang dikonfirmasi. Peta ini tidak mengubah apa pun di Odoo.
Peta ini hanya membaca data. Jalankan ulang setelah ada perubahan di Odoo; status dan link diperbarui.

Pemeriksaan: sheet Summary memuat tiga kelompok. "Map = Odoo" harus OK semua. "Roll-forward" mencantumkan entri bank tanpa baris mutasi. "Odoo = bank files" mencantumkan setiap GAP dua arah (ada di Odoo tapi tidak di file bank, ada di file bank tapi tidak di Odoo); GAP adalah temuan yang perlu diselesaikan, bukan kesalahan workbook ini.
