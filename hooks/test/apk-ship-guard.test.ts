// Run: bun test hooks/
import { describe, expect, test } from "bun:test";
import { existsSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import apkShipGuard, { badAdbInstalls, badAdbInstallsInCode, rawTaildrop, rawTaildropInCode } from "../pre/apk-ship-guard";

const SHIP_SCRIPT = join(homedir(), ".agents/skills/deliver/scripts/ship_apk.py");
const adb = (rest: string) => `${["ad", "b"].join("")} ${rest}`;

// Assembled at runtime so this file never trips the guard it tests.
const taildrop = (rest: string) => `${["tail", "scale"].join("")} file ${rest}`;

describe("rawTaildrop", () => {
	test("refuses a raw copy", () => expect(rawTaildrop(taildrop("cp app.apk tab:"))).toBe(true));
	test("refuses the long spelling", () => expect(rawTaildrop(`cd x && ${taildrop("copy a.apk tab:")}`)).toBe(true));
	test("allows listing targets", () => expect(rawTaildrop(taildrop("cp --targets"))).toBe(false));
	test("allows ship_apk.py", () => expect(rawTaildrop("python3 ~/.agents/skills/deliver/scripts/ship_apk.py --slug x")).toBe(false));
});

describe("badAdbInstalls", () => {
	test("allows a canonical name", () => expect(badAdbInstalls("adb install -r out/PuzzleBox-0.24.0-navuc.9-1073-debug.apk")).toEqual([]));
	test("allows the allocated variable", () => expect(badAdbInstalls('adb install -r "$APK_PATH"')).toEqual([]));
	test("refuses Gradle's default name", () =>
		expect(badAdbInstalls("adb -s emu install -r app/build/outputs/apk/debug/app-debug.apk")).toEqual(["app/build/outputs/apk/debug/app-debug.apk"]));
	test("refuses an unallocated variable", () => expect(badAdbInstalls("adb install $APK")).toEqual(["$APK"]));
	test("finds the command after a separator, pipe or substitution", () => {
		expect(badAdbInstalls("cd x && adb install -r a.apk")).toEqual(["a.apk"]);
		expect(badAdbInstalls("echo hi; adb install b.apk | tee log")).toEqual(["b.apk"]);
		expect(badAdbInstalls("x=$(adb install c.apk)")).toEqual(["c.apk"]);
		expect(badAdbInstalls("bash -c 'adb install d.apk'")).toEqual(["d.apk"]);
	});
});

describe("prose is not a command", () => {
	const PROSE = [
		'git commit -m "docs: adb install app-debug.apk is refused; tailscale file cp too"',
		"echo 'run adb install app-debug.apk then tailscale file cp a.apk tab:'",
		"git commit -F - <<'EOF'\nfix: adb install app-debug.apk\ntailscale file cp a.apk tab:\nEOF\ngit status",
		"cat <<EOF\nadb install $APK\nEOF",
		"# adb install app-debug.apk\nls",
		"grep -n 'adb install' docs/x.md",
		"gh pr create --body 'adb install app-debug.apk and tailscale file cp'",
	];
	for (const command of PROSE) {
		test(command, () => {
			expect(badAdbInstalls(command)).toEqual([]);
			expect(rawTaildrop(command)).toBe(false);
		});
	}
});

describe("eval code is scanned as text", () => {
	test("flags adb install and raw taildrop in code", () => {
		expect(badAdbInstallsInCode(`sh("${adb("install app-debug.apk")}")`)).toEqual(["app-debug.apk"]);
		expect(rawTaildropInCode(taildrop("cp a.apk tab:"))).toBe(true);
	});
});

describe("hook wiring warns instead of blocking", () => {
	type Handler = (event: { toolName: string; input: Record<string, unknown> }) => Promise<unknown>;
	const call = (toolName: string, input: Record<string, unknown>) => {
		let registered: Handler | undefined;
		apkShipGuard({ on: (_n: string, fn: Handler) => { registered = fn; } } as never);
		return registered!({ toolName, input }) as Promise<{ block?: boolean; additionalContext?: string } | undefined>;
	};

	test("non-canonical adb install: allowed with a notice", async () => {
		const r = await call("bash", { command: adb("install -r app/build/outputs/apk/debug/app-debug.apk") });
		expect(r?.block).toBeUndefined();
		expect(r?.additionalContext).toContain("ship_apk.py");
	});
	test("eval code warns too", async () => {
		const r = await call("eval", { code: `sh("${adb("install app-debug.apk")}")` });
		expect(r?.additionalContext).toContain("apk-ship-guard");
	});
	test.skipIf(!existsSync(SHIP_SCRIPT))("raw taildrop: allowed with a notice", async () => {
		const r = await call("bash", { command: taildrop("cp a.apk tab:") });
		expect(r?.block).toBeUndefined();
		expect(r?.additionalContext).toContain("ship_apk.py");
	});
	test("canonical install and prose give no opinion", async () => {
		expect(await call("bash", { command: adb("install -r PuzzleBox-0.24.0-navuc.9-1073-debug.apk") })).toBeUndefined();
		expect(await call("bash", { command: `git commit -m "${adb("install app-debug.apk")}"` })).toBeUndefined();
	});
});
