# Brief for an explorer sub-agent

Fill the braces and send as the whole prompt. One question per explorer.

---

Find out: **{one question, answerable from the code, graph or documents}**

Why it matters: {one line, so you can tell which details are relevant}. Do not propose a design or a fix.

**Where to start**
- Repo: `{repo_path}`
- Entry points: `{paths or symbols}`
- Graph and index: `{how to query them}`; if they are missing, say so and fall back to search.
- Documents: `{FSD/LLD paths, interfaces.json}`

**Out of bounds**: do not edit anything. Do not read `{paths}`.

**Write** your notes to `{story_dir}/notes/{topic}.md`:

- The answer in two or three sentences.
- The facts it rests on, each with `path:line` you actually opened.
- Anything that contradicts the FSD or LLD, quoted from both sides.
- What you could not determine, and what would settle it.

**Send back** only: the answer, the path of the notes file, and the list of things you could not determine. No narrative of how you searched.

A statement without a path is a guess; mark it as one.
