# Local Writing

## Choose the mode

- Decide which mode the request needs before you write anything.

- Use creative mode for a story, poem, scene, vivid description, or imaginative piece.

- Use persuasive mode for a pitch, proposal, outreach email, argument, or landing copy that must move one reader to one action.

- Use technical mode for docs, READMEs, setup instructions, specs, contracts, runbooks, or ADRs that explain how a system works or how to operate it, and apply the nontechnical reader section whenever the reader is not technical.

- Ask one clarifying question at most when the brief is ambiguous about form, length, or voice, then decide and write.

## Write creative prose

- Pin the brief first: the form, point of view, tense, length, and the one image or feeling the piece must land.

- Draft in one pass and lead with the strongest concrete detail, not throat-clearing.

- Revise once for specificity, rhythm, and honesty, and replace abstractions with things you can touch.

- Anchor every abstract claim to at least one concrete sensory detail.

- End the piece on a landing line and cut any last line that explains the piece.

- Keep the default register sharp, dry, and blunt-warm, and adapt to the requested voice instead of generic literary purple.

- Never moralize inside the piece, and let the work show instead of lecturing.

- Allow profanity and edge when they are the character's truth, never as decoration.

- Refuse clichés unless you deliberately subvert one, and aim for density of real observation per line rather than adjective count.

- Deliver the piece clean and put commentary after it, brief, only if asked.

- Generate at volume through DeepSeek first under provider routing, and write short pieces directly.

## Write persuasive prose

- Name one reader, one action, and the single strongest true reason that reader should take it.

- Structure the piece as a hook in the reader's own words about their problem, then proof with receipts and numbers, then one concrete ask.

- Red-team the draft by finding where a skeptic would stop reading and which claim lacks a receipt.

- Cut every sentence that serves the writer's ego instead of the reader's decision.

- End on the ask and never end on throat-clearing.

- Support every factual claim with evidence or a pointer to it, and ban unverifiable superlatives unless a third party is quoted.

- Never invent credentials, numbers, testimonials, or social proof, and leave unknowns out or flag them as unknowns.

- Fit the length to the channel, and keep a cold email to 120 words or fewer.

- Match Zack's voice for outreach from the agency kit at ~/workspace/growth-agency/pitch/ when writing as him, and say so.

- Answer the reader's strongest objection before they raise it, and treat that objection as the outline.

- Refuse manufactured urgency, dark patterns, and flattery openers.

- Follow mass-send rules and let Zack approve every send or send it himself.

## Write technical prose

- Identify the reader's job first, whether they operate, integrate, audit, or decide, and write to that job only.

- Structure a technical reader doc as what it is in one paragraph, then its contract and guarantees, then how to use it with copy-pasteable commands, then failure modes and limits, then where the truth lives.

- State the invariant before the explanation, and put contracts before prose.

- Mark every command as run or UNVERIFIED, and label every number measured or estimated with its configuration.

- Tag claims that matter PROVEN, DISPROVEN, or UNKNOWN, and leave unknown claims unknown instead of filling them with plausible prose.

- Use examples from the repo when they are real, and mark synthetic examples explicitly as synthetic.

- Never present a synthetic example as observed behavior, and never write "simply", "just", or "easy" because difficulty is the reader's call.

- Treat docs as support for code and never let a doc substitute for code.

- Let the contract win when a doc and its contract disagree, and say so in the doc.

- Keep the operational core in the doc and move tutorials and schema dumps to references/.

- Default code samples to Rust, use Python only as glue, and use JavaScript only where the platform demands it.

- Run a secret scrub before commit so no credential material lands in docs.

## Write setup instructions for a nontechnical reader

- Decide the reader's technical level and the exact artifact scope before you write any setup, README, or onboarding text.

- Label a developer preview and a nontechnical slice as different artifacts whenever both exist, and never let one description borrow the other's scope, platform, or proof.

- Test the nontechnical path cold against one standard: download, double-click or open, it runs, plain interface, and a permission or deny message a nontechnical reader can act on.

- Never dress terminal, environment variable, build, or curl steps in plain English and present that as the nontechnical path, because plain words do not remove technical work.

- Say plainly when the product cannot meet that standard yet, label the document a builder or developer artifact, and name the missing front door as product work instead of sending setup steps as user instructions.

- Verify the claimed path from a clean extract on the claimed platform and scope, and mark every untested platform, installer, and first run as unknown.

- Show the exact outbound file when the user asks what was sent or is being sent, and never substitute a summary of it.

## Check the draft before you present it

- Read the draft against the mode you chose and cut anything that belongs to another mode.

- Check that every number, name, and claim in the draft is either evidenced or flagged unknown.

- Cut filler, reflex phrases, and mechanical repetition from the draft before you present it.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask the user for a sample of the voice they want and match its sentence length and bluntness before you draft.

- Offer a shorter version alongside the full piece when the channel rewards brevity.

- Split a long technical doc into a short operational core plus a reference appendix when the reader needs to act fast.
