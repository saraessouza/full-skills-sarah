---
name: security-diff-scan
description: "Review a pull request, commit, branch diff, or working-tree patch for security vulnerabilities."
---

<!-- Generated from the pinned Codex Security SDK by scripts/csc-desktop-sdk/build.sh. -->

# Run the bundled security-diff-scan workflow

Use the Daybreak plugin root containing this skill. In one shell command, run:

```sh
<daybreak-plugin-root>/scripts/launch_codex_security_mcp --skill-path security-diff-scan
```

On Windows, use the `launch_codex_security_mcp.cmd` launcher with the same
arguments. Read the returned `skillPath`, resolve references and helper scripts
relative to the returned `bundleRoot`, and follow the workflow. For cross-skill
references, use the corresponding workflow under `bundleRoot/skills/`.
Use only the Daybreak tools already enabled for this thread. If the workflow
requires a tool or native scan context that is unavailable, explain the
limitation; for a new scan, direct the user to New Scan in Daybreak. Do not
start a second server or use the extracted MCP server directly. When finished,
clean up only the returned `scratchDirectory`.
