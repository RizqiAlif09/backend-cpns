# Audit Referensi, Sumber BKN, dan Kandidat Tabel

## Ringkasan

- Audit dilakukan terhadap 40 pertanyaan pada `eval/questions.jsonl` dan 1.277 halaman hasil ekstraksi.
- Seluruh 10 butir `jadwal_nasional` salah menunjuk halaman: semua menunjuk halaman 1 atau 2 surat BKN, sedangkan jadwal berada pada halaman 3.
- PDF BKN lokal memiliki tiga halaman. Metadata PDF memuat empat field tanda tangan, dan halaman 2 menyatakan dokumen ditandatangani elektronik dengan sertifikat BSrE. Keberadaan field/teks tersebut belum memvalidasi kriptografis tanda tangan maupun identitas penerbit.
- Satu-satunya URL katalog untuk surat BKN adalah host mirror non-BKN `st-wp.cerehub.id`; status katalog tetap `mirror_nonresmi_perlu_verifikasi`.
- Ada 132 halaman dengan `table_candidate=true` dan `tables=[]`. Ini campuran tabel formasi/jadwal yang kemungkinan nyata dan halaman naratif/daftar yang menjadi false positive. Hasil heuristik bukan pengganti review visual per halaman.
- Sebanyak 19 pertanyaan evaluasi merujuk ke halaman yang termasuk kandidat tabel belum terurai; 10 di antaranya adalah pertanyaan cara daftar.

## Koreksi Acuan Jadwal Nasional

Sepuluh pertanyaan `nasional-01` sampai `nasional-10` menanyakan jadwal seleksi CPNS 2026. Acuan lama berupa cuplikan halaman 1 (surat pengantar) atau halaman 2 (daftar instansi), sehingga tidak menjawab pertanyaan. Jadwal lengkap terdapat pada halaman 3.

Butir jadwal pada halaman 3: pengumuman 25 November–9 Desember 2026; pendaftaran 27 November–21 Desember 2026; seleksi administrasi 27 November 2026–4 Januari 2027; SKD 2–21 Februari 2027; SKB CAT 30 Maret–6 April 2027; dan pengumuman hasil CPNS 15–20 April 2027. Rincian kegiatan lain tetap ada pada tabel halaman tersebut.

Sepuluh butir kini mengarah ke `halaman_acuan: [3]`, menggunakan teks lengkap hasil ekstraksi halaman jadwal, dan berstatus `draf_acuan_perlu_review_manual_dan_verifikasi_sumber`. JSONL divalidasi: 40 record, 10 butir jadwal, semuanya menunjuk halaman 3. Perbaikan acuan tidak membuktikan bahwa dokumen mirror autentik.

## Verifikasi Surat BKN

