// omp eval js, once per kernel: %load "~/.agents/skills/start/scripts/look.js" (absolute path)
//   await look(tab)              a browser tab
//   await look(tab, {selector})  part of it; any tab.screenshot option works
//   await look("/tmp/a.png")     a picture file
globalThis.look = async (src, options = {}) => {
  let from = src;
  if (typeof src !== "string") {
    const shot = await src.screenshot({ ...options, silent: true });
    from = typeof shot === "string" ? shot : shot.path;
  }
  const script = `${process.env.HOME}/.agents/skills/start/scripts/look.sh`;
  const path = (await sh`bash ${script} ${from}`).trim().split("\n").at(-1);
  await tool.read({ path });
  return path;
};
