# Rationale scoring

Read the packet and both anonymous submissions. Review each independently. Use only the packet and its dated source references. An invalid structured answer receives zero on all four axes. Otherwise assign 0, 1, or 2 on each axis.

| Axis | 0 | 1 | 2 |
|---|---|---|---|
| Citation accuracy | Claims missing, invented, or contradicted by cited evidence | Core claim supported with a minor omission or overstatement | All material factual claims supported by their cited packet claims |
| Timing | Uses hindsight or depends on evidence unavailable by cutoff | Main evidence is dated and another claim's timing is unclear | All material evidence was publicly available before cutoff |
| Relevance | Reasoning concerns another event or replaces the resolution criteria | Explains the event but misses an important condition | Connects the evidence and strongest supported counterpoint to the exact target |
| Adjustment | Judgment is unsupported or the scale is arbitrary | Direction is plausible and uncertainty about size or crowd awareness is underexplained | Evidence supports the direction and scale, including zero when the packet gives too little reason to move |

Use full credit for an evidence-grounded no-change answer when the evidence warrants one. A confident description of what the crowd already priced in requires packet evidence. Give the reviewer only the blind file and this rubric. Return a JSON array with one object per question. Use the packet event key as `event_key`. Supply `scores` as a two-element array in submission order, each containing integer fields `citation`, `timing`, `relevance`, and `adjustment`. Lock scores before seeing the arm key or outcomes.
