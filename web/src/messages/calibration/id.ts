import type { TMessages } from "../locale";
import type { CALIBRATION_EN } from "./en";

export const CALIBRATION_ID: TMessages<typeof CALIBRATION_EN> = {
	TITLE: "Kalibrasi",
	SUBTITLE:
		"Skor otomatis dibandingkan label QA manusia pada {calls} panggilan yang sama, rubrik {rubric}",
	OUTCOME_TITLE: "Kesepakatan lulus atau gagal",
	OUTCOME_HINT: "Kappa Cohen untuk hasil panggilan, kesepakatan mentah {agreement}",
	BANDS_TITLE: "Kesepakatan rentang skor",
	BANDS_HINT: "Kappa berbobot kuadratik untuk rentang A sampai D, kesepakatan mentah {agreement}",
	AUTOMATED_TITLE: "Item yang dinilai otomatis",
	AUTOMATED_HINT: "Kappa 0,8 atau lebih pada sampel ini",
	ITEMS_TITLE: "Kesepakatan per item rubrik",
	ITEMS_CAPTION:
		"Item dinilai otomatis pada kappa 0,8, disarankan ke reviewer mulai 0,6, dan tetap di tangan reviewer di bawah itu.",
	ITEM: "Item rubrik",
	COMPARED: "Panggilan dibandingkan",
	KAPPA: "Kappa",
	AGREEMENT: "Kesepakatan",
	ENGINE_FAILS: "Gagal menurut mesin",
	HUMAN_FAILS: "Gagal menurut manusia",
	DEFERRED: "Dikirim ke tinjauan",
	DECISION: "Keputusan",
	KAPPA_BAR: "Kappa {value}",
	EXPLAIN_TITLE: "Cara membaca",
	EXPLAIN_KAPPA:
		"Kappa mengoreksi kesepakatan mentah dari kesepakatan yang terjadi karena kebetulan: 1 berarti sempurna, 0 tidak lebih baik dari kebetulan.",
	EXPLAIN_UNDEFINED:
		"Tidak terdefinisi berarti kedua pihak memberi satu jawaban yang sama di semua panggilan, sehingga kebetulan menjelaskan semuanya; lihat kesepakatan mentah dan jumlahnya.",
	EXPLAIN_DEFERRED:
		"Panggilan yang dikirim mesin ke reviewer dihitung terpisah: penundaan bukan kesepakatan dan bukan ketidaksepakatan.",
	HONESTY:
		"Label manusia di sini sintetis: label mencatat isi yang ditulis untuk tiap panggilan buatan, termasuk kasus yang sengaja dibuat sulit bagi mesin. Kalibrasi dengan skor analis Anda sendiri sebelum memercayai item mana pun.",
	RUN_AT: "Dijalankan {time}",
	KAPPA_VALUE: "{kappa} · {band}",
	RUBRIC_VALUE: "{id} v{version}",
};
