import type { TMessages } from "../locale";
import type { APP_EN } from "./en";

export const APP_ID: TMessages<typeof APP_EN> = {
	PRODUCT: "Call Quality AI",
	STUDIO: "Studio QA",
	TENANT: "Tenant demo Kenari",
	SYNTHETIC: "Data sintetis",
	SYNTHETIC_HINT:
		"Semua panggilan, orang, perusahaan, dan nomor di sini fiktif dan dibuat khusus untuk demo.",
	NAV_LABEL: "Navigasi utama",
	NAV_OVERVIEW: "Ringkasan",
	NAV_CALLS: "Panggilan",
	NAV_CALIBRATION: "Kalibrasi",
	NAV_RUBRIC: "Rubrik",
	REVIEWER_LABEL: "Reviewer",
	LANGUAGE_LABEL: "Bahasa",
	LANGUAGE_EN: "English",
	LANGUAGE_ID: "Bahasa Indonesia",
	VERSION: "Versi {version}",
	MENU_OPEN: "Buka menu",
	MENU_CLOSE: "Tutup menu",
	SKIP: "Lompat ke konten",
	NOT_FOUND_TITLE: "Halaman tidak ditemukan",
	NOT_FOUND_BODY: "Alamat ini tidak cocok dengan layar mana pun di studio QA.",
	BACK_HOME: "Kembali ke ringkasan",
	PRIVACY_NOTE: "Nomor pribadi disamarkan sebelum disimpan",
};
