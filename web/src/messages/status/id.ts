import {
	CALL_TYPE,
	CATEGORY,
	DIRECTION,
	ITEM_STATUS,
	ITEM_TYPE,
	LAYOUT,
	OUTCOME,
	PII_KIND,
	REVIEW_STATE,
	SPEAKER,
} from "#/shared/domain";
import type { TMessages } from "../locale";
import type { STATUS_EN } from "./en";

export const STATUS_ID: TMessages<typeof STATUS_EN> = {
	ITEM: {
		[ITEM_STATUS.PASS]: "Lulus",
		[ITEM_STATUS.FAIL]: "Gagal",
		[ITEM_STATUS.NEEDS_REVIEW]: "Perlu ditinjau",
		[ITEM_STATUS.NOT_APPLICABLE]: "Tidak berlaku",
	},
	OUTCOME: {
		[OUTCOME.PASS]: "Lulus",
		[OUTCOME.FAIL]: "Gagal",
	},
	CRITICAL: "Kritis",
	REVIEW: {
		[REVIEW_STATE.AUTO]: "Dinilai otomatis",
		[REVIEW_STATE.PENDING]: "Perlu ditinjau",
		[REVIEW_STATE.REVIEWED]: "Sudah ditinjau",
	},
	LAYOUT: {
		[LAYOUT.STEREO]: "Stereo",
		[LAYOUT.DUPLICATED_MONO]: "Mono ganda",
		[LAYOUT.MONO]: "Mono",
	},
	LAYOUT_LONG: {
		[LAYOUT.STEREO]: "Stereo, agen dan nasabah di kanal terpisah",
		[LAYOUT.DUPLICATED_MONO]: "Campuran yang sama di kedua kanal, pembicara tidak diketahui",
		[LAYOUT.MONO]: "Mono, pembicara tidak diketahui",
	},
	SPEAKER: {
		[SPEAKER.AGENT]: "Agen",
		[SPEAKER.CUSTOMER]: "Nasabah",
		[SPEAKER.UNKNOWN]: "Pembicara tidak diketahui",
	},
	PII: {
		[PII_KIND.NIK]: "NIK",
		[PII_KIND.CARD]: "Nomor kartu",
		[PII_KIND.PHONE]: "Telepon",
		[PII_KIND.ACCOUNT]: "Rekening",
		[PII_KIND.OTP]: "OTP atau PIN",
		[PII_KIND.NUMBER]: "Nomor",
	},
	CHECKSUM_FAILED: "Checksum gagal, tetap disamarkan",
	CALL_TYPE: {
		[CALL_TYPE.CARD_BILLING]: "Pertanyaan tagihan kartu",
		[CALL_TYPE.CARD_BLOCK]: "Blokir kartu hilang",
		[CALL_TYPE.MOBILE_BANKING]: "Akses mobile banking",
		[CALL_TYPE.CLAIM_STATUS]: "Status klaim asuransi",
		[CALL_TYPE.LOAN_OFFER]: "Penawaran pinjaman",
		[CALL_TYPE.UNIT_LINK_OFFER]: "Penawaran asuransi unit link",
		[CALL_TYPE.COLLECTION]: "Pengingat penagihan",
	},
	DIRECTION: {
		[DIRECTION.INBOUND]: "Masuk",
		[DIRECTION.OUTBOUND]: "Keluar",
	},
	CATEGORY: {
		[CATEGORY.COMPLIANCE]: "Kepatuhan",
		[CATEGORY.SERVICE]: "Layanan",
		[CATEGORY.CONVERSATION]: "Percakapan",
	},
	ITEM_TYPE: {
		[ITEM_TYPE.REQUIRED_PHRASE]: "Frasa wajib",
		[ITEM_TYPE.FORBIDDEN_PHRASE]: "Frasa terlarang",
		[ITEM_TYPE.DEAD_AIR]: "Hening",
		[ITEM_TYPE.TALK_RATIO]: "Porsi bicara",
		[ITEM_TYPE.INTERRUPTIONS]: "Interupsi",
		[ITEM_TYPE.SENTIMENT]: "Tren sentimen",
		[ITEM_TYPE.LLM_JUDGEMENT]: "Penilaian LLM",
	},
};
