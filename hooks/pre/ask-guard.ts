// Ask guard: while a project has an ask agent (skill://ask-agent), only that agent may open a form.
// `ask_queue.py start` registers it in <git-common-dir>/ask-queue/agent.json, shared by every worktree of the
// repo; `stop` removes the file, and so does the first queue call that finds the agent archived. With no file
// the ask tool works everywhere as before.
// Limits (documented, not guarded): Claude Code's AskUserQuestion is not covered, its adapter sees Bash only.
import type { ExtensionAPI } from "@oh-my-pi/pi-coding-agent";
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const REASON =
	"ask-guard: this project has an ask agent, so no other agent opens a form (it would block you until the user " +
	"answers). Put the question on its queue and keep working on whatever does not depend on the answer: " +
	"`python3 ~/.agents/skills/ask-agent/scripts/ask_queue.py add` with JSON on stdin (skill://ask-agent § Asker). " +
	"The answer arrives as a message.";

/** Id of the ask agent registered for the repo that holds `cwd`, or undefined. */
export function askAgentOf(cwd: string): string | undefined {
	const git = spawnSync("git", ["rev-parse", "--path-format=absolute", "--git-common-dir"], { cwd, encoding: "utf8" });
	if (git.status !== 0) return undefined;
	const file = join(git.stdout.trim(), "ask-queue", "agent.json");
	if (!existsSync(file)) return undefined;
	const agent: unknown = JSON.parse(readFileSync(file, "utf8"));
	return agent && typeof agent === "object" && "id" in agent && typeof agent.id === "string" ? agent.id : undefined;
}

export default function askGuard(pi: ExtensionAPI): void {
	pi.on("tool_call", async (event, ctx) => {
		if (event.toolName !== "ask") return;
		try {
			const agent = askAgentOf(ctx.cwd);
			if (agent && agent !== process.env.PASEO_AGENT_ID) return { block: true, reason: REASON };
		} catch (error) {
			console.error("ask-guard: error, failing open:", error);
		}
	});
}
