# Match Visuals to Narration Word by Word

## Transcribe the actual narration

- Transcribe the delivered audio, not the script, so the timing follows what is actually spoken.

- Load the `transcribe_recordings` skill and work in bounded chunks when the narration is long.

- Note the phrase boundaries and pause anchors that will decide where each visual changes.

- Fix transcription errors in captions only and never change the narration audio to match a transcript.

## Cut one visual beat per spoken phrase

- Give each spoken phrase or topic change its own visual beat instead of holding one image across several topics.

- Set the beat length from the narration, with a new visual roughly every few seconds when the topic changes that often.

- Keep the original audio untouched when you re-cut visuals, and prove it with a matching audio checksum.

- Show the named subject when the narration names a person, place, object or event, and label reconstructions as reconstructions.

- Keep motion on every beat so a correct image does not become a frozen slide.

## Verify the alignment before delivery

- Extract frames at the midpoint of sampled phrases and check that each frame shows what is being said at that moment.

- Count the result as true match, generic held visual, or wrong visual, and fix every wrong segment before delivery.

- Check the fastest passages and the climax first, since a held image fails hardest where the narration turns.

- Never reuse one visual for two different topics unless the narration itself returns to that subject.

- Re-run the frame check after any re-cut and keep the counts with the delivery report.

## Report the result honestly

- Report the beat count, the average beat length and the spot check outcome with the finished file.

- State plainly which boundaries were measured from the audio and which were estimated inside a cue.

- Name any segment you froze, extended or could not match, and why.

- Keep the finished file private until the user approves it for publication.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use word level timestamps when the transcription provides them, and fall back to proportional boundaries inside a cue only when it does not.

- For a long narration, align and verify one section at a time so a late mismatch does not force a full re-cut.

- When a phrase has no matching footage, use a labelled map, diagram or reconstruction card instead of a generic held image.
