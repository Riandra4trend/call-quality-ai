import { API_ERROR_CODE } from "#/shared/api";
import type { TMessages } from "../locale";
import type { ERROR_EN } from "./en";

export const ERROR_ID: TMessages<typeof ERROR_EN> = {
	CODE: {
		[API_ERROR_CODE.NETWORK]:
			"Layanan QA tidak dapat dihubungi. Pastikan API berjalan, lalu coba lagi.",
		[API_ERROR_CODE.UNKNOWN]: "Terjadi kesalahan.",
		[API_ERROR_CODE.VALIDATION_ERROR]: "Ada isian yang kosong atau tidak valid.",
		[API_ERROR_CODE.REVIEWER_REQUIRED]: "Pilih siapa yang meninjau sebelum mengubah hasil.",
		[API_ERROR_CODE.CALL_NOT_FOUND]: "Panggilan itu tidak ada.",
		[API_ERROR_CODE.ITEM_NOT_FOUND]: "Item rubrik itu tidak ada di kartu skor panggilan ini.",
		[API_ERROR_CODE.AUDIO_MISSING]:
			"Rekaman yang sudah disamarkan untuk panggilan ini tidak tersedia.",
		[API_ERROR_CODE.SAME_STATUS]: "Item itu sudah memiliki hasil tersebut.",
		[API_ERROR_CODE.ITEMS_PENDING]: "Putuskan dulu semua item yang menunggu tinjauan.",
		[API_ERROR_CODE.ALREADY_REVIEWED]: "Tinjauan sudah selesai. Buka kembali untuk mengubah hasil.",
		[API_ERROR_CODE.NOT_REVIEWED]: "Tinjauan belum selesai, jadi tidak bisa dibuka kembali.",
		[API_ERROR_CODE.NO_CALIBRATION]:
			"Kalibrasi belum pernah dijalankan. Jalankan perintah seed atau calibrate.",
		[API_ERROR_CODE.INTERNAL_ERROR]: "Terjadi kesalahan di sisi kami.",
	},
};
