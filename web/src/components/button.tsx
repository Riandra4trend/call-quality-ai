import { A } from "@mobily/ts-belt";
import type { ButtonHTMLAttributes, ChangeEvent, FC, ReactElement } from "react";
import { match } from "ts-pattern";
import styles from "./button.module.css";

export const BUTTON_KIND = { DEFAULT: "default", PRIMARY: "primary", GHOST: "ghost" } as const;
type TButtonKind = (typeof BUTTON_KIND)[keyof typeof BUTTON_KIND];

type TButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
	kind?: TButtonKind;
	small?: boolean;
	iconOnly?: boolean;
};

const kindClass = (kind: TButtonKind): string =>
	match(kind)
		.with(BUTTON_KIND.PRIMARY, (): string => styles.primary)
		.with(BUTTON_KIND.GHOST, (): string => styles.ghost)
		.with(BUTTON_KIND.DEFAULT, (): string => "")
		.exhaustive();

export const Button: FC<TButtonProps> = (props): ReactElement => {
	const {
		kind = BUTTON_KIND.DEFAULT,
		small = false,
		iconOnly = false,
		className,
		type,
		...rest
	} = props;
	const classes = [
		styles.button,
		kindClass(kind),
		small ? styles.small : "",
		iconOnly ? styles.icon : "",
		className ?? "",
	];
	return <button type={type ?? "button"} className={A.join(classes, " ")} {...rest} />;
};

export type TOption = { value: string; label: string };

type TSelectProps = {
	id: string;
	label: string;
	value: string;
	options: readonly TOption[];
	onChange: (value: string) => void;
};

export const SelectField: FC<TSelectProps> = (props): ReactElement => (
	<label className={styles.field} htmlFor={props.id}>
		<span className={styles.label}>{props.label}</span>
		<select
			id={props.id}
			className={styles.select}
			value={props.value}
			onChange={(event: ChangeEvent<HTMLSelectElement>): void => props.onChange(event.target.value)}
		>
			{A.map(props.options, (option: TOption) => (
				<option key={option.value} value={option.value}>
					{option.label}
				</option>
			))}
		</select>
	</label>
);

type TSearchProps = {
	id: string;
	label: string;
	placeholder: string;
	value: string;
	onChange: (value: string) => void;
};

export const SearchField: FC<TSearchProps> = (props): ReactElement => (
	<label className={styles.field} htmlFor={props.id}>
		<span className={styles.label}>{props.label}</span>
		<input
			id={props.id}
			type="search"
			className={styles.input}
			placeholder={props.placeholder}
			value={props.value}
			onChange={(event: ChangeEvent<HTMLInputElement>): void => props.onChange(event.target.value)}
		/>
	</label>
);
