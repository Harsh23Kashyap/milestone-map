# Prospective milestone-placement study

## Question and source boundary

Can milestones chosen from a calibration navigation trace reduce subsequent replay work, and how does that choice fail when navigation shifts? All policies must reconstruct exactly the same requested transcript states. This tests a bounded original implementation of the paper's milestone idea, not THYME/SAGE software or a user study.

The full ten-page author-hosted copy of Using Transcription and Replay in Analysis of Groupware Applications, by Seth Landsman and Richard Alterman, has been read to EOF: 629 extracted lines, Figures1–6, Tables1–2, the replay equations and Definition1; all ten page renders inspected. MITRE's publication page lists June1,2006; the historical author's homepage also lists CS-05-259/MTR06B0000016. No recent publication is inferred. The two historical toolkit/lab hosts timed out and the MITRE-hosted PDF returned403; no toolkit source or license was acquired, and no upstream code will be executed or redistributed.

Printed Definition1step4 uses the contradictory inequality X>J>=I even though step2 requires J<I. This implementation explicitly follows the surrounding prose: restore milestoneJ<=I, then apply events with J<X<=I. It is an interpretation of the described algorithm, not a literal reproduction of the contradictory formula or a claim about an upstream software defect.

## Frozen authored domain

Use transcript lengths N∈{8,12,16}, event phases0/1/2, three cost profiles and optional milestone budgets K∈{1,2,3}. A position means the state after that many events; position0 is always available and does not consume K. Each event is indexed1..N. Kind cycles through chat, set, delete, navigate by (index−1+phase)mod4. Chat appends an authored note, set assigns one of three board keys, delete removes a board key if present, navigate replaces a page identifier. The complete transcript has no missing, duplicate or nondeterministic events. It models three components: chat log, board map and current page.

Costs are authored work units, not measured timings: flat=all1; chat-heavy=chat9/others1; board-heavy=set/delete9/others1. Every method sees identical transcript semantics and costs. Snapshots are complete immutable copies, not per-component distributed snapshots. Snapshot count is matched; snapshot byte sizes need not match. Copy/load/storage/selection runtime and actual CPU performance are not modeled.

Construct six deterministic navigation patterns, each16requests in [0,N]: uniform=floor(i*N/15), i0..15; early cycles0,1,2,3; late cyclesN−3,N−2,N−1,N; middle cyclesfloor(N/2)−1,floor(N/2),floor(N/2)+1,floor(N/2); edges alternates1,N−1; chat cycles through post-chat event positions. Cross all six calibration patterns with all six evaluation patterns, including stable and shifted pairs. Ordering and repeated requests are retained. There are3×3×3×3×6×6=2916contexts, with16calibration and16evaluation requests each. These are exhaustive authored contexts, not independent samples or real navigation rates. No seed.

Freeze full events, costs, both query lists, ordering, source identity and protocol hash before scorer execution. Navigation behavior is authored input, not selected from evaluation outcomes. Labels such as stable and shift summarize the pattern names; different pattern names may have overlapping target positions.

## Policies fixed before scoring

- Uncached reference: restore state0 and apply every event through the target; no optional milestones. This is the paper's described brute-force approach, implemented locally.
- Uniform-position baseline: K milestones floor(j*N/(K+1)), j1..K. This placement is an authored control; the paper does not prescribe it as SAGE's exact policy.
- Uniform-work simple control: for each j1..K choose the unused position1..N whose cumulative work is closest to j*W(N)/(K+1); break ties by lower position, then sort all chosen positions. It uses transcript costs but no query outcomes.
- Calibrated placement extension: choose exactly K positions minimizing total weighted replay work on the calibration requests. Use dynamic programming over consecutive predecessor intervals, breaking equal-objective ties lexicographically by the sorted position tuple. Evaluation requests cannot influence selection.
- Evaluation oracle: solve the same placement problem using the evaluation requests. It is an explicit hindsight lower bound, not a deployable competitor or the proposed extension.

Each optional-cache policy materializes its K snapshots during one full forward transcript pass. The common materialization work is W(N), reported separately. Uncached preparation work is0. The evaluation restores the nearest milestone at or before each requested target and independently reapplies the missing suffix, even when the target follows the previous request. No carryover-state optimization or online cache mutation is used. A target equal to a milestone requires zero transition applications. Cached states must remain unchanged throughout evaluation.

## Endpoints and interpretation

Correctness is mandatory: every reconstructed state for all16requests under all5policies must exactly match the full-prefix reference. Save canonical state hashes, all reference states for positions0..N, milestone sets, calibration objective, query target/nearest milestone/applied event IDs/weighted work and summed/worst query work. Record optional snapshot counts and common materialization work. Primary paired endpoints compare calibrated versus uniform-position and calibrated versus uniform-work total evaluation replay work: lower/tie/higher with exact integer arithmetic, separately for stable and changed pattern labels. Also retain worst-request work, uncached totals and oracle regret. Secondary total includes materialization work to keep preparation from disappearing from the report.

A lower evaluation work result supports the placement only for that fixed context/cost model. A higher result is a valid distribution-shift failure and must remain visible. Oracle regret is an explanatory bound, not an algorithmic performance guarantee. No speedup, storage compression, real-user latency, ethnographic finding or full toolkit reproduction is claimed. No confidence intervals for this deterministic domain. Website examples are post-hoc navigation, not a new primary sample.

## Independent checking and controls

An independent checker computes expected component states from event positions (chat prefix, last set/delete per key, last navigation) without using the scorer's transition function. Brute-force every combination of K milestone positions to verify both selected calibrated/oracle objectives and lexicographic tie breaks, independent of the dynamic program. Recompute uniform placements, every predecessor interval, event list, query work, state hash, snapshot count, per-case summaries and paired aggregates. Check immutable caches before/after execution. Independently validate the factorial cohort and all navigation/range constraints.

Hand cases cover exact milestone, target0, targetN, backwards seeking, repeated requests, noninvertible set/delete and the inclusive J<X<=I boundary. Malformed input guards must reject out-of-range query/position, invalid cost/budget and invalid event schemas. Plant corruptions in state/hash, milestone, query cost and interval boundaries; retain first failures. Clean replay to a fresh directory must preserve original outputs. Stop after all2916sealed contexts and planned checks. Any post-outcome amendment must be labeled and retained; no tuning on evaluation requests.

No email, form, issue or other contact is authorized. Current official lecturer role and historical paper authorship do not establish MS supervision, admissions authority or funding.
