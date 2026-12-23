// Run: bun test hooks/
import { afterAll, beforeAll, expect, test } from "bun:test";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import guard from "../pre/ask-guard";

type Result = { block?: boolean; reason?: string } | undefined;
let handler: (event: unknown, ctx: unknown) => Promise<Result>;
guard({ on: (_: string, fn: typeof handler) => { handler = fn; } } as never);

const root = mkdtempSync(join(tmpdir(), "ask-guard-"));
const repo = join(root, "repo");
const worktree = join(root, "worktree");
const registration = join(repo, ".git/ask-queue/agent.json");
const before = process.env.PASEO_AGENT_ID;
const git = (...args: string[]) => {
	const p = spawnSync("git", ["-c", "user.name=t", "-c", "user.email=t@example.com", ...args], { cwd: repo, encoding: "utf8" });
	if (p.status !== 0) throw new Error(p.stderr);
};
const ask = (as: string | undefined, cwd: string, toolName = "ask") => {
	if (as === undefined) delete process.env.PASEO_AGENT_ID;
	else process.env.PASEO_AGENT_ID = as;
	return handler({ toolName, input: {} }, { cwd });
};

beforeAll(() => {
	mkdirSync(repo);
	git("init", "-q");
	git("commit", "-q", "--allow-empty", "-m", "x");
	git("worktree", "add", "-q", worktree);
	mkdirSync(join(repo, ".git/ask-queue"));
});
afterAll(() => {
	rmSync(root, { recursive: true, force: true });
	if (before === undefined) delete process.env.PASEO_AGENT_ID;
	else process.env.PASEO_AGENT_ID = before;
});

test("without a registered ask agent everyone may ask", async () => {
	expect(await ask("orchestrator", repo)).toBeUndefined();
});

test("with one registered, only it may ask, in every worktree", async () => {
	writeFileSync(registration, JSON.stringify({ id: "asker" }));
	expect(await ask("asker", worktree)).toBeUndefined();
	expect((await ask("orchestrator", repo))?.reason).toContain("ask_queue.py add");
	expect((await ask("owner", worktree))?.block).toBe(true);
	expect((await ask(undefined, repo))?.block).toBe(true);
	expect(await ask("orchestrator", repo, "bash")).toBeUndefined();
});

test("outside a git repo, or with a broken registration, asking still works", async () => {
	expect(await ask("orchestrator", root)).toBeUndefined();
	writeFileSync(registration, "{");
	expect(await ask("orchestrator", repo)).toBeUndefined();
});
