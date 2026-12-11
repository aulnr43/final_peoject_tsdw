
import pandas as pd


def make_result(name, passed, details):
    """Menyimpan nama pemeriksaan, status, dan keterangannya."""
    return {
        "validation": name,
        "status": "PASS" if passed else "FAIL",
        "details": details
    }


# 1. Memastikan semua kolom yang dibutuhkan tersedia

def validate_required_columns(data):

    required = [
        "hotel",
        "is_canceled",
        "is_repeated_guest",
        "adults",
        "children",
        "babies",
        "adr",
        "lead_time",
        "agent",
        "company",
        "country",
        "arrival_date",
        "reservation_status_date",
        "stays_in_weekend_nights",
        "stays_in_week_nights",
        "total_malam",
        "total_tamu",
        "ada_anak_bayi",
        "adr_zero",
        "adr_gt_1000",
        "zero_nights",
        "is_duplicate_extra"
    ]

    missing = [
        col for col in required
        if col not in data.columns
    ]

    return make_result(
        "Required columns",
        len(missing) == 0,
        "Semua kolom wajib tersedia"
        if not missing
        else f"Kolom tidak ditemukan: {missing}"
    )


# 2. Memeriksa tipe data pada kolom tanggal

def validate_date_types(data):

    columns = [
        "arrival_date",
        "reservation_status_date"
    ]

    missing = [
        col for col in columns
        if col not in data.columns
    ]

    wrong_type = [
        col for col in columns
        if col in data.columns
        and not pd.api.types.is_datetime64_any_dtype(
            data[col]
        )
    ]

    invalid_dates = [
        col for col in columns
        if col in data.columns
        and pd.api.types.is_datetime64_any_dtype(
            data[col]
        )
        and data[col].isna().any()
    ]

    passed = (
        len(missing) == 0
        and len(wrong_type) == 0
        and len(invalid_dates) == 0
    )

    return make_result(
        "Date data types",
        passed,
        "Kolom tanggal bertipe datetime dan tidak memiliki NaT"
        if passed
        else (
            f"Missing columns: {missing}; "
            f"Wrong types: {wrong_type}; "
            f"Invalid dates: {invalid_dates}"
        )
    )


# 3. Memeriksa missing value pada kolom yang wajib terisi

def validate_missing_treatment(data):
    required_not_missing = ["agent", "country", "children"]
    missing_counts = data[required_not_missing].isna().sum()
    failed = missing_counts[missing_counts > 0]
    passed = failed.empty

    return make_result(
        "Missing value treatment",
        passed,
        "Tidak ada missing value pada agent, country, dan children"
        if passed
        else f"Missing value ditemukan: {failed.to_dict()}"
    )


# 4. Memastikan nilai numerik sesuai dengan batas yang ditentukan

def validate_numeric_domains(data, original_data=None):

    columns = [
        "lead_time",
        "adults",
        "children",
        "babies",
        "stays_in_weekend_nights",
        "stays_in_week_nights"
    ]

    missing_columns = [
        col for col in columns + ["adr"]
        if col not in data.columns
    ]

    if missing_columns:
        return make_result(
            "Numeric domain constraints",
            False,
            f"Kolom tidak ditemukan: {missing_columns}"
        )

    failed = {}

    # Memeriksa kolom numerik selain ADR
    for col in columns:

        values = pd.to_numeric(
            data[col],
            errors="coerce"
        )

        invalid = values.isna() | (values < 0)

        if invalid.any():
            failed[col] = int(invalid.sum())

    # ADR boleh memiliki nilai kosong karena ADR negatif
    # memang diubah menjadi NaN pada preprocessing Task C
    adr = pd.to_numeric(
        data["adr"],
        errors="coerce"
    )

    if (adr.dropna() < 0).any():
        failed["adr_negative"] = int(
            (adr.dropna() < 0).sum()
        )

    # Memastikan jumlah ADR kosong sesuai dengan hasil cleaning
    if original_data is not None:

        original_adr = pd.to_numeric(
            original_data["adr"],
            errors="coerce"
        )

        expected_missing = (
            original_adr.isna().sum()
            + (original_adr < 0).sum()
        )

        actual_missing = adr.isna().sum()

        if actual_missing != expected_missing:
            failed["adr_missing_mismatch"] = (
                f"Expected: {expected_missing}, "
                f"Actual: {actual_missing}"
            )

    passed = len(failed) == 0

    return make_result(
        "Numeric domain constraints",
        passed,
        "Nilai numerik memenuhi batas yang ditentukan. "
        "ADR negatif sudah ditangani sesuai preprocessing Task C."
        if passed
        else f"Nilai tidak sesuai: {failed}"
    )


# 5. Memastikan nilai kategori dan variabel biner sesuai ketentuan

def validate_categorical_values(data):

    allowed_values = {
        "is_canceled": [0, 1],
        "is_repeated_guest": [0, 1],
        "hotel": ["City Hotel", "Resort Hotel"]
    }

    failed = {}

    for col, allowed in allowed_values.items():

        if col not in data.columns:
            failed[col] = "Kolom tidak ditemukan"
            continue

        invalid = ~data[col].isin(allowed)

        if invalid.any():
            failed[col] = int(invalid.sum())

    if "country" in data.columns and (data["country"] == "CN").any():
        failed["country_CN"] = int((data["country"] == "CN").sum())

    for col in ["meal", "market_segment", "distribution_channel"]:
        if col in data.columns and (data[col] == "Undefined").any():
            failed[f"{col}_Undefined"] = int((data[col] == "Undefined").sum())

    passed = len(failed) == 0

    return make_result(
        "Categorical and binary values",
        passed,
        "Semua nilai kategori sesuai domain"
        if passed
        else f"Nilai tidak valid: {failed}"
    )


