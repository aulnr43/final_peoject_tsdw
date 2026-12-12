# Final Project Report: Advanced Data Wrangling on Hotel Bookings Demand

**Mata Kuliah:** Teknik Sampling dan Data Wrangling  
**Program Studi:** S1 Sains Data  
**Repositori GitHub:** [https://github.com/aulnr43/final_project_tsdw](https://github.com/aulnr43/final_project_tsdw)  
**Kaggle Notebook:** [Tautan Kaggle Notebook Publik — isi setelah publish]

**Anggota Kelompok:**
1. **Hilmiya Nailatul Izzah** — NRP `5052251007`
2. **Aulia Nailatur Rahmah** — NRP `5052251018`

---

## 1. Ringkasan Eksekutif

Proyek ini mengembangkan *pipeline data wrangling* yang terstruktur, berbasis bukti, modular, dan *reproducible* pada dataset **Hotel Bookings Demand** (`119.390` baris, `32` kolom) untuk menghasilkan dataset tervalidasi siap analisis (`119.210` baris, `46` kolom).

- **Kualitas Data:** Audit awal mengidentifikasi **15 isu (`DQ-01` s.d. `DQ-15`)** pada 7 kategori kualitas data. Setelah preprocessing, seluruh **10 pemeriksaan validasi otomatis** (`src/validation.py`) berstatus **PASS (10/10)**, dengan indikator **Validity meningkat dari 98,78% menjadi 100,00%** dan **Completeness (32 kolom asli) meningkat dari 96,61% menjadi 97,05%**.
- **Sensitivitas Keputusan Preprocessing:** Keputusan mempertahankan duplikat persis (**Keputusan A**, data utama) dibanding membuangnya (**Keputusan B**) mengubah tingkat pembatalan total secara nyata dari **37,08%** menjadi **27,52%** serta menaikkan rata-rata tarif (`adr`) sebesar **+4,46%** (`101,97` → `106,52`), sementara median `adr` lebih stabil (`94,95` → `98,20`).
- **Temuan Utama EDA:** Pembatalan meningkat konsisten seiring panjangnya `lead_time` dan selalu lebih tinggi di `City Hotel` daripada `Resort Hotel`; pola musiman volume pesanan tidak batal per tahun tidak searah dengan lonjakan median tarif musim panas `Resort Hotel` (puncak `180,00` pada Agustus); serta kategori `Non Refund` mencatat tingkat pembatalan anomali sebesar **99,39%** (tamu baru) yang perlu ditafsirkan secara hati-hati karena tidak adanya stempel waktu pencatatan deposit.

---

## 2. Pemahaman Data dan Pertanyaan Analitis (Task A)

### 2.1 Deskripsi & Sumber Dataset
Dataset bersumber dari repositori resmi tugas akhir mata kuliah (*Antonio, de Almeida, & Nunes, 2019 — Data in Brief*) yang mencatat reservasi dua hotel di Portugal selama **Juli 2015 – Agustus 2017** (26 bulan):

| File (`data/raw/`) | Isi | Baris | Kolom |
|---|---|---:|---:|
| `H1.csv` | Resort Hotel | 40.060 | 31 |
| `H2.csv` | City Hotel | 79.330 | 31 |
| `hotels.csv` | Gabungan H1 & H2 + kolom `hotel` | 119.390 | 32 |

- **Unit observasi:** 1 baris = 1 pemesanan hotel (*Check-Out*, *Canceled*, atau *No-Show*). Tidak tersedia kolom ID pemesanan unik.
- **Verifikasi hubungan tabel:** Pengujian sel demi sel pada `notebooks/01_data_understanding.ipynb` membuktikan bahwa `H1.csv` + `H2.csv` (setelah menghapus spasi berlebih dan mengubah teks `'NULL'` menjadi `NaN`) memiliki **0 sel berbeda** terhadap `hotels.csv`. Seluruh tahap lanjutan menggunakan `hotels.csv` sambil tetap menjaga seluruh file mentah utuh di `data/raw/`.
- **Kamus data & diagram alur:** Terdokumentasi pada `reports/data_dictionary.csv` (32 variabel) dan `figures/workflow_diagram.png`.

### 2.2 Tiga Pertanyaan Analitis
1. Bagaimana tingkat pembatalan (`is_canceled`) di `Resort Hotel` dan `City Hotel` berbeda menurut kelompok jarak pemesanan (`lead_time`: `0-7`, `8-30`, `31-90`, `91-180`, dan `> 180` hari) serta segmen pasar (`market_segment`), dengan menampilkan jumlah pesanan (`n`) pada tiap kelompok?
2. Bagaimana pola bulanan rata-rata jumlah pesanan yang tidak dibatalkan (`is_canceled == 0`) per tahun di `Resort Hotel` dan `City Hotel` selama periode Juli 2015 – Agustus 2017, dan apakah median tarif per malam (`adr`) pada pesanan tidak dibatalkan yang menginap mengikuti pola yang sama?
3. Seberapa besar perbedaan tingkat pembatalan (`is_canceled`) menurut jenis deposit (`deposit_type`), dan apakah pola perbedaan tersebut tetap terlihat setelah dibandingkan dengan status tamu berulang (`is_repeated_guest`) beserta jumlah pesanan tiap kelompok?

---

## 3. Penilaian Kualitas Data (Task B)

Audit pada `notebooks/02_quality_assessment.ipynb` menginvestigasi **7 kategori kualitas data** dan mencatat **15 isu (`DQ-01` s.d. `DQ-15`)** pada `reports/quality_issue_log.csv`.

### 3.1 Ringkasan Temuan Utama (Error Nyata vs Observasi Tidak Biasa)
- **Missing values (`DQ-01` s.d. `DQ-04`):** Terjadi pada 4 kolom — `company` (`112.593` / `94,31%`), `agent` (`16.340` / `13,69%`), `country` (`488` / `0,41%`), dan `children` (`4` baris). Uji silang dan uji *Chi-Square* menunjukkan kekosongan `agent` berkaitan sangat kuat dengan `distribution_channel` ($\chi^2 = 54.512,0$) dan `market_segment` ($\chi^2 = 52.752,7$), sehingga hipotesis MCAR ditolak.
- **Duplicates (`DQ-05`):** Terdapat **31.994 duplikat persis (26,80%)** dan **36.078 potensi duplikat** pada 15 atribut inti pemesanan. Duplikat terkonsentrasi pada `Groups` (`84,36%`), `Non Refund` (`98,14%`), dan `City Hotel` (`40,02%`). Tanpa ID unik, duplikat tidak dapat dipastikan sebagai error input.
- **Invalid values (`DQ-06` s.d. `DQ-08`):** Error nyata meliputi **180 baris tanpa tamu** (`adults + children + babies = 0`) dan **1 baris tarif negatif** (`adr = -6,38`). Sebaliknya, `adr = 0` (`1.959` baris) dan `total malam = 0` (`715` baris) berpotensi valid (*complimentary* / *day use*), sehingga ditangani dengan penanda (*flag*).
- **Inconsistent categories & format (`DQ-09` s.d. `DQ-11`):** Kode negara China terpecah antara `CN` (`1.279` baris) dan `CHN` (`999` baris); label `Undefined` muncul pada `meal` (`1.169`), `distribution_channel` (`5`), dan `market_segment` (`2`); serta `H1.csv`/`H2.csv` mengandung spasi *padding* dan teks `'NULL'`.
- **Incorrect data types (`DQ-12`):** Tanggal masih bertipe string; `children`, `agent`, dan `company` terbaca `float64`.
- **Structural inconsistency (`DQ-13`):** 27 baris *Check-Out* memiliki selisih tanggal tidak sama dengan lama menginap, dan 1 baris *No-Show* tercatat sebelum tanggal kedatangan (`0` inkonsistensi antara `reservation_status` dan `is_canceled`).
- **Outliers (`DQ-14`, `DQ-15`):** `adr` maksimum `5.400` (p99 `252,00`, tertinggi kedua `510`) dan `lead_time` maksimum `737` hari dibedakan dari error pasti melalui penandaan dan penggunaan statistik robust (median).

### 3.2 Empat Indikator Kualitas Data Baseline (`reports/data_quality_indicators.csv`)

| Indikator | Baseline (%) | Ringkasan Bukti |
|---|---:|---|
| **Completeness** | 96,61% | 129.425 sel kosong dari 3.820.480 sel (99,62% berasal dari `company` & `agent`) |
| **Uniqueness** | 73,20% | 31.994 baris duplikat persis dari 119.390 baris |
| **Validity** | 98,78% | 1.460 baris melanggar aturan domain (`tamu=0`, `adr<0`, atau kode `CN`) |
| **Consistency** | 99,98% | 28 baris tidak konsisten pada tanggal status |

---

## 4. Pembersihan, Transformasi, Integrasi, dan Sensitivitas (Task C)

Seluruh pipeline diimplementasikan di `notebooks/03_cleaning_transformation.ipynb` dan dimodularisasi ke **`src/cleaning.py`** serta **`src/transformation.py`** (terverifikasi 100% identik dengan output notebook).

### 4.1 Perbandingan Strategi Missing-Data (`C1`)
Lima strategi dibandingkan untuk `agent` (dilengkapi *artificial masking* 10% berulang 5 kali pada `reports/missing_masking_evaluation.csv` dan `reports/missing_strategy_comparison.csv`):

| Strategi | Baris Dipakai | Tingkat Batal (%) | ID Agen Karangan | Evaluasi Masking / Dampak |
|---|---:|---:|---:|---|
| **S1: Complete-case** | 103.050 (86,31%) | 39,00% | 0 | Membuang 13,69% data; pergeseran segmen maks 7,16 pp |
| **S2: `No/Unknown Agent` (Dipilih)** | **119.390 (100%)** | **37,04%** | **0** | **Tanpa distorsi distribusi & sesuai asumsi *not applicable*** |
| **S3: Modus global** | 119.390 (100%) | 37,04% | 16.340 | Akurasi 3,41%, TVD 0,9659, perubahan $\chi^2$ −51,44%, porsi agen 9 melonjak ke 40,46% |
| **S4: Modus per kelompok** | 119.390 (100%) | 37,04% | 16.340 | Akurasi 65,62%, macro-F1 0,0502, TVD 0,3223 |
| **S5: Undian per kelompok** | 119.390 (100%) | 37,04% | 16.340 | Akurasi 54,23%, macro-F1 0,0555, TVD 0,0501 |

Untuk kolom lain: `country` kosong diisi `Unknown` (menghindari bias ke `PRT`), `children` kosong (`4` baris) diisi `0` + flag `children_imputed`, dan `company` dipertahankan `NaN` dengan indikator biner `has_company`.

### 4.2 Cleaning, Standardization, Transformation, & Integration (`C2`–`C4`)
- **Cleaning (`src/cleaning.py` → `data/interim/hotels_after_c2.csv.gz`):** Menandai duplikat (`is_duplicate_extra`) sebelum transformasi; memetakan `CN → CHN`, `meal Undefined → SC`, `market_segment`/`distribution_channel Undefined → Unknown`; mengubah `adr < 0 → NaN`; mengeluarkan dan mengarsipkan 180 baris tanpa tamu ke `reports/excluded_zero_guests.csv` (`119.390 → 119.210` baris); menambahkan flag `adr_zero`, `adr_gt_1000`, `zero_nights`, dan `status_date_flag`; serta mengonversi tanggal (`arrival_date`, `reservation_status_date`) dan kolom kategorikal.
- **Transformation (`src/transformation.py` → `data/processed/hotels_processed.csv.gz`):** 5 operasi diterapkan — (1) konstruksi fitur & tanggal (`total_malam`, `total_tamu`, `ada_anak_bayi`, `bulan_datang`, `kuartal_datang`), (2) *filtering* subset menginap (`118.564` baris) & tidak batal (`74.388` baris), (3) *binning* `kelompok_lead_time` (5 rentang), (4) agregasi & pemeringkatan segmen pasar (`reports/c3_ranking_segmen.csv`), dan (5) tabel *pivot* tingkat batal hotel × kuartal.
- **Data Integration (`C4` → `reports/c4_ringkasan_bulanan.csv`):** Dua tabel turunan bulanan (Tabel A: volume & pembatalan; Tabel B: median ADR dari pesanan menginap) digabungkan dengan kunci `(hotel, arrival_date_year, arrival_date_month)` memakai `merge(..., validate="one_to_one")`, menghasilkan 52 baris (2 hotel × 26 bulan) dengan 0 kunci ganda dan total pesanan cocok 100% (`119.210`).

### 4.3 Analisis Sensitivitas (`C5` — `reports/c5_sensitivitas.csv`)

| Skenario | Jumlah Baris | Batal Semua (%) | Batal Resort (%) | Batal City (%) | Median ADR | Mean ADR |
|---|---:|---:|---:|---:|---:|---:|
| **A: Duplikat dipertahankan (Utama)** | 119.210 | 37,08% | 27,77% | 41,79% | 94,95 | 101,97 |
| **B: Duplikat dibuang** | 87.230 | 27,52% | 23,48% | 30,10% | 98,20 | 106,52 |

Selain itu, pengecualian outlier `adr = 5.400` mempertahankan median di `94,95` dan hanya menggeser rata-rata dari `101,97` menjadi `101,93`. **Keputusan A** ditetapkan sebagai dataset utama dengan kolom `is_duplicate_extra` agar pemesanan rombongan yang sah tidak hilang, sedangkan **Keputusan B** dilaporkan sebagai pembanding di EDA.

---

## 5. Validasi Data dan Reproduksibilitas (Task D)

Validasi pada `notebooks/04_validation_eda.ipynb` menggunakan **`src/validation.py`** yang menjalankan **10 pemeriksaan otomatis** (`reports/validation_results.csv`):
1. `Required columns` — **PASS**
2. `Date data types` — **PASS**
3. `Missing value treatment` (`agent`, `country`, `children`) — **PASS**
4. `Numeric domain constraints` — **PASS**
5. `Categorical and binary values` (termasuk 0 `CN` dan 0 `Undefined`) — **PASS**
6. `Zero guests` — **PASS**
7. `Derived variables consistency` — **PASS**
8. `Quality flags consistency` — **PASS**
9. `Duplicate flag` — **PASS**
10. `Row structure` (berkurang tepat 180 baris) — **PASS**

### Perbandingan 4 Indikator Kualitas Data Sebelum vs Sesudah (`reports/quality_indicators_before_after.csv`)

| Indikator (32 Kolom Asli) | Sebelum (%) | Sesudah (%) | Perubahan |
|---|---:|---:|---:|
| **Completeness** | 96,61% | 97,05% | +0,44 poin % |
| **Uniqueness** | 73,20% | 73,17% | −0,03 poin % *(duplikat dipertahankan dengan flag)* |
| **Validity** | 98,78% | **100,00%** | **+1,22 poin %** |
| **Consistency** | 99,98% | 99,98% | 0,00 poin % *(27 baris ditandai `status_date_flag`)* |

Seluruh alur kerja berjalan secara *reproducible* dari `data/raw/hotels.csv` dengan *relative paths*, dependensi terdokumentasi di `requirements.txt`, versi environment di `reports/environment_versions.csv`, dan log di `reports/reproducibility_log.csv`.

---

## 6. Analisis Data Eksploratif dan Interpretasi (Task E)

1. **Jawaban Pertanyaan 1 (`lead_time`, tipe hotel, & segmen pasar):**
   - Tingkat pembatalan meningkat tajam seiring bertambahnya `lead_time` pada kedua hotel, dan `City Hotel` selalu lebih tinggi daripada `Resort Hotel` di seluruh rentang: `0–7 hari` (**12,2% vs 6,5%**), `8–30 hari` (**30,9% vs 21,9%**), `31–90 hari` (**39,9% vs 32,5%**), `91–180 hari` (**48,0% vs 37,4%**), hingga `> 180 hari` (**64,1% vs 41,6%**).
   - Pada kombinasi ber-sampel memadai (`n >= 30`), segmen **`Groups`** (`68,92%` di City Hotel, `n = 13.959`; `42,42%` di Resort Hotel, `n = 5.832`) dan **`Online TA`** (`37,45%` City; `35,24%` Resort) menjadi pendorong utama pembatalan, sedangkan `Direct` (`17,39%` City; `13,49%` Resort) jauh lebih rendah. Tujuh kombinasi dengan `n < 30` (misal `Unknown`, `n = 2`) ditandai agar tidak digeneralisasi.
2. **Jawaban Pertanyaan 2 (Pola bulanan pesanan tidak batal vs median `adr`):**
   - Karena data mencakup Juli 2015 – Agustus 2017 (Juli & Agustus meliputi 3 tahun, bulan lain 2 tahun), volume pesanan tidak batal dinormalisasi per tahun.
   - Rata-rata pesanan tidak batal/tahun memuncak pada **May** (`2.266,0`), **June** (`2.174,0`), dan **October** (`2.143,0`) di `City Hotel`, serta pada **March** (`1.271,0`), **October** (`1.266,5`), dan **April** (`1.265,0`) di `Resort Hotel`.
   - Pola median `adr` **tidak mengikuti pola volume**: median `adr` `Resort Hotel` melonjak tajam pada musim panas **August** (`180,00`) dan **July** (`146,95`) dibandingkan titik terendah **January** (`46,00`) dan **November** (`46,40`), sedangkan `City Hotel` jauh lebih stabil (`79,20–118,50`).
3. **Jawaban Pertanyaan 3 (Jenis deposit & status tamu berulang):**
   - `Non Refund` mencatat tingkat pembatalan tertinggi (**99,39%** pada tamu baru, `n = 14.523`; **93,75%** pada tamu berulang, `n = 64`), jauh di atas `No Deposit` (**28,95%** & **13,29%**) maupun `Refundable` (**22,78%** & **0,00%** dengan `n = 4`).
   - Pada setiap kategori deposit, tamu berulang cenderung lebih jarang membatalkan dibandingkan tamu baru, namun proporsi tamu berulang sangat kecil (`3.755` vs `115.455`).
4. **Pengaruh Preprocessing pada Hasil EDA:**
   - Membuang duplikat (Keputusan B) menurunkan tingkat pembatalan keseluruhan dari **37,08% → 27,52%** dan pembatalan `Non Refund` dari **99,36% → 94,70%**, serta menaikkan rata-rata ADR dari **101,97 → 106,52** (+4,46%). Pembatasan rentang tampilan `0–500` pada pesanan menginap (`total_malam > 0`, sesuai `DQ-08`) mencegah 3 nilai ekstrem (`adr > 500`, maks `5.400`) meratakan visualisasi sebaran tarif.

---

## 7. Keterbatasan, Bias Preprocessing, dan Kesimpulan

### Keterbatasan & Potensi Bias
1. **Sifat observasional:** Seluruh temuan merupakan asosiasi deskriptif, bukan hubungan sebab-akibat.
2. **Tidak adanya ID pemesanan unik:** Penandaan duplikat bergantung pada kecocokan seluruh atribut, sehingga pilihan menyimpan (A) atau membuang (B) duplikat secara langsung memengaruhi proporsi pembatalan.
3. **Anomali pencatatan `Non Refund`:** Dataset tidak memuat waktu pencatatan status deposit, sehingga tingkat pembatalan `99,39%` pada `Non Refund` menjadi pertanyaan terbuka yang tidak dapat dijelaskan kausalitasnya dari data ini saja.
4. **Ketidakseimbangan ukuran kelompok:** Tamu berulang (`3.755`), kategori `Refundable` (`162`), dan 7 sel di Q1 (`n < 30`) berjumlah sangat kecil sehingga tidak dapat digeneralisasi.
5. **Asumsi kerja *not applicable* pada `agent` & `company`:** Sebagian kecil kekosongan (misal `0,62%` `Online TA` tanpa `agent`) tidak diketahui penyebab pastinya.

### Kesimpulan
Pipeline *data wrangling* yang dibangun berhasil mengubah data mentah reservasi hotel menjadi produk data tervalidasi (`10/10 PASS`, *Validity* `100%`), terdokumentasi secara transparan, modular (`src/`), dan dapat direproduksi penuh baik secara lokal maupun pada publikasi Kaggle.
