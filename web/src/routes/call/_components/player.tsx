import { Info, Pause, Play, RotateCcw, RotateCw } from "lucide-react";
import type { FC, ReactElement } from "react";
import { BUTTON_KIND, Button } from "#/components/button";
import { Panel } from "#/components/panel";
import { clock } from "#/lib/format/time";
import { fill } from "#/messages/locale";
import { PLAYER_MESSAGE } from "#/messages/player/message";
import type { TPlayer } from "../_hooks/use-player";
import type { TWaveformView } from "../_hooks/use-waveform-view";
import styles from "./player.module.css";
import { Waveform } from "./waveform";

type TPlayerProps = { source: string; player: TPlayer; view: TWaveformView };

export const Player: FC<TPlayerProps> = (props): ReactElement => {
	const player = props.player;
	const PlayIcon = player.playing ? Pause : Play;
	return (
		<Panel flush>
			<div className={styles.player}>
				<audio ref={player.attach} src={props.source} preload="metadata">
					<track kind="captions" />
				</audio>
				<Waveform
					view={props.view}
					time={player.time}
					duration={player.duration}
					onSeek={player.seek}
					onSkip={player.skip}
				/>
				<div className={styles.controls}>
					<Button
						kind={BUTTON_KIND.PRIMARY}
						iconOnly
						aria-label={player.playing ? PLAYER_MESSAGE.PAUSE : PLAYER_MESSAGE.PLAY}
						onClick={player.toggle}
						disabled={player.failed}
					>
						<PlayIcon size={18} aria-hidden="true" />
					</Button>
					<Button iconOnly aria-label={PLAYER_MESSAGE.BACK} onClick={(): void => player.skip(-1)}>
						<RotateCcw size={16} aria-hidden="true" />
					</Button>
					<Button iconOnly aria-label={PLAYER_MESSAGE.FORWARD} onClick={(): void => player.skip(1)}>
						<RotateCw size={16} aria-hidden="true" />
					</Button>
					<Button small aria-label={PLAYER_MESSAGE.SPEED} onClick={player.nextSpeed}>
						{fill(PLAYER_MESSAGE.SPEED_VALUE, { speed: player.speed })}
					</Button>
					<span className={styles.time}>
						{fill(PLAYER_MESSAGE.POSITION, {
							current: clock(player.time),
							total: clock(player.duration),
						})}
					</span>
					{player.failed ? <span className={styles.failed}>{PLAYER_MESSAGE.FAILED}</span> : null}
					<span className={styles.note}>
						<Info size={13} aria-hidden="true" />
						{PLAYER_MESSAGE.REDACTED_NOTE}
					</span>
				</div>
			</div>
		</Panel>
	);
};
