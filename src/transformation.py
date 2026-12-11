
import numpy as np
import pandas as pd


def transform_hotel_bookings(hotels_clean: pd.DataFrame):
    """Menjalankan transformasi fitur, subsetting, binning, ranking, dan pivot (Task C3)."""
    df = hotels_clean.copy()

    # C3.1 Feature construction & ekstraksi tanggal
    df["total_malam"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["total_tamu"] = df["adults"] + df["children"] + df["babies"]
    df["ada_anak_bayi"] = ((df["children"] + df["babies"]) > 0).astype(int)
    df["bulan_datang"] = df["arrival_date"].dt.month
    df["kuartal_datang"] = df["arrival_date"].dt.quarter

    # C3.2 Filtering & subsetting
    menginap = df[(df["total_malam"] > 0) & (df["adr"].notna())]
    tidak_batal = menginap[menginap["is_canceled"] == 0]

    # C3.3 Binning & grouping lead_time
    batas = [-1, 7, 30, 90, 180, np.inf]
    nama_kelompok = ["0-7 hari", "8-30 hari", "31-90 hari", "91-180 hari", "> 180 hari"]
    df["kelompok_lead_time"] = pd.cut(df["lead_time"], bins=batas, labels=nama_kelompok)

    tabel_lead = (
        df.groupby("kelompok_lead_time", observed=True)["is_canceled"]
        .agg(jumlah="count", tingkat_batal="mean")
    )
    tabel_lead["tingkat_batal"] = (tabel_lead["tingkat_batal"] * 100).round(2)

    # C3.4 Aggregation, sorting, dan ranking segmen
    segmen = (
        df.groupby("market_segment", observed=True)["is_canceled"]
        .agg(jumlah="count", tingkat_batal="mean")
    )
    segmen["tingkat_batal"] = (segmen["tingkat_batal"] * 100).round(2)
    segmen = segmen[segmen["jumlah"] >= 100].sort_values("tingkat_batal", ascending=False)
    segmen["peringkat"] = segmen["tingkat_batal"].rank(method="min", ascending=False).astype(int)

    # C3.5 Pivot hotel x kuartal
    pivot_batal = (
        df.pivot_table(
            index="hotel", columns="kuartal_datang",
            values="is_canceled", aggfunc="mean", observed=True
        ) * 100
    )

    return df, menginap, tidak_batal, tabel_lead, segmen, pivot_batal


def integrate_monthly_summary(df: pd.DataFrame, menginap: pd.DataFrame):
    """Membangun dan menggabungkan 2 tabel turunan bulanan (Task C4)."""
    kunci = ["hotel", "arrival_date_year", "arrival_date_month"]

    tabel_a = (
        df.groupby(kunci, observed=True)
        .agg(jumlah_pesanan=("is_canceled", "count"), jumlah_batal=("is_canceled", "sum"))
        .reset_index()
    )
    tabel_a["tingkat_batal"] = (tabel_a["jumlah_batal"] / tabel_a["jumlah_pesanan"] * 100).round(2)

    tabel_b = (
        menginap.groupby(kunci, observed=True)["adr"]
        .median().round(2).rename("median_adr").reset_index()
    )

    assert len(tabel_b) == len(tabel_a), "jumlah kelompok tabel_b tidak sama dengan tabel_a"
    assert tabel_b["median_adr"].notna().all(), "ada kelompok menginap tanpa median_adr"

    tabel_gabung = tabel_a.merge(tabel_b, on=kunci, how="left", validate="one_to_one")
    assert tabel_gabung.duplicated(kunci).sum() == 0, "ada kunci ganda"
    assert tabel_gabung["jumlah_pesanan"].sum() == len(df), "jumlah pesanan tidak sama"

    return tabel_a, tabel_b, tabel_gabung
