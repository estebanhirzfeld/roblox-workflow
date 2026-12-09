# Game-design lenses (read by the critic and the operator)

Lenses are questions, not scores. Use them to turn "it feels off" into a named, fixable finding. Cite the lens in the finding. They inform the human's `fun` verdict (stages 3 and 12); they never replace it.

## 1. MDA (mechanics -> dynamics -> aesthetics)
- Mechanics: the rules and verbs the contracts define. Dynamics: what players actually do with them over time. Aesthetics: what they feel.
- Ask: which feeling does the contracts' "return reason" promise (mastery, progress, expression, discovery, social, collection)? Which dynamic produces it? Which mechanic produces that dynamic? If a link is missing, the feeling will not appear.
- Failure signal: mechanics that are polished but no dynamic emerges (players do one thing repeatedly with no decisions).

## 2. Core loop and decisions
- Loop = action -> feedback -> reward -> new capability or goal -> action. Name the loop in one sentence.
- Ask: in any 30 seconds, does the player make a real choice (risk vs reward, now vs later, A vs B)? A loop without choices is a chore.
- Ask: does each reward change what the player can do next? Numbers that only grow are weaker than unlocks that change the play.

## 3. Game feel (juice)
- Every input gets an immediate, proportional response within ~100 ms: motion, sound, particle or UI change.
- Ask per verb: anticipation, impact, recovery. Is there a sound, a camera or UI reaction, a short pause on important hits?
- Failure signal: actions that succeed silently, rewards that only change a number, and effects that exist but are invisible in Play (verify by capture).

## 4. Difficulty and flow
- Flow needs a clear goal, immediate feedback and challenge near skill. Too easy = boredom, too hard = quit.
- Ask: where is the first failure, and is it the player's fault or the game's? Is the next attempt instant (fast retry)?
- Teach by doing: introduce one new idea at a time in a safe setting, then test it, then combine it. Difficulty rises in waves (tension, release), not as a straight line.

## 5. First minute and onboarding
- Within 10 seconds the player knows the goal; within 30 seconds they get a first reward; within 60 seconds they make a first choice.
- Ask: could a stranger who skips all text succeed? Is the first action obvious from the world and the HUD alone?

## 6. Session arc and return reason
- A session has a start, a rising middle and a clear end with a reason to start another (a near goal, a streak, an unlock, a friend).
- Ask: what does the player want to do tomorrow? If the answer is "nothing", progression and return hooks are missing.

## 7. Pain points and friction (for economy and monetization design)
- Friction is any wait, grind, limit or inconvenience. Good friction creates anticipation or choice; bad friction is just a wall.
- Map each friction point as: where it appears, how long it lasts, what the free path is, and what an optional purchase would change (time, convenience, expression). A paid option may shorten or smooth friction; it must never be the only way forward.
- Platform rules (always): exact odds before purchase and `PolicyService` for paid random items, no fake scarcity, no pushy copy aimed at minors, idempotent receipts. Stance (human's choice, in contracts): `fair` adds no blocked progress, no paid random items, nothing that harms another player; `aggressive` allows paid random items, skip offers and interference products with free counterplay. The guardian `policy` mode checks the platform rules in both.

## 8. Social and multiplayer
- Ask: does another player make the game better (cooperation, rivalry, trading, showing off) or only add noise?
- Ask: what happens with 1 player, 2 players and a full server? Is anything griefable?

## How to cite
In the critic's `fixes` or `taste_notes`: `[lens 4 Difficulty] first gap fails 3 times in a row with a 4 s respawn -> shorten the retry`. One lens per finding, with the observable evidence.
