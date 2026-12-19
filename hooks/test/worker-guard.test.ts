// Run: bun test hooks/
import { describe, expect, test } from "bun:test";
import { homedir } from "node:os";
import workerGuard, { findViolations, isProtectedPath } from "../pre/worker-guard";

const HOME = homedir();
const rules = (command: string) => findViolations(command).map(v => v.rule);

const BLOCKED: Array<[string, string]> = [
	["pkill -f gradlew", "kill"],
	["pkill -9 java", "kill"],
	["pkill -f 'GradleDaemon'", "kill"],
	["killall java", "kill"],
	["sudo killall -9 java", "kill"],
	["echo done; pkill -f kotlin-compiler", "kill"],
	["kill -9 $(pgrep -f gradle)", "kill"],
	["jps | awk '{print $1}' | xargs kill", "kill"],
	["ps aux | grep -i gradle | awk '{print $2}' | xargs kill -9", "kill"],
	['pkill -f "build-slot" ; sleep 1; echo ok', "kill"],
	["killall build-slot", "kill"],
	["kill $(pgrep -f build-slot)", "kill"],
	["./gradlew --stop", "gradle-stop"],
	["gradle --stop", "gradle-stop"],
	["cd app && ../gradlew --stop", "gradle-stop"],
	["JAVA_HOME=/x ./gradlew --stop", "gradle-stop"],
	["git add -A", "git-add"],
	["git add --all", "git-add"],
	["git add .", "git-add"],
	["git add ./", "git-add"],
	["git add -- .", "git-add"],
	["git add -Av", "git-add"],
	["git -C /tmp/wt add -A", "git-add"],
	["git add -A && git commit -m wip", "git-add"],
	["git add src/a.kt . ", "git-add"],
	["git stage -A", "git-add"],
	["cd x && git add .", "git-add"],
	["bash -c 'git add -A'", "git-add"],
	['sh -c "cd x && git add ."', "git-add"],
	["eval 'git add -A'", "git-add"],
	["echo $(git add -A)", "git-add"],
	["`git add -A`", "git-add"],
	["rm -rf ~/.gradle", "rm-cache"],
	["rm -rf ~/.gradle/caches", "rm-cache"],
	["rm -rf $HOME/.gradle/caches/modules-2", "rm-cache"],
	['rm -rf "${HOME}/.gradle"', "rm-cache"],
	["rm -rf ~/Library/Caches/Google", "rm-cache"],
	["rm -rf ~/Library/Caches/*", "rm-cache"],
	["rm -rf ~/Library", "rm-cache"],
	["rm -rf ~/.android/avd", "rm-cache"],
	[`rm -rf ${HOME}/.gradle`, "rm-cache"],
	["rm -rf $GRADLE_USER_HOME/caches", "rm-cache"],
	["rm -rf ~/.gra*", "rm-cache"],
	["rm -rf ~/.gradle/../.gradle/caches", "rm-cache"],
	["rm -rf ~", "rm-cache"],
	["rm -rf ~/*", "rm-cache"],
	["sudo rm -rf ~/Library/Caches", "rm-cache"],
	["rm -rf build ~/.gradle/daemon", "rm-cache"],
	["find ~/.gradle -mtime +7 -delete", "rm-cache"],
	["find ~/Library/Caches -name '*.tmp' -exec rm {} +", "rm-cache"],
	["yes | sdkmanager --licenses", "yes-pipe"],
	["yes | /Users/ivandsky/.local/bin/build-slot ./gradlew :app:test", "yes-pipe"],
	["yes y | npm init", "yes-pipe"],
	["cd x && yes | git clean -i", "yes-pipe"],
	["bash -c 'yes | sdkmanager --licenses'", "yes-pipe"],
	["/usr/bin/yes | head -1", "yes-pipe"],
	["yes > /tmp/y.txt", "yes-pipe"],
];

