import os
import requests

GEMINI_MODEL = "gemini-2.5-flash"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

ARAHAN_TINGKAT = {
    "Dasar": "Gunakan bahasa yang sangat sederhana dan ramah anak sekolah. Fokus pada konsep inti atau rumus dasar agar mudah dipahami sejak awal.",
    "Langkah Demi Langkah": "Uraikan penyelesaian secara runtut langkah demi langkah tanpa melompati hitungan atau logika penting.",
    "Analisis Mendalam": "Jelaskan konsep lanjutan, alasan di balik setiap langkah, jebakan umum pada soal tipe ini, serta trik atau strategi penyelesaian yang efisien.",
}


def jawab_soal(jenjang: str, mapel: str, tingkat: str, pertanyaan: str) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "Error: GEMINI_API_KEY belum diatur. Jalankan: export GEMINI_API_KEY='KUNCI_API_ANDA'"

    arahan_khusus = ARAHAN_TINGKAT.get(tingkat, ARAHAN_TINGKAT["Langkah Demi Langkah"])

    prompt = (
        f"Kamu adalah guru pendamping belajar untuk jenjang {jenjang}, mata pelajaran {mapel}.\n"
        f"Tingkat penjelasan yang diminta: {tingkat}.\n"
        f"Instruksi gaya penjelasan: {arahan_khusus}\n\n"
        "Susun jawaban selalu dengan format berurutan berikut:\n"
        "1. Konsep / Rumus Utama\n"
        "2. Langkah Penyelesaian\n"
        "3. Jawaban Akhir\n"
        "4. Catatan Penting / Kesalahan Umum\n\n"
        f"Soal siswa:\n{pertanyaan}"
    )

    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ],
        "generationConfig": {
            "temperature": 0.3,
        },
    }

    try:
        response = requests.post(
            API_URL,
            params={"key": api_key},
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()

        candidates = data.get("candidates", [])
        if not candidates:
            return "Maaf, tidak ada respons jawaban yang dihasilkan."

        parts = candidates[0].get("content", {}).get("parts", [])
        teks = "".join(p.get("text", "") for p in parts if "text" in p).strip()
        return teks or "Maaf, teks jawaban kosong."
    except requests.exceptions.RequestException as exc:
        return f"Terjadi kendala koneksi atau API: {exc}"
