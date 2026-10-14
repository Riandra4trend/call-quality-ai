import type { TMessages } from "../locale";
import type { PLAYER_EN } from "./en";

export const PLAYER_ID: TMessages<typeof PLAYER_EN> = {
	PLAY: "Putar",
	PAUSE: "Jeda",
	BACK: "Mundur 5 detik",
	FORWARD: "Maju 5 detik",
	SPEED: "Kecepatan putar",
	SPEED_VALUE: "{speed}x",
	POSITION: "{current} / {total}",
	WAVEFORM: "Gelombang suara rekaman yang sudah disamarkan. Pilih titik untuk memutar dari sana.",
	FLAGS_TRACK: "Tanda",
	REDACTED_TRACK: "Disamarkan",
	REDACTED_NOTE: "Bagian yang disamarkan terdengar sebagai nada di kedua kanal",
	FLAG_MARK: "{item} di {time}",
	LOADING: "Memuat rekaman",
	FAILED: "Rekaman gagal dimuat",
};