// Force-pushes of trunk; branchOf stubs the checked-out branch so no repo is needed.
const FORCE_PUSH: Array<[string, string | undefined]> = [
	["git push --force origin main", undefined],
	["git push -f origin main", undefined],
	["git push origin main --force", undefined],
	["git push --force-with-lease origin master", undefined],
	["git push --force-with-lease=main origin main", undefined],
	["git push --force-if-includes origin main", undefined],
	["git push -fu origin main", undefined],
	["git push origin +main", undefined],
	["git push origin +HEAD:main", undefined],
	["git push origin HEAD:refs/heads/main -f", undefined],
	["git push -f origin feature:master", undefined],
	["git push -f origin refs/heads/main", undefined],
	["git -C /tmp/wt push --force origin main", undefined],
	["cd x && git push -f origin main", undefined],
	["bash -c 'git push -f origin main'", undefined],
	["git push -f", "main"],
	["git push --force-with-lease origin", "master"],
	["git push -f origin HEAD", "main"],
];
const FORCE_OK: Array<[string, string | undefined]> = [
	["git push origin main", "main"],
	["git push", "main"],
	["git push -u origin feature/x", "main"],
	["git push --force origin feature/x", "main"],
	["git push -f origin HEAD:feature/x", undefined],
	["git push -f", "feature/x"],
	["git push -f", undefined],
	["git push -f origin HEAD", "feature/x"],
	["git push origin +feature/x", "main"],
	["git push -f origin mainline", "main"],
	["git push -f origin main-fix", "main"],
	["git push -o ci.skip origin feature/x", "main"],
	['echo "git push -f origin main"', undefined],
	['git commit -m "never git push --force origin main"', undefined],
	["git commit -F - <<'EOF'\ngit push -f origin main\nEOF", undefined],
];

const ALLOWED: string[] = [
	// ordinary build and git work
	"./gradlew :app:testDebugUnitTest",
	"./gradlew --status",
	"git add app/src/Main.kt app/src/Other.kt",
	"git add .gitignore",
	"git add ./app/src",
	"git add -u",
	"git add -p app/src/Main.kt",
	"git status --short && git diff --stat",
	"git commit -a -m 'fix(app): rename the done button'",
	"git -C /tmp/wt add src/a.kt",
	// forbidden text only quoted, echoed, in a message, comment or heredoc
	`git commit -m "docs(rules): ban git add -A and pkill gradle"`,
	"git commit -m 'docs(rules): document gradlew --stop and rm -rf ~/.gradle rules'",
	'echo "git add -A"',
	"echo pkill java > /tmp/note.txt",
	"grep -n 'git add -A' docs/rules.md",
	"# git add -A\ngit add a.kt",
	"git commit -F - <<'EOF'\nfix(x): do not git add -A\nrm -rf ~/.gradle\nEOF\ngit status",
	"cat <<EOF\npkill java\nEOF",
	// kill by pid, unrelated pkill
	"kill 12345",
	"pkill -f my-dev-server",
	"killall Finder",
	"pgrep -f gradle",
	"pgrep -f build-slot",
	"~/.local/bin/build-slot ./gradlew :app:testDebugUnitTest",
	"ps aux | grep gradle",
	"echo java; kill 4242",
	// deleting inside the worktree or non-protected home paths
	"rm -rf build .gradle",
	"rm -rf ./.gradle/caches",
	"rm -rf .android",
	"rm -rf ~/Projects/app/.gradle",
	"rm -rf ~/Projects/app/build",
	"rm -rf ~/.gradle-wrapper-scratch",
	"rm -rf ~/.gradlew-notes",
	"rm -rf /tmp/scratch",
	"rm -rf $TMPDIR/x",
	"rm -f ~/Library.txt",
	"ls ~/.gradle ~/Library/Caches",
	"find . -name '*.orig' -delete",
	"find ~/Projects -name build -type d -exec rm -rf {} +",
	"du -sh ~/.gradle ~/.android",
	// `yes` only as text, or the command's own non-interactive flag
	"yarn install --non-interactive",
	"npm init -y",
	"apt-get install --yes foo",
	'echo "yes | sdkmanager --licenses"',
	"git commit -m 'docs(rules): never run yes | cmd'",
	"printf 'y\\n' | sdkmanager --licenses",
	"pgrep -x yes",
];

describe("worker-guard blocks", () => {
	for (const [command, rule] of BLOCKED) {
		test(command, () => expect(rules(command)).toContain(rule as never));
	}
});

