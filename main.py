import os
import threading
import flet as ft

from ai_helper import jawab_soal
from database import ambil_riwayat, init_db, simpan_riwayat


def main(page: ft.Page) -> None:
    page.title = "SmartStudy AI"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 16

    init_db()
    ui_lock = threading.Lock()

    api_key_input = ft.TextField(
        label="Gemini API Key (opsional jika sudah ada di ENV)",
        value=os.environ.get("GEMINI_API_KEY", "").strip(),
        password=True,
        can_reveal_password=True,
    )

    jenjang_dd = ft.Dropdown(
        label="Jenjang",
        value="SMP",
        options=[
            ft.dropdown.Option("SD"),
            ft.dropdown.Option("SMP"),
            ft.dropdown.Option("SMA/SMK"),
        ],
    )

    mapel_dd = ft.Dropdown(
        label="Mata Pelajaran",
        value="Matematika",
        options=[
            ft.dropdown.Option("Matematika"),
            ft.dropdown.Option("IPA / Fisika / Kimia / Biologi"),
            ft.dropdown.Option("IPS"),
            ft.dropdown.Option("Bahasa Indonesia"),
            ft.dropdown.Option("Bahasa Inggris"),
            ft.dropdown.Option("Lainnya"),
        ],
    )

    tingkat_dd = ft.Dropdown(
        label="Tingkat Penjelasan",
        value="Langkah Demi Langkah",
        options=[
            ft.dropdown.Option("Dasar"),
            ft.dropdown.Option("Langkah Demi Langkah"),
            ft.dropdown.Option("Analisis Mendalam"),
        ],
    )

    soal_input = ft.TextField(
        label="Tulis soal pelajaran di sini",
        multiline=True,
        min_lines=3,
        max_lines=6,
    )

    hasil_teks = ft.Text(
        value="Jawaban dan langkah penyelesaian akan tampil di sini.",
        selectable=True,
    )

    status_teks = ft.Text(value="", size=12, color=ft.Colors.BLUE_700)
    riwayat_list = ft.Column(spacing=8)
    btn_kirim = ft.Button("Cari Solusi")

    def render_riwayat() -> None:
        riwayat_list.controls.clear()
        items = ambil_riwayat(limit=15)
        if not items:
            riwayat_list.controls.append(
                ft.Text("Belum ada riwayat soal tersimpan.", size=12)
            )
            return

        for item in items:
            ringkas = str(item["pertanyaan"]).replace("\n", " ")[:60]
            judul = f"[{item['jenjang']} • {item['mapel']} • {item['tingkat']}] {ringkas}"
            data_salinan = dict(item)

            def buka_item(e, data=data_salinan):
                jenjang_dd.value = data["jenjang"]
                mapel_dd.value = data["mapel"]
                tingkat_dd.value = data["tingkat"]
                soal_input.value = data["pertanyaan"]
                hasil_teks.value = data["jawaban"]
                status_teks.value = "Menampilkan riwayat tersimpan."
                page.update()

            riwayat_list.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=10,
                        content=ft.Column(
                            [
                                ft.Text(judul, weight=ft.FontWeight.BOLD, size=12),
                                ft.TextButton("Buka Solusi", on_click=buka_item),
                            ],
                            spacing=4,
                        ),
                    )
                )
            )

    def muat_riwayat() -> None:
        render_riwayat()
        page.update()

    def proses_soal(
        jenjang: str,
        mapel: str,
        tingkat: str,
        pertanyaan: str,
        api_key_val: str,
    ) -> None:
        jawaban = jawab_soal(
            jenjang,
            mapel,
            tingkat,
            pertanyaan,
            api_key_override=api_key_val,
        )
        if not jawaban.startswith("Error:") and not jawaban.startswith("Terjadi kendala"):
            simpan_riwayat(jenjang, mapel, tingkat, pertanyaan, jawaban)

        with ui_lock:
            hasil_teks.value = jawaban
            status_teks.value = "Selesai."
            btn_kirim.disabled = False
            render_riwayat()
            page.update()

    def on_klik_kirim(e) -> None:
        pertanyaan = (soal_input.value or "").strip()
        api_key_val = (api_key_input.value or os.environ.get("GEMINI_API_KEY", "")).strip()

        if not pertanyaan:
            status_teks.value = "Silakan tulis soal terlebih dahulu."
            page.update()
            return

        if not api_key_val:
            status_teks.value = "Silakan isi Gemini API Key terlebih dahulu."
            page.update()
            return

        with ui_lock:
            btn_kirim.disabled = True
            status_teks.value = "Sedang menyusun penjelasan..."
            page.update()

        threading.Thread(
            target=proses_soal,
            args=(
                jenjang_dd.value or "SMP",
                mapel_dd.value or "Matematika",
                tingkat_dd.value or "Langkah Demi Langkah",
                pertanyaan,
                api_key_val,
            ),
            daemon=True,
        ).start()

    btn_kirim.on_click = on_klik_kirim

    page.add(
        ft.Text("SmartStudy AI", size=22, weight=ft.FontWeight.BOLD),
        ft.Text("Bantu jawab & pahami soal sekolah bertingkat", size=13),
        api_key_input,
        jenjang_dd,
        mapel_dd,
        tingkat_dd,
        soal_input,
        btn_kirim,
        status_teks,
        ft.Divider(),
        ft.Text("Solusi & Penjelasan", size=16, weight=ft.FontWeight.BOLD),
        ft.Container(
            padding=12,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=8,
            content=hasil_teks,
        ),
        ft.Divider(),
        ft.Text("Riwayat Belajar", size=16, weight=ft.FontWeight.BOLD),
        riwayat_list,
    )

    muat_riwayat()


if __name__ == "__main__":
    ft.run(main)
