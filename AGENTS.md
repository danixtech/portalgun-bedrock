# PortalGun Bedrock repository guidance

Read the [README](README.md), inspect Git status, remotes and CI, and identify the work item's scope and acceptance criteria before editing. Read `.local-context/HANDOFF.md` if present.

Follow Cosmic Code Flow from intake and discovery through stabilization, issue preparation and execution, review, release and continuity. Once a GitLab project is configured, use its issues for work items, milestones for release groupings, and merge requests for review. Keep changes focused and record validation and decisions in the review. Use the ignored handoff for local continuity, including the revision, pack version, checks and remaining work.

Run `python3 scripts/build.py` from the repository root. Keep the Rainbow baseline and pose experiments distinguishable in Git. Keep manifest UUIDs stable, version every deployed test build, and leave Paper/Geyser deployment and restart manual. Obtain explicit authorization before pushing, deploying or restarting the server.
