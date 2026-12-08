# Design

Milestone Map presents an analyst's replay journey: select an authored episode, compare total work, choose a placement, restore its milestone and step through the suffix toward a saved target. The primary finding is a negative navigation-shift case, with stable and improved cases immediately available. Modeled work, preparation work and unmeasured latency stay visibly separate.

The workbench uses green for stored state, rust for the replayed suffix and a ring for the viewed position. The authored SVG shows the full event range and exact milestone/target, with a text caption and complete query receipt. Component views expose the chat log, board and current page. Full requested-state hashes are labeled separately from viewed prefixes. A policy table retains the hindsight oracle and preparation cost rather than hiding them behind a headline.

Desktop uses settings beside the replay surface; phone stacks them. The SVG's 360-unit viewBox preserves readable labels at 390px. Wide tables use labeled horizontal scroll regions. All three desktop and phone views were inspected in Chrome; the actual phone diagram and component states were reviewed. UI/unslop critique rates each view at least 8/10 for task usefulness, factual specificity, restraint and hierarchy; this is internal judgment, not a user study. The initial landmark issue was fixed and rechecked.

Playback is controlled, pausable and finite. It stops on policy/request/view/episode changes and is disabled when the reduced-motion media query matches. No decorative loop runs. Native focus outlines use a 3px rust ring. Sampled text palette contrast is at least 5.96:1; automated contrast incompletes and unverified accessibility states remain explicit in QA.md.
