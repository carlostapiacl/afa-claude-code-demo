# AFA on Claude Code: demo repository

A toy repository used to verify work done by a coding agent (Claude Code) under
[Agile for Agents (AFA)](https://carlostapiacl.github.io/agile-for-agents/). The agent works on a
copy, behind a boundary; the control plane pushes the finished candidate here as a branch
`subject/<intent>-r<revision>`, and the checks run here, where the agent cannot write.

- `.github/workflows/g2.yml`: gate G2, the contract's visible checks, with a signed build-provenance
  attestation of the report.
- `checks/`: the visible checks and the script that writes the AFA evidence item.

The hidden checks of gate G3 live in a separate private repository and never appear in this one or in
its logs.
