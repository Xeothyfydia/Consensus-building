# E28C interactive replication

Download E28C.zip from the private repository. Extract outside any repository and open only the extracted E28C folder in a new interactive Claude Code session. Check /status for the intended subscription and /model for a fixed selection. Disable extra usage if desired. Sign-in, plan usage limits and access to the Agent tool apply. Each case sends private research text to Claude. Use an approved account. No API credentials or GPU are needed by these files.

Paste “Read PROMPT.md and follow the pilot instructions only.” Check the four validated presentations, model identity and usage before authorizing continuation. Then paste “Read PROMPT.md. I approve continuation under its rules. Resume with review.py next and export only when complete.” Reuse the extracted folder after a pause. Python 3.8+ is needed. Never supply the key, prior results or project repository to the judge.

The coordinator requests fresh agents to keep orders apart. This is procedural blinding, not a security sandbox. Verify the agent model and tool behavior during the pilot. Record any fallback or interruptions. Interactive agent prompts and generation can differ from the API protocol. Report this run separately.

After freezing E28C_ClaudeCode.json, from the repository e28 directory run node code_review/score.cjs /path/to/E28C_ClaudeCode.json with Node 20+. To rebuild the blinded inputs from that directory use node code_review/build.cjs /path/to/new-folder. The validator checks structure, hashes and completeness. It does not judge content.