- Metadata katalog: nomor `7758/B-KS.04.01/SD/K/2026`, tanggal dokumen 24 November 2026, tanggal unduh 9 Desember 2026.
- PDF lokal: tiga halaman; halaman 3 berisi tabel jadwal. Empat widget tanda tangan bertipe Signature terdeteksi pada halaman 1.
- Teks halaman 2 menyebut sertifikat elektronik BSrE, tetapi pemeriksaan ini tidak memvalidasi signature byte-range, rantai sertifikat, pencabutan sertifikat, atau kecocokan file dengan salinan resmi.
- URL yang tercatat hanya mirror pihak ketiga. Keaslian tetap belum terverifikasi sampai PDF dibandingkan dengan unduhan dari kanal resmi BKN atau tanda tangan tervalidasi menggunakan verifier yang memeriksa sertifikat dan integritas dokumen.
- Kanal resmi yang diberikan untuk pembandingan: [BKN](https://www.bkn.go.id/) dan [SSCASN](https://sscasn.bkn.go.id/). SSCASN menampilkan pengumuman "Seleksi CASN Nasional 2026 - Pemenuhan SDM PHTC dan Sektor Prioritas Nasional", tetapi halaman [Dasar Hukum](https://sscasn.bkn.go.id/dasar-hukum/) saat diperiksa menyatakan "Belum ada dasar hukum untuk seleksi ini". Halaman utama menampilkan judul "TIMELINE PENGADAAN" tetapi tidak mengekspos detail jadwal dalam hasil pemeriksaan. Karena belum ditemukan nomor surat 7758 atau unduhan PDF resmi di kanal SSCASN, ini mengonfirmasi adanya seleksi nasional pada portal resmi, bukan keaslian surat mirror atau tanggal-tanggal dalam PDF.
- Halaman utama BKN mengembalikan HTTP 429 pada pemeriksaan otomatis; ini bukan bukti bahwa dokumen tidak tersedia di situs BKN.

## Triase Kandidat Tabel

Pemeriksaan dikelompokkan per PDF dan sinyal teks, tanpa mengubah hasil ekstraksi/OCR. Sinyal istilah formasi seperti jabatan, kualifikasi pendidikan, unit penempatan, atau alokasi dipakai untuk memprioritaskan review; deteksi heuristik bisa melewatkan tabel dengan istilah berbeda dan bisa salah mengklasifikasikan narasi.

Prioritas pertama adalah halaman kandidat yang dirujuk evaluasi. Ada 19 referensi evaluasi pada kandidat tanpa tabel terurai. Contohnya termasuk halaman pendaftaran Kemenkeu (`cara_daftar-08`), serta halaman Kementerian Agama, Kementan, BSSN, dan Kemenhut. Jangan menyimpulkan seluruh halaman ini adalah tabel: beberapa berisi langkah/prosedur atau narasi, sedangkan contoh Kemenhut halaman 2 jelas memuat ringkasan alokasi dan formasi hasil OCR.
Prioritas pertama adalah halaman kandidat yang dirujuk evaluasi. Ada 19 referensi pada 13 pasangan PDF/halaman unik. Pemeriksaan lanjutan dilakukan tanpa OCR ulang: teks dan blok native PDF serta gambar render yang tersedia diperiksa. Klasifikasi visual ringkas dan relevansi acuan:

| ID acuan | Halaman | Bentuk halaman | Relevansi ke pertanyaan evaluasi |
|---|---|---|---|
| `ketentuan_instansi-01` | Kemlu p.1 | Sampul/pengantar pengumuman, bukan tabel | Mendukung konteks seleksi, bukan rincian syarat/formasi/jadwal/SKD; acuan terlalu luas untuk pertanyaan gabungan. |
| `cara_daftar-01` | Kemlu p.7 | Tabel formasi dengan kolom jabatan, kualifikasi, alokasi, dan unit penempatan | Tidak menjawab cara pendaftaran atau dokumen; salah tipe acuan. |
| `cara_daftar-02` | BPK p.3 | Narasi kriteria pelamar dan rujukan ke lampiran, bukan tabel langkah | Tidak menjawab prosedur pendaftaran; salah tipe acuan. |
| `cara_daftar-03` | Siaran pers PANRB p.1 | Siaran pers naratif | Memberi konteks tanggal/total kebutuhan, bukan langkah pendaftaran atau pemenuhan dokumen. |
| `ketentuan_instansi-10` | BKKBN p.1 | Sampul/pengantar pengumuman | Hanya mendukung identitas dan konteks instansi, bukan rincian syarat/formasi yang diminta. |
| `cara_daftar-06` | BKKBN p.2 | Narasi alokasi dan kriteria pelamar | Menyebut lampiran untuk rincian formasi; tidak menjawab prosedur pendaftaran. |
| `ketentuan_instansi-15` | Kementan p.3 | Daftar bernomor persyaratan umum | Mendukung sebagian syarat umum, bukan pendidikan/formasi/pengisian DRH-NIP secara lengkap. |
| `ketentuan_instansi-18` | Kemenkes p.1 | Pengantar pengumuman naratif | Tidak cukup mendukung syarat, pendidikan, dan formasi yang ditanyakan. |
| `cara_daftar-08` | Kehutanan p.9 | Tidak terklasifikasi: halaman PDF image-only di layer teks yang tersedia | Belum dapat memastikan isi/relevansi tanpa pemeriksaan render yang terbaca; jangan gunakan sebagai acuan prosedur sebelum ditinjau manual. |
| `cara_daftar-09` | Lampiran Kemendikdasmen p.3 | Daftar persyaratan umum bernomor | Bukan langkah pendaftaran; paling jauh mendukung persyaratan yang benar-benar tercantum. |
| `cara_daftar-10` | MA p.1 | Pengumuman pembuka naratif | Tidak menjawab prosedur pendaftaran/pemenuhan dokumen. |
| `ketentuan_instansi-20` | Kementerian Koperasi p.1 | Pengantar pengumuman naratif | Tidak cukup mendukung rincian syarat/formasi. |
| `ketentuan_instansi-17` | Kementerian Hukum p.1 | Kop dan pengantar pengumuman | Tidak cukup mendukung syarat, pendidikan, syarat khusus, dan formasi. |

Hasil ini mengonfirmasi satu kandidat tabel yang jelas, Kemlu p.7, tetapi evaluasi menautkannya ke pertanyaan cara daftar. Mayoritas acuan `cara_daftar` yang diperiksa adalah kriteria/daftar persyaratan atau siaran pers, bukan prosedur; mayoritas acuan `ketentuan_instansi` menunjuk sampul/pengantar, bukan halaman rincian syarat/formasi. Karena itu koreksi yang paling berdampak adalah meninjau ulang halaman acuan/teks acuan evaluasi, bukan menambah ekstraksi tabel untuk semua kandidat ini. Kehutanan p.9 tetap ambigu karena PDF tidak menyediakan teks native pada halaman tersebut; tidak ada klaim visual final untuk halaman itu.

Tindak lanjut yang sudah diterapkan: 13 pertanyaan evaluasi yang terdampak (`cara_daftar-01/02/03/06/08/09/10`, `ketentuan_instansi-01/10/15/17/18/20`) diperbarui di `eval/questions.jsonl` ke halaman acuan yang lebih relevan, dengan `jawaban_acuan` hasil ekstraksi halaman tersebut, status `draf_acuan_perlu_review_manual`, dan `catatan_referensi` yang menjelaskan perubahan. Pengecualian: `cara_daftar-03` tetap merujuk halaman 1 karena siaran pers PANRB hanya menyebut kanal/tanggal pendaftaran, bukan prosedur pemenuhan dokumen lengkap. Pertanyaan `ketentuan_instansi` yang bersifat gabungan tetap perlu review manual karena rincian formasi sering berada di lampiran/tabel terpisah.

Jumlah kandidat per PDF, untuk penentuan urutan review:

| Kandidat | PDF |
|---:|---|
| 18 | 00006-PENGUMUMAN PEMBUKAAN SELEKSI PENGADAAN CPNS KEMLU TA 2026-signed.pdf |
| 11 | Pengumuman Pengadaan CPNS Kementerian Kehutanan TA 2026.pdf |
| 10 | PENGUMUMAN_SELEKSI_PENERIMAAN_CPNS_KEMDIKTISAINTEK_TA_2026.pdf |
| 9 | pengumuman-cpns-kementan-tahun-2026.pdf |
| 9 | SELEKSI PENGADAAN CPNS BADAN SIBER DAN SANDI NEGARA TA 2026.pdf |
| 8 | Pengumuman_Pengadaan_CPNS_2026.pdf |
| 7 | PENG-1_2026_Pengadaan_CPNS_2026_signed.pdf |
| 7 | Pengumuman CASN Kemendukbangga-BKKBN Tahun 2026.pdf |
| 7 | pengumuman-seleksi-pengadaan-cpns-kementerian-hukum-t-a-2026.pdf |
| 6 | PELAKSANAAN SELEKSI CPNS BADAN GIZI NASIONAL TA 2026.pdf |
| 6 | Pengumuman Pengadaan CPNS Kementerian HAM TA 2026.pdf |
| 5 | Pengumuman Pengadaan CPNS TA 2026_lamp2.pdf |
| 5 | Pengumuman Pengadaan PNS MA Tahun Anggaran 2026_signed.pdf |
| 4 | Pengumuman CPNS Kementerian Agama Tahun Anggaran 2026.pdf |
| 4 | pengumuman-rekrutmen-cpns-kementerian-keuangan-tahun-2026.pdf |
| 4 | Pengumuman_Seleksi_CalonPNS_2026.pdf |
| 4 | SELEKSI PENERIMAAN CPNS BADAN INTELIJEN NEGARA TA 2026.pdf |
| 3 | Pengumuman CPNS Badan Pemeriksa Keuangan TA 2026.pdf |
| 3 | SELEKSI PENGADAAN CPNS BADAN PUSAT STATISTIK TA 2026.pdf |
| 1 | PANRB_Siaran_Pers_CPNS_2026.pdf |

Jumlah tabel terurai yang tercatat adalah hitungan ekstraksi otomatis; tabel yang terurai belum tentu lengkap atau benar secara semantik. Tahap lanjutan yang aman adalah review visual halaman kandidat prioritas, lalu uji `pdfplumber` dengan strategi garis dan strategi text pada sampel representatif sebelum mengubah extractor atau menjalankan ulang ekstraksi.

## Catatan Evaluasi

Audit awal menemukan 40 pertanyaan dan 31 kombinasi dokumen/halaman acuan. Kecocokan token/teks antara jawaban acuan dan halaman hanya membuktikan teks berasal dari halaman tersebut, bukan bahwa halaman menjawab pertanyaan. Setelah koreksi referensi jadwal, evaluasi backend lokal menghasilkan hybrid 17/40 (0,425) dan leksikal 19/40 (0,475). Sebelum koreksi, hasil terdahulu 29/40 (0,725) memakai acuan jadwal yang salah, sehingga tidak sebanding dan tidak dipakai sebagai baseline berkualitas. Evaluasi PostgreSQL belum diulang karena `DATABASE_URL` tidak tersedia pada sesi ini. Recall adalah metrik retrieval, bukan validasi semantik jawaban; target 0,85 tidak diperlakukan sebagai sasaran wajib.