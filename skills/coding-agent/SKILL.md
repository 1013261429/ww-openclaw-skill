# coding-agent
## When to Use
Use when: (1) building/creating new features or apps, (2) reviewing PRs (spawn in temp dir), (3) refactoring large codebases, (4) iterative coding that needs file exploration. NOT for: simple one-liner fixes (just edit), reading code (use read tool), thread-bound ACP harness requests in chat.

## Claude Code
Use --print --permission-mode bypassPermissions (no PTY). Codex/Pi/OpenCode: pty:true required.

## Quick Start: One-Shot Tasks
```bash
SCRATCH=$(mktemp -d) && cd $SCRATCH && git init && codex exec "Your prompt here"
```

## The Pattern: workdir + background + pty
```bash
bash pty:true workdir:~/project background:true command:"codex exec --full-auto 'Build a snake game'"
```

## Codex CLI
- exec "prompt": One-shot execution
- --full-auto: Sandboxed but auto-approves
- --yolo: NO sandbox, NO approvals

## Reviewing PRs
⚠️ CRITICAL: Never review PRs in OpenClaw's own project folder! Clone to temp folder.

## Rules
1. Use right execution mode per agent
2. Respect tool choice
3. Always clean up temp directories after reviews
