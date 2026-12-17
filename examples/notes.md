# CueAtlas

6 notes · 3 sources

## Equal durations can feel different

`timing` · lesson · visual

At 00:01 the orange marker has covered 52\.8% of the track\. The linear marker has covered 22\.2%\. Both arrive at the same time\.

**Scope**  The two tracks in Motion Studies\.

- Motion Studies · Mira Chen · 00:00–00:04 (`motion`)

**Tags**  timing · easing

## Why did the marker pass 100%?

`overshoot` · lesson · visual

At 00:06\.125, back ease\-out reads 110\.0% and cubic ease\-out reads 92\.5%\. The orange marker crosses the guide, then returns to the endpoint\.

**Scope**  The two tracks in Motion Studies\.

- Motion Studies · Mira Chen · 00:04–00:08 (`motion`)

**Tags**  overshoot · easing

## Keep the indicator on its track

`bounded` · lesson · visual

In the last scene the orange track uses cubic ease\-out\. Its marker stays inside the guide while the green marker travels beyond it\.

**Scope**  The two tracks in Motion Studies\.

- Motion Studies · Mira Chen · 00:08–00:12 (`motion`)

**Tags**  easing · progress

**Compares**  `overshoot`

## When is extra travel useful?

`context` · lesson · caption

Inez welcomes extra motion in a decorative marker and rules it out for a progress indicator\. The purpose of the component changes the recommendation\.

**Scope**  A design critique available only as timed text\.

- Design critique · Inez Ruiz · 00:00–00:04\.600 (`critique`)
- Design critique · Inez Ruiz · 00:04\.600–00:09\.800 (`critique`)

**Tags**  progress · overshoot

**Qualifies**  `overshoot`

## Back easing breaks the limit

`back-test` · failure · failed

The peak is 1\.1000 at t = 0\.580\.

**Scope**  A simulated progress indicator with a hard upper bound\.

**Environment**  Python, normalized time in \[0, 1\], 1,001 samples\.

**Expected**  No sample should exceed 1\.0\.

**Limits**  A discrete numerical test cannot establish how an animation feels\.

1. Set k = 1\.70158\.
2. Sample 1 \+ \(k\+1\)\(t\-1\)³ \+ k\(t\-1\)² every 0\.001\.
- Curve measurements · Lab · 1\.0 · back\.peak (`measurements`)

**Tags**  overshoot · progress

**Supports**  `overshoot`, `context`

## Cubic easing passes the retest

`cubic-test` · experiment · passed

The maximum is 1\.0\. No sampled position moves backward\.

**Scope**  A simulated progress indicator with a hard upper bound\.

**Environment**  Python, normalized time in \[0, 1\], 1,001 samples\.

**Expected**  No sample should exceed 1\.0\.

**Limits**  A discrete numerical test cannot establish how an animation feels\.

1. Keep the same sample times\.
2. Evaluate 1 − \(1 − t\)³ at each point\.
- Curve measurements · Lab · 1\.0 · cubic\.peak and cubic\.monotone (`measurements`)

**Tags**  overshoot · progress

**Retests**  `back-test`, `bounded`
