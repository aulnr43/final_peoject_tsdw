
import numpy as np
import pandas as pd


def clean_hotel_bookings(hotels: pd.DataFrame):
    """Menjalankan pipeline pembersihan & standardisasi (Task C2: DQ-01 s.d. DQ-15)."""
    hotels_clean = hotels.copy()
    log_rows = []

    def catat(dq_id, aksi, n):
        log_rows.append({"dq_id": dq_id, "aksi": aksi, "baris_terdampak": int(n)})

    # DQ-05: tandai duplikat persis sebelum nilai diubah
    hotels_clean["is_duplicate_extra"] = hotels.duplicated(keep="first").astype(int)
    catat("DQ-05", "duplikat persis (salinan ke-2 dst) ditandai, tidak dihapus",
          hotels_clean["is_duplicate_extra"].sum())

    # DQ-10: cek & rapikan spasi teks di hotels.csv
    teks = hotels_clean.select_dtypes(include=["object", "string"]).columns
    n_ubah = 0
    for kol in teks:
        rapi = hotels_clean[kol].str.strip()
        n_ubah += int((rapi.ne(hotels_clean[kol]) & hotels_clean[kol].notna()).sum())
        hotels_clean[kol] = rapi
    catat("DQ-10", "tidak diterapkan ke H1/H2 (memakai hotels.csv; 0 perubahan strip di hotels.csv)", n_ubah)

    # DQ-09 & DQ-03: standardisasi country
    n = (hotels_clean["country"] == "CN").sum()
    hotels_clean["country"] = hotels_clean["country"].replace({"CN": "CHN"})
    catat("DQ-09", "CN -> CHN (kode 3 huruf)", n)

    n = hotels_clean["country"].isna().sum()
    hotels_clean["country"] = hotels_clean["country"].fillna("Unknown")
    catat("DQ-03", "country kosong -> Unknown", n)

    # DQ-11: standardisasi Undefined
    n = (hotels_clean["meal"] == "Undefined").sum()
    hotels_clean["meal"] = hotels_clean["meal"].replace({"Undefined": "SC"})
    catat("DQ-11", "meal Undefined -> SC (readme)", n)
    for kol in ["market_segment", "distribution_channel"]:
        n = (hotels_clean[kol] == "Undefined").sum()
        hotels_clean[kol] = hotels_clean[kol].replace({"Undefined": "Unknown"})
        catat("DQ-11", f"{kol} Undefined -> Unknown", n)

    # DQ-02, DQ-01, DQ-04: missing-data treatment (hasil C1)
    n = hotels_clean["agent"].isna().sum()
    hotels_clean["agent"] = hotels_clean["agent"].map(
        lambda x: "No/Unknown Agent" if pd.isna(x) else str(int(x))
    )
    catat("DQ-02", "agent kosong -> No/Unknown Agent; ID menjadi kategori", n)

    hotels_clean["has_company"] = hotels_clean["company"].notna().astype(int)
    hotels_clean["company"] = hotels_clean["company"].map(
        lambda x: np.nan if pd.isna(x) else str(int(x))
    )
    catat("DQ-01", "tambah has_company; ID kosong tetap kosong", (hotels_clean["has_company"] == 0).sum())

    hotels_clean["children_imputed"] = hotels_clean["children"].isna().astype(int)
    hotels_clean["children"] = hotels_clean["children"].fillna(0).astype(int)
    catat("DQ-04", "children kosong -> 0 + penanda", hotels_clean["children_imputed"].sum())

    # DQ-06: adr negatif -> NaN
    n = (hotels_clean["adr"] < 0).sum()
    hotels_clean.loc[hotels_clean["adr"] < 0, "adr"] = np.nan
    catat("DQ-06", "adr < 0 -> NaN (nilai dikosongkan, baris dipertahankan)", n)

    # DQ-07: keluarkan & arsipkan total tamu = 0
    zero_guests = hotels_clean[["adults", "children", "babies"]].sum(axis=1) == 0
    excluded = hotels.loc[zero_guests].copy()
    hotels_clean = hotels_clean.loc[~zero_guests].copy()
    catat("DQ-07", "total tamu = 0 dikeluarkan dari data processed", len(excluded))

    # DQ-06, DQ-14, DQ-08: penandaan anomali
    hotels_clean["adr_zero"] = (hotels_clean["adr"] == 0).astype(int)
    catat("DQ-06", "adr = 0 ditandai (adr_zero)", hotels_clean["adr_zero"].sum())
    hotels_clean["adr_gt_1000"] = (hotels_clean["adr"] > 1000).astype(int)
    catat("DQ-14", "adr > 1000 ditandai (adr_gt_1000)", hotels_clean["adr_gt_1000"].sum())

    malam = hotels_clean["stays_in_weekend_nights"] + hotels_clean["stays_in_week_nights"]
    hotels_clean["zero_nights"] = (malam == 0).astype(int)
    catat("DQ-08", "total malam = 0 ditandai (zero_nights)", hotels_clean["zero_nights"].sum())

    # DQ-12, DQ-13, DQ-15: konversi tanggal, flag konsistensi tanggal, & tipe kategori
    status_date = pd.to_datetime(hotels_clean["reservation_status_date"], format="%Y-%m-%d")
    arrival_date = pd.to_datetime(
        hotels_clean["arrival_date_year"].astype(str) + "-" + hotels_clean["arrival_date_month"]
        + "-" + hotels_clean["arrival_date_day_of_month"].astype(str),
        format="%Y-%B-%d"
    )
    hotels_clean["reservation_status_date"] = status_date
    hotels_clean["arrival_date"] = arrival_date

    selisih = (status_date - arrival_date).dt.days
    flag = (
        ((hotels_clean["reservation_status"] == "Check-Out") & (selisih != malam))
        | ((hotels_clean["reservation_status"] == "No-Show") & (selisih < 0))
    )
    hotels_clean["status_date_flag"] = flag.astype(int)
    catat("DQ-13", "status vs tanggal tidak sesuai ditandai", flag.sum())
    catat("DQ-15", "outlier lead_time, stays_*, variabel zero-inflated: tidak diubah", 0)

    kolom_kat = [
        "hotel", "meal", "market_segment", "distribution_channel", "deposit_type",
        "customer_type", "reservation_status", "country", "reserved_room_type",
        "assigned_room_type", "agent", "company"
    ]
    hotels_clean[kolom_kat] = hotels_clean[kolom_kat].astype("category")
    catat("DQ-12", "tanggal -> datetime; kolom kode -> category", len(hotels_clean))

    log_df = pd.DataFrame(log_rows).sort_values("dq_id", kind="stable").reset_index(drop=True)
    return hotels_clean, excluded, log_df
