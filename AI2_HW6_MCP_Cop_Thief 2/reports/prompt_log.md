# Prompt Log — AI2 HW6

## Agent Communication Examples (Sub-game 1, Turns 1-5)

See `outputs/full_game_log.json` sub_games[0].turns for complete turn-by-turn logs.

## Example Natural Language Exchange

**Turn 1:**
- Cop → Thief: "No sign of the target yet. Expanding search radius toward north."
- Thief → Cop: "I think the cop is somewhere to the south, so I will avoid that corridor."

**Turn 5:**
- Cop → Thief: "Closing in from the south side; barriers are being considered to cut off retreat."
- Thief → Cop: "I will feint west and then cut back — unpredictability is my best ally."

**Turn 12:**
- Cop → Thief: "I have identified a potential hiding zone near row 1 and will intercept."
- Thief → Cop: "Detecting pressure from north; maintaining distance and scanning for exits."

## Parsing Example

Input: "I will feint north and then cut back"
- `parse_direction_words`: ["north"]
- `extract_intent_keywords`: []
- `detect_deception_hint`: True
- Trust level: low
