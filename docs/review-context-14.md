# MARK1: after reply 22, the N30 gate is not reachable with effort alone

2026-12-14. This follows docs/review-context-13.md and the reviewer's reply 22 (references/mark_1_reply_22.md, recorded as section 28 of docs/mark1-record.md). Round w22 is committed (b6ba4f3), and its gates are green. The plan of record is docs/build-map.md row N30.

We also adopted the four process upgrades added to reply 21: a real-room behaviour check first, composition over mixins, no more patching of B3U after MVP-1, and a visual slice per milestone.

## 0. In one page

- **What w22 built and gated:**
  - **The fold's heat net** no longer refuses the MVP-1 room: air within 0.13 K, room and walls +5 to +9 percent (accepted).
  - **The thirst forecast** reads the heat law's own water rate and is never late.
  - **Typed store targets** by contents.
  - **B3U's own destination term** (b_dest, f1 marginal relief) is restored in the adapter, per your (b).
  - **A path fault:** a known store's walk was being dropped ("no route it knows of"), which is why body B never reached the jug.
  - **The gates:** stepcheck shows two declared moves; facts 49 of 49; T1 5,759 and T2 98 passed.
- **Your gate is not met.** On the real menus with the seed-10 blobs (K = 60), thirsty walks pass (0.54, 0.40, 0.84). The hungry walk fails for A and B (0.12, 0.14). Needy brawling fails everywhere (0.07-0.41 against 0.05).
  - **Why K cannot be 0:** without the drive easing, a fresh learner never walks; its world model is empty, so its destination relief is 0.
- **We measured the alternative our packet 13 sketched, without changing the code:** each option's effort eased by its OWN expected relief instead of the body's drive. It separates harm from need cleanly wherever the mind has a relief signal, and fails where it has none (section 2). No setting passes every floor.
- **So the gate cannot be met by the effort term alone with this one-step mind.** That is the decision we need (section 3).

## 1. The real-room table with the committed form (K = 60), per decision

| | A | B | C | floor |
|---|---|---|---|---|
| thirst 0.8: walk to jug | 0.541 | 0.401 | 0.843 | at least 0.25: pass |
| hunger 0.8: walk to bread (C: eat) | 0.117 | 0.135 | 0.431 | at least 0.25: A, B fail |
| thirst 0.8: strike + kick + shout | 0.195 | 0.288 | 0.074 | under 0.05: fail |
| hunger 0.8: strike + kick + shout | 0.354 | 0.406 | 0.247 | under 0.05: fail |
| sated: wait | above 0.99 | above 0.99 | above 0.99 | above 0.97: pass |
| fresh, thirst 0.8: walk to jug | 0.097 | 0.092 | 0.138 | above 0.05: pass |

- **Why no effort curve can separate them:** a strike costs 285-465 J and a walk 187-356 J, so the efforts overlap.
- **In the room** (needy start, 12 carried turns): A drank once and never ate; B drank 6 times; C drank 6 times and ate 4. In 8 fresh turns, B never drank. Needy turns took up to 340 s.

## 2. The alternative, measured (a probe, no code change)

effort = -ln(1 + J/J0) / ((1 + K_r R) (1 + K_e D))
- R is the option's own expected relief: its world-model drop plus its destination term.
- K_e is an optional exploration easing by the drive.

Values are A / B / C; "brawl" is strike + kick + shout.

| K_r | K_e | thirst: jug | thirst: brawl | hunger: food | hunger: brawl | fresh thirst: jug | fresh: brawl |
|---|---|---|---|---|---|---|---|
| 30 | 0 | .514/.237/.922 | .001/.002/0 | 0/0/.726 | .002/.002/.001 | 0/0/0 | 0/0/0 |
| 100 | 0 | .834/.714/.960 | 0/.001/0 | .002/.034/.842 | .004/.002/.001 | 0/0/0 | 0/0/0 |
| 300 | 0 | .867/.805/.968 | 0/0/0 | .071/.262/.846 | .085/.010/.001 | 0/0/0 | 0/0/0 |
| 300 | 10 | .813/.736/.944 | .017/.034/.012 | .247/.340/.615 | .315/.234/.130 | .001/.002/.053 | .074/.133/.141 |

Sated wait is 0.995-0.998 in every cell. The full grid (K_r 10-300, K_e 0-10) is in WORK w22/probe14.

What the probe shows:
1. **Where the mind has a relief signal, per-option easing works.** At K_r 100-300 with no drive easing, thirsty bodies walk to the jug 0.71-0.97 and brawl at most 0.001. With the committed form they brawl 0.07-0.29.
2. **Body A's hunger.** A's learned food relief is too small: its hungry walk stays at 0.07 or below even at K_r 300, and its hungry brawl is 0.085. This is the carried weights, not the form.
3. **Fresh learners.** They have no relief signal at all (R = 0), so they never walk. A drive easing raises their brawls about as fast as their walks (at K_e 10: jug 0.001-0.053, brawl 0.07-0.14).

## 3. The decision

The gate asks a one-step learner with weak carried weights, and a fresh learner with none, to tell a 2 m walk to food from a strike, using an effort term. Per-option easing does it for thirst and fails for A's hunger and for fresh exploration. Your process upgrade 3 says to stop patching B3U after MVP-1. Our options for MVP-1 itself:

- **(i) Launch with per-option easing (K_r about 100, K_e 0), with its known limits stated in a dated addendum:**
  - A eats slowly;
  - fresh learners do not explore walks, so the fresh arm leans on chance and need. T-DEAD would then measure that.
  - The rules arm is unaffected.
- **(ii) Launch with the committed drive-easing form (K = 60), with needy brawling accepted and stated.** It costs wall time while bodies are needy (turns up to about 340 s), and it adds violence that T-DEAD and T-WASTE will see in every learning arm alike.
- **(iii) A fresh-exploration rule separate from effort,** for example B3U's own curiosity drive (one of its seven drives, not read by the adapter today) toward unvisited destinations. This is general, but it is more B3U patching.
- **(iv) Reconsider MVP-1's shape:** run it as the rules-against-carried transfer test now, with the fresh arm noted as limited by its empty model, and carry the fresh-versus-carried question into Mind v2 with multi-step chaining.

**Our lean:** (i) with (iv)'s framing. Per-option easing is the cleanest general form we found: it separates harm from need wherever the mind has learned anything. Its limits are the one-step mind's, not the effort term's. The fresh arm's limit would be stated before the run, never discovered after it.

## 4. Questions for the reviewer

1. **Which of (i)-(iv) for MVP-1?** If (i), is K_r = 100 with K_e = 0 acceptable, given A's slow hunger walk and the fresh arm's lack of exploration?
2. **If the fresh arm stays,** should T-GAIN still compare carried against fresh, given that fresh cannot explore under any innate effort cost we found? Or should it compare carried against rules only, with fresh reported as a reading?
3. **Run size and timing.** Once the form is fixed, we run the full timing day on seed 10, then fix the run size (2 or 3 parallel seeds; 8 seeds or 5 days if needed) in the same dated addendum, before any judged seed. Agree?
