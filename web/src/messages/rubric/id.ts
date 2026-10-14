import type { TMessages } from "../locale";
import type { RUBRIC_EN } from "./en";

export const RUBRIC_ID: TMessages<typeof RUBRIC_EN> = {
	TITLE: "Rubrik",
	SUBTITLE: "{name}, versi {version}. Panggilan lulus pada {pass} tanpa kegagalan kritis.",
	VERSIONED: "Setiap skor menyimpan id dan versi rubrik yang dipakai.",
	ITEM: "Item",
	CHECK: "Yang diperiksa",
	WEIGHT: "Bobot",
	APPLIES: "Berlaku untuk",
	ALL_TYPES: "Semua jenis panggilan",
	SAID_BY: "Diucapkan oleh {speaker}",
	PHRASES: "Frasa",
	WITHIN: "Dalam {seconds} dtk pertama",
	IN_LAST: "Dalam {seconds} dtk terakhir",
	BEFORE: "Sebelum {item}",
	AFTER: "Sesudah {item}",
	NEGATION: "Kecocokan yang dinegasikan tidak dihitung",
	DEAD_AIR: "Hening paling lama {seconds} dtk; penahanan yang diumumkan boleh {hold} dtk",
	TALK: "Porsi agen antara {min} dan {max}",
	INTERRUPTIONS: "Paling banyak {count}, menghitung tumpang tindih {seconds} dtk atau lebih",
	SENTIMENT: "Berakhir di {min} atau lebih dan turun tidak lebih dari {drop}",
	QUESTION: "Pertanyaan penilai: {question}",
	SYNONYMS: "Kelompok sinonim",
	APPLIES_VALUE: "Berlaku untuk: {types}",
};
