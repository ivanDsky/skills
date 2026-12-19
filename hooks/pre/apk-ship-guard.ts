// APK ship guard (user ruling 2026-11-11; softened to warnings in workflow v2).
// Every APK that reaches a device should carry its build identity: allocated by
// deliver's build_identity.py, built with $GRADLE_ARGS, named
// <AppName>-<versionName>-<code>-<debug|release>.apk.
//  1. Raw `tailscale file cp` from agent bash/eval warns once deliver/scripts/ship_apk.py exists; that
//     script is the only Taildrop path (it calls tailscale itself, so it never passes through this hook).
//  2. `adb install` of an APK whose file name is not canonical warns.
// Both rules WARN (the call runs; the model sees the notice as additionalContext).
// Bash commands are parsed into shell words (worker-guard's parser), so only a real command counts:
// the words in a commit message, an `echo`, a heredoc body or a comment never match. The `eval` tool
// takes code, not shell, so it is scanned with a regex (`adb install` / `tailscale file cp` as text).
import type { ExtensionAPI } from "@oh-my-pi/pi-coding-agent";
import { existsSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { commandsOf } from "./worker-guard";

const SHIP_SCRIPT = join(homedir(), ".agents/skills/deliver/scripts/ship_apk.py");
const TAILSCALE_CP = /\btailscale\s+file\s+(?:cp|copy)\b(?![^\n;&|]*--targets\b)/;
const ADB_INSTALL = /\badb\b[^\n;&|]*?\binstall(?:-multiple)?\b([^\n;&|]*)/g;
const CANONICAL = /^[A-Za-z0-9_.]+-\d+\.\d+\.\d+(?:-[a-z0-9][a-z0-9-]*\.\d+)?-\d+-(?:debug|release)\.apk$/;
const ALLOCATED_VAR = /^\$\{?APK_(?:NAME|PATH)\}?$/;

function commandText(toolName: string, input: Record<string, unknown>): string | undefined {
	if (toolName === "bash") return String(input.command ?? "");
	if (toolName === "eval") return String(input.code ?? "");
	return undefined;
}

function badOperands(operands: string[]): string[] {
	const bad: string[] = [];
	for (const raw of operands) {
		const operand = raw.replace(/^["'(\[]+|["'),\]]+$/g, "");
		if (!operand || operand.startsWith("-")) continue;
		const base = operand.split("/").pop() ?? operand;
		if (/\.apk$/i.test(base)) {
			if (!CANONICAL.test(base)) bad.push(operand);
		} else if (/^\$\{?\w+\}?$/.test(base) && !ALLOCATED_VAR.test(base)) {
			bad.push(operand);
		}
	}
	return bad;
}

/**
 * Returns the APK operands of every real `adb install` command in a bash command that are not canonical.
 * Only tokens that name an APK (`*.apk`) or are a bare `$VAR` are judged; flags and serials are ignored.
 */
export function badAdbInstalls(command: string): string[] {
	const bad: string[] = [];
	for (const argv of commandsOf(command)) {
		if (argv[0].split("/").pop() !== "adb") continue;
		const k = argv.findIndex((w, i) => i > 0 && (w === "install" || w === "install-multiple"));
		if (k > 0) bad.push(...badOperands(argv.slice(k + 1)));
	}
	return bad;
}

/** True when a real `tailscale file cp|copy` command (without `--targets`) is in the bash command. */
export function rawTaildrop(command: string): boolean {
	return commandsOf(command).some(argv =>
		argv[0].split("/").pop() === "tailscale" && argv[1] === "file" && (argv[2] === "cp" || argv[2] === "copy") && !argv.includes("--targets"),
	);
}

/** Text scan for eval-tool code, which is not shell and cannot be parsed into commands. */
export function badAdbInstallsInCode(code: string): string[] {
	return [...code.matchAll(ADB_INSTALL)].flatMap(m => badOperands(m[1].split(/\s+/)));
}

export function rawTaildropInCode(code: string): boolean {
	return TAILSCALE_CP.test(code);
}

export default function apkShipGuard(pi: ExtensionAPI): void {
	pi.on("tool_call", async event => {
		const text = commandText(event.toolName, (event.input ?? {}) as Record<string, unknown>);
		if (!text) return;
		const code = event.toolName === "eval";
		const notices: string[] = [];

		try {
			if ((code ? rawTaildropInCode(text) : rawTaildrop(text)) && existsSync(SHIP_SCRIPT)) {
				notices.push(
					"apk-ship-guard (warning, the call ran): raw `tailscale file cp` skips the build identity. Ship APKs with " +
						"`python3 ~/.agents/skills/deliver/scripts/ship_apk.py` (allocates the build identity, builds, " +
						"verifies the APK's versionName/versionCode, names it canonically, sends it to the PROFILE device, " +
						"records evidence). See skill://deliver.",
				);
			}
			const bad = code ? badAdbInstallsInCode(text) : badAdbInstalls(text);
			if (bad.length > 0) {
				notices.push(
					`apk-ship-guard (warning, the call ran): adb install of non-canonical APK ${bad.join(", ")}. Build with ` +
						"`eval \"$(python3 ~/.agents/skills/deliver/scripts/ship_apk.py --adb)\"` (installs only on the " +
						"PROFILE.local.md `- adb:` device). Canonical names are " +
						"<AppName>-<versionName>-<code>-<debug|release>.apk (e.g. PuzzleBox-0.24.0-navuc.9-1073-debug.apk), " +
						"never Gradle's app-<variant>.apk. See skill://deliver/references/build-identity.md.",
				);
			}
		} catch (error) {
			console.error("apk-ship-guard: error, failing open:", error);
			return;
		}
		if (notices.length > 0) return { additionalContext: notices.join(" ") };
	});
}
