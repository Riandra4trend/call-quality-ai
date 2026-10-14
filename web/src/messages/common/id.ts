import type { TMessages } from "../locale";
import type { COMMON_EN } from "./en";

export const COMMON_ID: TMessages<typeof COMMON_EN> = {
	LOADING: "Memuat",
	RETRY: "Coba lagi",
	CANCEL: "Batal",
	CLOSE: "Tutup",
	NOT_SET: "-",
	ALL: "Semua",
	REFERENCE: "Referensi {id}",
	SHOW_TABLE: "Tampilkan tabel",
	SHOW_CHART: "Tampilkan grafik",
	ERROR_TITLE: "Tampilan ini gagal dimuat",
	SECONDS: "{value} dtk",
	PERCENT: "{value}%",
	OF: "{value} dari {total}",
	PAIR: "{first} · {second}",
};