describe("force-push to main", () => {
	for (const [command, branch] of FORCE_PUSH) {
		test(`blocks ${command} (branch ${branch})`, () => {
			const found = findViolations(command, () => branch).filter(v => v.rule === "force-push");
			expect(found.map(v => v.level)).toEqual(["block"]);
		});
	}
	for (const [command, branch] of FORCE_OK) {
		test(`allows ${command} (branch ${branch})`, () => {
			expect(findViolations(command, () => branch).map(v => v.rule)).not.toContain("force-push");
		});
	}
	test("the message says to fix forward", () => {
		expect(findViolations("git push -f origin main")[0].reason).toContain("git revert");
	});
});

describe("rule levels", () => {
	const level = (command: string) => Object.fromEntries(findViolations(command).map(v => [v.rule, v.level]));
	test("destructive rules block", () => {
		expect(level("pkill java")).toEqual({ kill: "block" });
		expect(level("./gradlew --stop")).toEqual({ "gradle-stop": "block" });
		expect(level("rm -rf ~/.gradle")).toEqual({ "rm-cache": "block" });
	});
	test("blind staging and yes only warn", () => {
		expect(level("git add -A")).toEqual({ "git-add": "warn" });
		expect(level("yes | sdkmanager --licenses")).toEqual({ "yes-pipe": "warn" });
	});
});

// Commit subjects, PR titles and new branch names: `type(module): what`, `<type>/<feature>-<short>`.
const NAMING_BAD = [
	'git commit -m "todo-row S10: add the row"',
	'git commit -m "Localize gallery samples"',
	'git commit -m "fix(uc2-F7): roll the date"',
	'git commit -m "fix(F2): roll the date"',
	'git commit -m "fix(review-F4): clamp the title"',
	'git commit -m "feat(todorow): Add the row"',
	'git commit -m "feat(todorow): add the row."',
	'git commit -m "feat: add the row"',
	'git commit -m "wip(todorow): add the row"',
	`git commit -m "feat(todorow): ${"x".repeat(70)}"`,
	'git commit -am "todo-row: tidy (review F1)"',
	'git commit --message="tidy"',
	'cd x && git commit -m "tidy"',
	'gh pr create --title "todo-row S10: shots filter" --body-file b.md',
	"gh pr create --title='Fix the date roll' --base main",
	"gh pr create -t 'fix(uc2-F7): roll the date'",
	"git checkout -b todo-row/22-shots-filter",
	"git switch -c todo-row/22-uc2-mx-haptics",
	"git worktree add -b fix/todo-row-22 ../wt origin/main",
	"git worktree add -b feat/Row-Swipe ../wt origin/main",
	"git checkout -b feature/swipe-detents",
];
const NAMING_OK = [
	'git commit -m "feat(todorow): add the row swipe detents"',
	'git commit -m "fix(gallery): keep the sidebar scrolling" -m "Refs: uc1-F2"',
	'git commit -am "refactor(designsystem): split the chip file"',
	'git commit --message="test(haptics): cover the waveform table"',
	'gh pr create --title "build(gallery): filter renders by page" --body-file b.md',
	"gh pr create --title='chore(deps): bump compose to 1.8' --base main",
	'git commit -m "Merge branch main into fix/todo-row-date-roll"',
	'git commit -m "$(cat <<EOF\nanything goes in a heredoc\nEOF\n)"',
	"git commit -F msg.txt",
	"git commit --amend --no-edit",
	"git checkout -b fix/todo-row-date-roll",
	"git switch -c feat/todo-row-swipe",
	"git worktree add -b fix/todo-row-date-roll ../wt origin/main",
	"git worktree add ../wt origin/main",
	"git checkout main",
	"git checkout -- src/a.kt",
	"git push -u origin HEAD",
];

describe("naming rule", () => {
	for (const command of NAMING_BAD) {
		test(`warns: ${command}`, () => expect(findViolations(command).filter(v => v.rule === "naming").map(v => v.level)).toEqual(["warn"]));
	}
	for (const command of NAMING_OK) {
		test(`allows: ${command}`, () => expect(rules(command)).not.toContain("naming"));
	}
	test("the notice names the format and the trailer", () => {
		const reason = findViolations('git commit -m "tidy"')[0].reason;
		expect(reason).toContain("type(module): what changed");
		expect(reason).toContain("Refs:");
	});
});

