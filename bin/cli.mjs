#!/usr/bin/env node
/**
 * rigorous-research CLI
 *
 * Install/manage the rigorous-research Agent Skill across AI coding harnesses
 * (Claude Code, Codex, Gemini / Antigravity, Cursor, Copilot) and run the
 * zero-dependency experiment bundle auditor.
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PKG_ROOT = path.resolve(__dirname, "..");
const SKILL_NAME = "rigorous-research";

const pkg = JSON.parse(
  fs.readFileSync(path.join(PKG_ROOT, "package.json"), "utf8"),
);

const SKILL_ITEMS = ["SKILL.md", "reference", "scripts"];

function getHarnessTargets(scope, rootDir) {
  if (scope === "project") {
    return {
      claude: {
        detect: path.join(rootDir, ".claude"),
        links: [path.join(rootDir, ".claude", "skills", SKILL_NAME)],
      },
      codex: {
        detect: path.join(rootDir, ".codex"),
        links: [path.join(rootDir, ".codex", "skills", SKILL_NAME)],
      },
      gemini: {
        detect: path.join(rootDir, ".gemini"),
        links: [path.join(rootDir, ".gemini", "skills", SKILL_NAME)],
      },
      cursor: {
        detect: path.join(rootDir, ".cursor"),
        links: [path.join(rootDir, ".cursor", "skills", SKILL_NAME)],
      },
    };
  }

  return {
    claude: {
      detect: path.join(rootDir, ".claude"),
      links: [path.join(rootDir, ".claude", "skills", SKILL_NAME)],
    },
    codex: {
      detect: path.join(rootDir, ".codex"),
      links: [path.join(rootDir, ".codex", "skills", SKILL_NAME)],
    },
    gemini: {
      detect: path.join(rootDir, ".gemini"),
      links: [
        path.join(rootDir, ".gemini", "skills", SKILL_NAME),
        path.join(rootDir, ".gemini", "config", "skills", SKILL_NAME),
      ],
    },
    cursor: {
      detect: path.join(rootDir, ".cursor"),
      links: [path.join(rootDir, ".cursor", "skills", SKILL_NAME)],
    },
    copilot: {
      detect: path.join(rootDir, ".copilot"),
      links: [path.join(rootDir, ".copilot", "skills", SKILL_NAME)],
    },
  };
}

function copySkillFiles(destDir) {
  fs.mkdirSync(destDir, { recursive: true });
  for (const item of SKILL_ITEMS) {
    const src = path.join(PKG_ROOT, item);
    const dst = path.join(destDir, item);
    fs.rmSync(dst, { recursive: true, force: true });
    fs.cpSync(src, dst, { recursive: true });
  }
  const auditorPath = path.join(destDir, "scripts", "audit_bundle.py");
  if (fs.existsSync(auditorPath)) {
    try {
      fs.chmodSync(auditorPath, 0o755);
    } catch {
      // Ignore chmod failures on non-POSIX filesystems
    }
  }
}

function isSymlink(p) {
  try {
    return fs.lstatSync(p).isSymbolicLink();
  } catch {
    return false;
  }
}

function pathExistsOrSymlink(p) {
  try {
    fs.lstatSync(p);
    return true;
  } catch {
    return false;
  }
}

function linkOrCopy(targetPath, canonicalDir, { copyMode, force }) {
  fs.mkdirSync(path.dirname(targetPath), { recursive: true });

  if (pathExistsOrSymlink(targetPath)) {
    if (isSymlink(targetPath)) {
      fs.unlinkSync(targetPath);
    } else {
      const resolvedExisting = path.resolve(targetPath);
      const resolvedCanonical = path.resolve(canonicalDir);
      if (resolvedExisting === resolvedCanonical) {
        return "canonical";
      }
      if (!force) {
        return "skipped_existing_dir";
      }
      fs.rmSync(targetPath, { recursive: true, force: true });
    }
  }

  if (copyMode) {
    copySkillFiles(targetPath);
    return "copied";
  }

  try {
    const type = process.platform === "win32" ? "junction" : "dir";
    fs.symlinkSync(canonicalDir, targetPath, type);
    return "linked";
  } catch (err) {
    if (err && (err.code === "EPERM" || err.code === "EACCES")) {
      copySkillFiles(targetPath);
      return "copied_fallback";
    }
    throw err;
  }
}

function parseOptions(args) {
  const opts = {
    scope: "global",
    projectDir: process.cwd(),
    agents: null,
    all: false,
    copyMode: false,
    force: false,
  };

  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--global" || a === "-g") {
      opts.scope = "global";
    } else if (a === "--project" || a === "-p") {
      opts.scope = "project";
      const next = args[i + 1];
      if (next && !next.startsWith("-")) {
        opts.projectDir = path.resolve(next);
        i++;
      }
    } else if (a.startsWith("--project=")) {
      opts.scope = "project";
      opts.projectDir = path.resolve(a.slice("--project=".length));
    } else if (a === "--agents" || a === "-a") {
      const next = args[i + 1];
      if (!next || next.startsWith("-")) {
        console.error("Error: --agents requires a comma-separated list (e.g. claude,codex,gemini).");
        process.exit(2);
      }
      opts.agents = next
        .split(",")
        .map((s) => s.trim().toLowerCase())
        .filter(Boolean);
      i++;
    } else if (a.startsWith("--agents=")) {
      opts.agents = a
        .slice("--agents=".length)
        .split(",")
        .map((s) => s.trim().toLowerCase())
        .filter(Boolean);
    } else if (a === "--all") {
      opts.all = true;
    } else if (a === "--copy") {
      opts.copyMode = true;
    } else if (a === "--force" || a === "-f") {
      opts.force = true;
    } else {
      console.error(`Unknown option: ${a}`);
      process.exit(2);
    }
  }
  return opts;
}

function cmdInstall(args) {
  const opts = parseOptions(args);
  const rootDir = opts.scope === "project" ? opts.projectDir : os.homedir();
  const canonicalDir = path.join(rootDir, ".agents", "skills", SKILL_NAME);

  copySkillFiles(canonicalDir);
  console.log(`Installed ${SKILL_NAME} v${pkg.version} -> ${canonicalDir}`);

  const targets = getHarnessTargets(opts.scope, rootDir);
  let selectedAgents;

  if (opts.agents) {
    for (const name of opts.agents) {
      if (!targets[name]) {
        console.error(
          `Unknown agent '${name}'. Valid agents for ${opts.scope}: ${Object.keys(targets).join(", ")}`,
        );
        process.exit(2);
      }
    }
    selectedAgents = opts.agents;
  } else if (opts.all) {
    selectedAgents = Object.keys(targets);
  } else {
    selectedAgents = Object.keys(targets).filter((name) =>
      fs.existsSync(targets[name].detect),
    );
  }

  if (selectedAgents.length === 0) {
    console.log(
      "  No harness directories detected yet (skill is ready at .agents/skills/rigorous-research; pass --all or --agents claude,codex,gemini to create harness links).",
    );
    return;
  }

  for (const agent of selectedAgents) {
    for (const linkPath of targets[agent].links) {
      const status = linkOrCopy(linkPath, canonicalDir, opts);
      if (status === "skipped_existing_dir") {
        console.log(
          `  [skip] ${linkPath} (non-symlink directory exists; pass --force to replace)`,
        );
      } else {
        console.log(`  [${status}] ${linkPath}`);
      }
    }
  }
}

function cmdUninstall(args) {
  const opts = parseOptions(args);
  const rootDir = opts.scope === "project" ? opts.projectDir : os.homedir();
  const canonicalDir = path.join(rootDir, ".agents", "skills", SKILL_NAME);
  const targets = getHarnessTargets(opts.scope, rootDir);

  let removed = 0;
  for (const spec of Object.values(targets)) {
    for (const linkPath of spec.links) {
      if (!pathExistsOrSymlink(linkPath)) continue;
      if (isSymlink(linkPath)) {
        const dest = fs.readlinkSync(linkPath);
        const resolved = path.resolve(path.dirname(linkPath), dest);
        if (resolved === path.resolve(canonicalDir) || opts.force) {
          fs.unlinkSync(linkPath);
          console.log(`  [removed link] ${linkPath}`);
          removed++;
        }
      } else if (opts.force) {
        fs.rmSync(linkPath, { recursive: true, force: true });
        console.log(`  [removed dir] ${linkPath}`);
        removed++;
      } else {
        console.log(
          `  [skip] ${linkPath} (not a symlink; pass --force to remove)`,
        );
      }
    }
  }

  if (pathExistsOrSymlink(canonicalDir)) {
    fs.rmSync(canonicalDir, { recursive: true, force: true });
    console.log(`  [removed] ${canonicalDir}`);
    removed++;
  }

  if (removed === 0) {
    console.log(`No ${SKILL_NAME} installation found for scope '${opts.scope}'.`);
  }
}

function cmdStatus(args) {
  const opts = parseOptions(args);
  const rootDir = opts.scope === "project" ? opts.projectDir : os.homedir();
  const canonicalDir = path.join(rootDir, ".agents", "skills", SKILL_NAME);
  const targets = getHarnessTargets(opts.scope, rootDir);

  console.log(`${SKILL_NAME} CLI v${pkg.version} (scope: ${opts.scope})`);
  const canonicalOk = fs.existsSync(path.join(canonicalDir, "SKILL.md"));
  console.log(
    `  canonical: ${canonicalOk ? "INSTALLED" : "MISSING"} (${canonicalDir})`,
  );

  for (const [agent, spec] of Object.entries(targets)) {
    for (const linkPath of spec.links) {
      let state = "not linked";
      if (isSymlink(linkPath)) {
        const target = fs.readlinkSync(linkPath);
        const ok = fs.existsSync(path.join(linkPath, "SKILL.md"));
        state = ok ? `symlink -> ${target}` : `BROKEN symlink -> ${target}`;
      } else if (fs.existsSync(linkPath)) {
        state = "directory (copied)";
      }
      console.log(`  ${agent.padEnd(8)} : ${state} (${linkPath})`);
    }
  }
}

function findPython() {
  const candidates = [
    process.env.PYTHON,
    "python3",
    "python",
    "/usr/bin/python3",
    "/opt/homebrew/bin/python3",
    "/usr/local/bin/python3",
  ].filter(Boolean);

  for (const candidate of candidates) {
    const res = spawnSync(candidate, ["--version"], { encoding: "utf8" });
    const out = `${res.stdout || ""} ${res.stderr || ""}`;
    if (res.status === 0 && /Python 3\./i.test(out)) {
      return candidate;
    }
  }
  return null;
}

function cmdAudit(args) {
  const py = findPython();
  if (!py) {
    console.error("Error: Python 3 is required to run audit_bundle.py.");
    process.exit(1);
  }
  const scriptPath = path.join(PKG_ROOT, "scripts", "audit_bundle.py");
  const res = spawnSync(py, [scriptPath, ...args], { stdio: "inherit" });
  if (res.error) {
    console.error(`Failed to execute ${py}: ${res.error.message}`);
    process.exit(1);
  }
  process.exit(res.status ?? 1);
}

function printHelp() {
  console.log(`rigorous-research v${pkg.version}
Anti-sandbagging computational research Agent Skill & bundle auditor.

Usage:
  npx rigorous-research install [options]     Install skill & link detected harnesses
  npx rigorous-research status [options]      Show installation and symlink status
  npx rigorous-research uninstall [options]   Remove skill and harness symlinks
  npx rigorous-research audit <dir> [--json]  Audit an experiment directory

Install / Status / Uninstall Options:
  -g, --global              Install into ~/.agents/skills (default)
  -p, --project [dir]       Install into <dir>/.agents/skills (defaults to cwd)
  -a, --agents <list>       Comma-separated harnesses: claude,codex,gemini,cursor,copilot
      --all                 Create links for all supported harnesses
      --copy                Copy files instead of symlinking
  -f, --force               Overwrite/remove non-symlink directories

Examples:
  npx rigorous-research install
  npx rigorous-research install --agents claude,codex,gemini
  npx rigorous-research install --project
  npx rigorous-research audit ./experiments/run_01 --json`);
}

const [, , cmd, ...rest] = process.argv;

if (!cmd || cmd === "-h" || cmd === "--help" || cmd === "help") {
  printHelp();
  process.exit(0);
}
if (cmd === "-v" || cmd === "--version" || cmd === "version") {
  console.log(pkg.version);
  process.exit(0);
}

switch (cmd) {
  case "install":
    cmdInstall(rest);
    break;
  case "uninstall":
    cmdUninstall(rest);
    break;
  case "status":
    cmdStatus(rest);
    break;
  case "audit":
    cmdAudit(rest);
    break;
  default:
    console.error(`Unknown command: ${cmd}\n`);
    printHelp();
    process.exit(2);
}