# 6. Memastikan tidak ada pemesanan tanpa tamu

def validate_zero_guests(data):

    guest_columns = [
        "adults",
        "children",
        "babies"
    ]

    missing_columns = [
        col for col in guest_columns
        if col not in data.columns
    ]

    if missing_columns:
        return make_result(
            "Zero guests",
            False,
            f"Kolom tidak ditemukan: {missing_columns}"
        )

    total_guests = data[
        guest_columns
    ].sum(axis=1, min_count=3)

    zero_guests = int(
        (total_guests == 0).sum()
    )

    passed = (
        total_guests.notna().all()
        and zero_guests == 0
    )

    return make_result(
        "Zero guests",
        passed,
        "Tidak ditemukan pemesanan tanpa tamu"
        if passed
        else f"Ditemukan {zero_guests} pemesanan tanpa tamu"
    )


# 7. Mengecek apakah variabel turunan sudah dihitung dengan benar

def validate_derived_columns(data):

    required = [
        "stays_in_weekend_nights",
        "stays_in_week_nights",
        "adults",
        "children",
        "babies",
        "total_malam",
        "total_tamu",
        "ada_anak_bayi"
    ]

    missing = [
        col for col in required
        if col not in data.columns
    ]

    if missing:
        return make_result(
            "Derived variables consistency",
            False,
            f"Kolom tidak ditemukan: {missing}"
        )

    expected_nights = (
        data["stays_in_weekend_nights"]
        + data["stays_in_week_nights"]
    )

    expected_guests = (
        data["adults"]
        + data["children"]
        + data["babies"]
    )

    expected_children = (
        (
            data["children"]
            + data["babies"]
        ) > 0
    ).astype(int)

    checks = {
        "total_malam": data["total_malam"].equals(
            expected_nights
        ),
        "total_tamu": data["total_tamu"].equals(
            expected_guests
        ),
        "ada_anak_bayi": data["ada_anak_bayi"].equals(
            expected_children
        )
    }

    failed = [
        name for name, passed in checks.items()
        if not passed
    ]

    return make_result(
        "Derived variables consistency",
        len(failed) == 0,
        "Semua variabel turunan konsisten"
        if not failed
        else f"Variabel tidak konsisten: {failed}"
    )


# 8. Memastikan quality flags sesuai dengan kondisi datanya

def validate_quality_flags(data):

    required = [
        "adr",
        "total_malam",
        "adr_zero",
        "adr_gt_1000",
        "zero_nights"
    ]

    missing = [
        col for col in required
        if col not in data.columns
    ]

    if missing:
        return make_result(
            "Quality flags consistency",
            False,
            f"Kolom tidak ditemukan: {missing}"
        )

    expected = {
        "adr_zero": (data["adr"] == 0).astype(int),
        "adr_gt_1000": (data["adr"] > 1000).astype(int),
        "zero_nights": (data["total_malam"] == 0).astype(int)
    }

    failed = []

    for col, expected_values in expected.items():

        if not data[col].isin([0, 1]).all():
            failed.append(col)
        elif not data[col].equals(expected_values):
            failed.append(col)

    return make_result(
        "Quality flags consistency",
        len(failed) == 0,
        "Semua quality flags sesuai kondisi data"
        if not failed
        else f"Flag tidak konsisten: {failed}"
    )


# 9. Memeriksa nilai pada kolom penanda duplikat

def validate_duplicate_flag(data):

    col = "is_duplicate_extra"

    if col not in data.columns:
        return make_result(
            "Duplicate flag",
            False,
            f"Kolom {col} tidak ditemukan"
        )

    valid = data[col].isin([0, 1]).all()

    duplicate_count = int(
        data[col].eq(1).sum()
    )

    return make_result(
        "Duplicate flag",
        valid,
        (
            f"Flag hanya berisi 0/1. "
            f"Baris yang ditandai duplikat: {duplicate_count}"
        )
        if valid
        else "Terdapat nilai selain 0 dan 1"
    )


# 10. Memeriksa apakah perubahan jumlah baris sesuai dengan proses cleaning

def validate_row_structure(data_before, data_after):

    expected_removed = int(
        (data_before[["adults", "children", "babies"]].fillna(0).sum(axis=1) == 0).sum()
    )

    actual_removed = (
        len(data_before) - len(data_after)
    )

    # Jumlah baris yang berkurang dibandingkan dengan jumlah pemesanan tanpa tamu
    passed = actual_removed == expected_removed

    return make_result(
        "Row structure",
        passed,
        (
            f"Jumlah baris berkurang sesuai aturan: "
            f"{actual_removed}"
        )
        if passed
        else (
            f"Jumlah baris berkurang {actual_removed}, "
            f"sedangkan pemesanan tanpa tamu pada data awal "
            f"berjumlah {expected_removed}"
        )
    )