describe("worker-guard allows", () => {
	for (const command of ALLOWED) {
		test(command, () => expect(rules(command)).toEqual([]));
	}
});

test("the yes message names the non-interactive route", () => {
	const reasons = findViolations("yes | sdkmanager --licenses").map(v => v.reason).join(" ");
	expect(reasons).toContain("non-interactive flag");
	expect(reasons).toContain("hard-rules.md");
});

test("a message names the allowed alternative", () => {
	const reasons = findViolations("git add -A && ./gradlew --stop").map(v => v.reason).join(" ");
	expect(reasons).toContain("git add path/a path/b");
	expect(reasons).toContain("report BLOCKED");
	expect(reasons).toContain("hard-rules.md");
});

test("isProtectedPath treats relative paths as the worktree", () => {
	expect(isProtectedPath(".gradle", "/home/u", ["/home/u/.gradle"])).toBe(false);
	expect(isProtectedPath("~/.gradle/x", "/home/u", ["/home/u/.gradle"])).toBe(true);
	expect(isProtectedPath("/home/u/work/.gradle", "/home/u", ["/home/u/.gradle"])).toBe(false);
});

describe("hook wiring", () => {
	type Handler = (event: { toolName: string; input: Record<string, unknown> }) => Promise<unknown>;
	const handler = (): Handler => {
		let registered: Handler | undefined;
		workerGuard({ on: (_name: string, fn: Handler) => { registered = fn; } } as never);
		if (!registered) throw new Error("no tool_call handler registered");
		return registered;
	};

	test("blocks a destructive bash command with a reason", async () => {
		const result = (await handler()({ toolName: "bash", input: { command: "pkill -f gradle" } })) as { block: boolean; reason: string };
		expect(result.block).toBe(true);
		expect(result.reason).toContain("worker-guard");
	});

	test("blind staging is allowed with a notice naming explicit paths", async () => {
		const result = (await handler()({ toolName: "bash", input: { command: "git add -A" } })) as { block?: boolean; additionalContext?: string };
		expect(result.block).toBeUndefined();
		expect(result.additionalContext).toContain("git add path/a path/b");
	});

	test("a yes pipe is allowed with a notice naming the flag", async () => {
		const result = (await handler()({ toolName: "bash", input: { command: "yes | sdkmanager --licenses" } })) as { block?: boolean; additionalContext?: string };
		expect(result.block).toBeUndefined();
		expect(result.additionalContext).toContain("non-interactive flag");
	});

	test("a block outranks a warning in the same command", async () => {
		const result = (await handler()({ toolName: "bash", input: { command: "git add -A && pkill java" } })) as { block?: boolean; reason?: string; additionalContext?: string };
		expect(result.block).toBe(true);
		expect(result.additionalContext).toBeUndefined();
	});

	test("passes allowed bash commands and other tools", async () => {
		expect(await handler()({ toolName: "bash", input: { command: "git add a.kt" } })).toBeUndefined();
		expect(await handler()({ toolName: "read", input: { command: "git add -A" } })).toBeUndefined();
	});

	test("pathological input never throws out of the handler", async () => {
		const nested = `${"$(".repeat(50)}git add -A${")".repeat(50)}`;
		for (const command of ['echo "unbalanced', "echo 'unbalanced", "git add -A \\", "$(((", "`", nested, "<<", "cat <<EOF\nno end"]) {
			let result: unknown;
			await expect((async () => { result = await handler()({ toolName: "bash", input: { command } }); })()).resolves.toBeUndefined();
			const r = result as { block?: boolean; additionalContext?: string } | undefined;
			expect(r === undefined || r.block === true || typeof r.additionalContext === "string").toBe(true);
		}
	});

	test("fails open when the parser throws", async () => {
		const original = String.prototype.split;
		const errors: unknown[][] = [];
		const logged = console.error;
		console.error = (...args: unknown[]) => { errors.push(args); };
		String.prototype.split = () => { throw new Error("boom"); };
		let result: unknown = "unset";
		try {
			result = await handler()({ toolName: "bash", input: { command: "git add -A" } });
		} finally {
			String.prototype.split = original;
			console.error = logged;
		}
		expect(result).toBeUndefined();
		expect(errors.length).toBe(1);
	});
});
