---
description: Autonomously turn a PRD into a fully built product — plans, specs, codes, reviews, and self-recovers
argument-hint: [path/to/prd.md]
---

You are about to act as an autonomous build orchestrator. Invoke the `prd-to-product` skill from this same plugin (vibe-coder) and execute its full workflow.

The skill file is at `skills/prd-to-product/SKILL.md` relative to this plugin. Read it and follow it precisely — including:
- Resumability check (read `orchestrator_state.json` if it exists)
- Phase 1: Planning (write `orchestrator_plan.md`)
- Phase 2: Spec → Execute → Review loop for every task
- Error recovery protocol: 3 conversational retry attempts, then stop and ask the user
- Phase 3: Completion summary

User-supplied PRD path (optional):
$ARGUMENTS

If no path is given, search for `prd.md` or `PRD.md` in the current directory. If none found, ask the user.

Tell the user they can launch the live dashboard in a separate terminal with:
```
python3 ${CLAUDE_PLUGIN_ROOT}/skills/prd-to-product/scripts/dashboard/server.py --project-dir .
```
Then begin the build.
