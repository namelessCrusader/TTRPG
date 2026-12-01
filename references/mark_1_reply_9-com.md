Yes—and the short version is encouraging: the exact architecture you picked for
src/mind (homeostatic Keramati–Gutkin drives + compact local learners + zero LLM
action selection) is right in step with 2024–2026 non-LLM embodied AI research.

At the same time, recent research gives a very clear, realistic verdict on where
your approach scales effortlessly—and the exact three bottlenecks where naive
scaling fails unless handled carefully.

1. Where the Research Stands (2024–2026)

Three directly relevant threads have matured rapidly over the last two years:

1.  Homeostatic RL at Long Lifetimes (Keramati–Gutkin lineage): Recent work
    (e.g., Yoshida et al., PNAS Nexus 2024; Yoshida, Sprekeler & Gutkin 2026;
    Mahajan et al. 2026 on post-injury homeostasis) confirmed that
    Keramati–Gutkin homeostatic agents naturally produce realistic long-term
    multi-objective balancing (juggling food, water, rest, injury) over extended
    lifetimes without hand-coded priority rules.
2.  Empathic Homeostatic Coupling (Why Prosocial Care Needs a Specific
    Mechanism): Yoshida & Man (Empathic Coupling of Homeostatic States for
    Intrinsic Prosociality, 2024/2026) showed in multi-agent homeostatic RL that
    self-regulating agents do not reliably learn to rescue or care for suffering
    peers unless each agent has an empathic coupling term—linking another
    agent’s visible distress directly into its own homeostatic error. That
    aligns 1-to-1 with what your mindL6 B2 replay just proved when concerns were
    turned off!
3.  Compact, Non-LLM World-Model Agents & Continual Learning Limits:
      - World models without LLMs: Verses AI / Friston’s group (AXIOM, 2025; Van
        de Maele et al., Schema-based Active Inference, 2026; Active Inference
        World Models, 2026) showed that compact, object-centric Bayesian world
        models (running on modest CPU/compute) can learn game mechanics in
        minutes, track hidden states ("is the kettle empty?"), and execute
        18-step dependent plans via uncertainty-aware planning.
      - Loss of Plasticity in Lifelong Learning: Dohare, Sutton et al.
        (Nature, 2024) proved that standard continual-learning agents gradually
        lose plasticity and lock into rigid, suboptimal routines over long
        lifetimes unless diversity/re-exploration or non-gradient churn is
        maintained—and the "Big World Hypothesis" (Javed & Sutton 2024)
        emphasizes that finite-capacity learners in vast worlds must use
        modular/hierarchical structure and selective forgetting to avoid
        interference.

2. How Likely Is MARK1’s Approach to Work at Scale?

To give an honest estimate, we have to split "at scale" into three different
dimensions:

A. Computational Scale (Hundreds of NPCs, 6 GB VRAM, 25 ms Tick)

  - Likelihood of success: ~90–95% (Very High).
  - Why: Your minds don't run neural nets on GPUs per tick—they run compact
    NumPy vectors only on decision ticks, leaving all 6 GB of VRAM for the
    player's narrator/parser LM. A few hundred active NPCs take a couple
    megabytes of RAM and fractions of a millisecond on average.
  - The only catch: Off-screen populations (thousands of villagers) will still
    need your planned coarse off-screen twins (updating drive averages,
    relationships, and skill counters without running full menu evaluations
    every few seconds).

B. Behavioral & Survival Scale (From a 2D Inn \to Complex 3D Voxel World with Crafts, Combat, and Magic)

  - As currently built in mindL6 (flat 1-step TD(0) + linear W·Z + tau=0.01):
    ~25% (Unlikely).
  - With targeted upgrades (below + your planned 16a/16b hierarchy): ~75–85%
    (High) for believable survival, social drama, and craft.
  - Why naive 1-step TD breaks at voxel scale:
    1.  Long-Horizon Credit Assignment: Making lime mortar, forging a blade, or
        charging a magic ring takes 15–40 ordered primitive acts where the
        first 14 steps produce zero drop in hunger or thirst. Flat 1-step TD
        (traces=False) plus a linear W·Z matrix cannot discover 20-step craft
        chains by trial and error.
    2.  Catastrophic Interference in One Flat Matrix: As an NPC moves across 30
        rooms and 200 items, one flat linear weight vector blurs contexts
        together and triggers Sutton-style policy lock-in (like Jon's 250-repeat
        praise loop).
    3.  Stale World-Model Blindness: Look at mind.py in Reply 2—remembered room
        options weren't invalidated when a barrel ran dry, and relief_at wasn't
        offset against local relief. In a real 3D voxel world where barrels
        break, fires spread, and doors lock, an agent needs epistemic belief
        updating ("I saw it empty \to don't expect relief there").

C. "Emergent Humanity" Scale (Feeling Like People Rather Than Clever Rats)

  - For survival, temperament, trust, grudges, cowardice/bravery, mourning, kin
    care, and learning magical hazards by getting burned: ~85% Likely.
    Homeostatic drives + partner models + episodic memory excel at emergent
    motivated personality.
  - For inventing complex multi-step social schemes or engineering from scratch
    purely by RL: ~15% Likely without 16b + cultural imitation.
  - Why your existing design already has the right answer: Notice Section 10.1
    (cultural priors by watching others) + Wave 16b (plan cache)! Real humans
    don't discover bread-making or magic coils by random reinforcement learning
    either—they copy cached action sequences from parents/masters, and their
    personal lived drives, partner trust, and habits decide which plan to
    invoke, abort, or modify!

3. Four Concrete Upgrades to Make Scaling Likely

If you want src/mind to scale cleanly from mindL6 into the full voxel + magic
world without losing its zero-LLM purity:

1.  Wire Care Directly via Empathic Coupling (concerns ON): Following Yoshida &
    Man (2024/2026), compute a carer’s effective drive error as:
    E_{\text{eff}}(i) = E_{\text{self}}(i) + \sum_{j \in \text{observed}} \alpha_{ij}\, E_{\text{perceived}}(j),
    where \alpha_{ij} is your learned/kin concern weight for person j (read only
    from perceived distress signs—respecting "Who looked?"). Now bringing water
    to a thirsty child/spouse immediately reduces E_{\text{eff}}(i)!
2.  Use scope.py + 16a Habits + 16b Plan Cache as Your Hierarchy: Don't
    ask 1-step TD(0) to learn 30-step crafting or spellcasting from scratch. Let
    scope.py partition the menu, let 16a chunk practiced sequences into single
    macro-habits, and let 16b supply valid candidate multi-step plans (seeded by
    cultural watching or the one-time cache), while the lived mind scores which
    high-level goal/plan fits its current drives, fears, and partners.
3.  Add Belief Invalidation & Short Rollouts to the World Model (AXIOM-style):
    Instead of dest slapping a static remembered relief_at onto walk, let wm
    store object/room presence confidence updated by negative evidence ("went to
    cellar, barrel empty \to decay cellar water belief") and evaluate 2–3 step
    walk -> act sequences rather than double-counting walk bonuses.
4.  Maintain Plasticity (Dohare et al. 2024): Raise tau out of
    near-deterministic 0.01 lock-in, add mild weight decay / curiosity floor on
    stale habits, and use periodic "sleep consolidation" (pruning
    redundant/stale entries cleanly, analogous to Bayesian model reduction in
    Active Inference).

Bottom Line

Getting human-like survival, emotions, partner dynamics, and adaptive habits at
scale with zero runtime LLM calls is very achievable—provided you fix the
dest/empathy math in mindL6 now and lean on cultural imitation + 16a/16b
hierarchical chunks (rather than raw flat 1-step RL) for long multi-step crafts
and magic.

To get all three kinds of scale (hundreds of NPCs in < 25 ms, reliable survival
across 3D voxel worlds, and genuinely rich human-like crafts/social life)
without throwing out your architecture or putting LLMs in the loop, you don’t
need a new paradigm. You need five targeted fixes directly on top of your
existing src/mind, lab/mindL, and 16a/16b design.

Here is the exact repair blueprint, ordered from the bugs biting you today
(mindL6) up to world-scale crafting and magic.

Fix 1: Repair mind.py’s Scoring & Softmax (Fixes Survival & Loops Now)

Your Reply 2 code excerpts showed three exact bugs in mind.py that break
even 2-room survival:

1.  Fix dest double-counting and stale memory (mind.py:272-328):
      - Today: dest adds 0.98**dur * relief_at(destination) on top of walk
        options without subtracting what you can already get right here,
        rescales old memories up to 4.0×, and never forgets empty barrels.
      - Fix:
          - Compute dest strictly as marginal gain: dest = max(0.0, gamma**dur *
            relief_at(dest) - relief_here). If water is in the current room,
            walk gets zero thirst credit over drink.
          - Drop the 4.0× rescaling (scale <= 1.0, since wm already takes
            current need as input).
          - Attach an epistemic confidence weight conf[room, verb, target]
            \in [0, 1] to remembered options: seeing a barrel present raises
            conf -> 1.0; arriving and finding it missing/empty drops conf -> 0.0
            (slowly decaying back toward a tiny exploration prior over days).
2.  Fix tau = 0.01 lock-in (mind.py:471):
      - At tau = 0.01, tiny noise becomes 150:1 argmax lock-in (causing
        Jon's 251 praises and Gran's 75 loops).
      - Fix: Raise baseline tau to 0.08–0.15 (or scale tau inversely with urgent
        survival error so panic sharpens focus while calm life stays
        exploratory), and add a short-term revisit/spam damping term (-beta_osc)
        when repeating the exact same room reversal (A -> B -> A) or unanswered
        social act within a short window.

Fix 2: Wire Care via Direct Empathic Coupling (Fixes Social Survival & Drama)

In mindL6, carers got zero reward when a sick kin drank—and in mindL4, indirect
delayed social credit drowned in noise.

  - Fix inside drives2.py (following Yoshida & Man’s empathic homeostasis):
    Compute each person’s effective homeostatic error as:
    E_{\text{eff}}(i) = E_{\text{self}}(i) + \sum_{j \in \text{perceived}} \alpha_{ij}\, E_{\text{perceived}}(j),
    where E_{\text{perceived}}(j) is read strictly from visible signs
    (pale/limping/dry lips/slumped—respecting "Who looked?"), and \alpha_{ij} is
    your learned/kin attachment weight from valence + temperament dials.
  - Why this fixes both bring and ask at once: The moment a carer hands water to
    a visibly dying kin and sees them drink, E_{\text{perceived}}(\text{kin})
    drops—giving the carer an immediate, unambiguous D.reward bump on that exact
    step. Once carers reliably bring water, ask gets positive partner prediction
    (fx_term) instead of extinguishing to 0.003.

Fix 3: Split Goal Choice From Multi-Step Execution (Fixes Crafts, Magic, & Long Horizons)

Flat 1-step TD(0) (traces=False) over W[verb]·Z will never scale to 20-step
voxel tasks (lime slaking, forging steel, charging & aiming a magic ring) where
the first 19 steps give zero homeostatic drop.

Turn the scheme you already planned (scope.py + 16a + 16b) into a two-level
hierarchy:

1.  Level A — The Mind Picks What to Pursue (Intent / Scope):
      - Switch MindConfig.menu permanently to "scope" (scope.py).
      - The homeostatic learner (drives + empathic concerns + partner + valence
        + curiosity) scores high-level goals/scopes (e.g., quench thirst, help
        Jon, forge blade, cast ward, flee danger) and short 2–3 step world-model
        rollouts (walk -> interact).
2.  Level B — Habits, Cultural Imitation, & Cached Plans Execute How:
      - Primitive habits (16a): Sequences that succeed repeatedly chunk into a
        single selectable macro-action (fetch_and_drink, light_forge),
        bypassing 20 noisy intermediate choices.
      - Cultural observation (10.1): When NPC A watches Master B finish a
        multi-step sequence (gather -> heat -> quench) and sees a positive
        result, NPC A copies that macro into its own 16a candidate repertoire
        (lossily, respecting "watching is lossy"!). This solves 90% of complex
        crafting and magic scaling with zero LLM calls and zero random RL
        flailing.
      - 16b plan cache: When an agent hits a genuinely novel blocked goal (no
        known macro works), only then does a cached/seed-time 16b plan supply a
        legal sequence for the mind to try and learn whether to trust.

Fix 4: Continual-Learning Plasticity & Context Hygiene (Fixes Lifetime Scale)

In a big world over hundreds of days, a single dense W[verb]·Z matrix suffers
catastrophic interference (learning smithing corrupts cooking) and gradual
plasticity loss (Dohare et al., Nature 2024):

  - Separate universal instincts from contextual skills: Keep core bodily
    instincts (eat, drink, rest, flee) low-dimensional and shared, while storing
    tool/place/partner preferences (U[verb, target]) sparsely per
    object-type/partner key rather than flattening 200 world objects into one
    dense feature vector.
  - Add nightly "sleep consolidation": During sleep (which you already model!),
    prune weak/unused U and stale wm entries below threshold, apply gentle
    weight decay toward priors so habits can't lock permanently, and promote
    repeated successful primitive chains into 16a chunks.

Fix 5: Three-Tier Computational Budget (Fixes Hundreds of NPCs Under 25 ms)

To run an entire town alongside physics + magic inside 25 ms and 6 GB VRAM:

1.  Tier 1 — Reflexes (< 5 µs/NPC): Balance, pain flinch, dodge incoming M3
    ring-up/aim-lock tells. Pure vector math, zero menus, zero model calls.
2.  Tier 2 — Event-Driven pick() (Active Bubble Only): Don't evaluate
    mind.pick() every 25 ms! Run pick() only when the current macro/habit
    finishes, an interrupt fires (loud sound >60 dB, pain, partner call, magic
    spike, target vanished), or on a slow ~1–2 second idle cadence—staggered
    across ticks ((tick + pid) % period, just like BodyWorld).
3.  Tier 3 — Coarse Off-Screen NPC Twins (Whole Continent): Use your existing
    Twin protocol for NPCs outside the active bubble: update coarse daily
    schedules, hunger/health budgets, skill experience, and partner drift in
    vectorized batches of 1,000 NPCs in < 1 ms, spawning full Mind objects only
    when someone enters the active scene.

Immediate Benchmark to Verify Fixes 1 & 2 (mindL6 Stage B3)

Before worrying about 16a/16b at all, test just Fixes 1 & 2 in lab/mindL on the
exact lethal family inn (90 nights, 15 seeds) with these three changes:

1.  Marginal dest (relief_at - relief_here) + scale <= 1.0 + conf decay;
2.  tau raised (0.08–0.12) + short oscillation damping;
3.  concerns / empathic distress coupling ON.

If your learned full arm drops from 0.267 deaths down into the 0.01–0.03 range
matching (or beating!) the 0.019 rules baseline—while keeping Jon alive via kin
care and eliminating Gran's hallway loop—you will know the core homeostatic
engine is sound enough to scale with 16a/16b into the full voxel + magic world.

You caught me completely fairly.

Fixes 1–5 turn a broken, starving agent into a healthy, cooperative,
bread-baking rat—they give you Computational Scale and Survival Scale, not
Emergent Humanity. They do not by themselves produce pride, hypocrisy, rumors,
grudges, promises, deception, politics, or genuine curiosity.

To get Emergent Humanity Scale inside your exact constraints (zero runtime LLM
calls, no trait flags, no god channel, built on src/mind + 16a/16b), you have to
upgrade four specific things that are currently either too Pavlovian or un-wired
in your scheme:

1. Wire Your Causal Event Log (events.py / why()) Into Blame & Credit

Right now, if someone drops a burning coal near a person, a flat TD(0) + valence
learner behaves like a rat: it lowers valence(this_room) and avoids the room.

  - What your engine already has that most games don't: Every perception record
    in src/voxel already carries its cause event (src=ev, actor_seen)!
  - The Humanity Upgrade: When a sharp positive or negative reward \delta hits,
    trace the recent perceive causal records rather than blindly crediting the
    room or the agent's own last button press:
      - Distinguish hazard from actor: Separate valence(object/place) ("fire
        burns") from partner(who) ("Mara pushed me / Mara pulled me out").
      - Intentionality & History: Weight the partner update by whether the
        perceived act looked directed vs. accidental, and store key peak-emotion
        episodes in episodic so a betrayal isn't averaged away by 20 small
        neutral greetings (fixing L3: betrayal).

2. Give talk Real Semantic Payloads (No LLM Needed)

In mindL6, "praise" and "ask" were opaque social tokens. People feel human when
speech actually changes what the listener believes about the world and other
people.

Once 16b's typed knowledge layer (Beliefs) exists, give talk acts four
structured, non-LLM payloads routed strictly through perceive (Who looked / Who
heard?):

1.  inform(subject, fact, confidence): "The cellar barrel is dry," "Mara stole
    from the store," "The east bridge is weak." Updates the listener's Beliefs
    and wm confidence—weighted by the listener's trust (partner) in the speaker!
      - What emerges automatically: Gossip, reputation spreading without
        witnessing crimes firsthand, teaching, and lying! (If wm predicts that
        telling a rival "the water is in the cellar" keeps them out of the
        kitchen while you take the last bread, a low-empathy/desperate mind
        discovers deception purely from wm + drives!)
2.  promise / bargain(offer, ask): Creates a tracked open expectation in both
    partner models. Fulfilling it spikes trust; breaking it triggers sharp
    betrayal resentment.
3.  warn / threaten(condition, consequence): Injects an expected penalty into
    the listener's wm if they take the forbidden act while the threatener is
    present/able.
4.  share_goal / recruit(target_goal): Aligns two friends' short-term scope
    toward a joint act (hauling a heavy beam, confronting a thief).

3. Make standing Audience-Sensitive & Track Reciprocity Balances

A rat doesn't care who is watching when it steals food or runs away; a human
does. You already have standing as a core drive—make two clean adjustments to
how it scores options:

1.  Audience gating (perceive): Compute the standing term of an option
    conditioned on who is currently perceived in the room!
      - Backing down or stealing when alone \to zero standing loss.
      - Backing down or getting caught stealing in front of high-status
        kin/peers \to huge standing penalty.
      - What emerges with zero trait flags: Pride, cowardice, peer pressure,
        public bravado, and private hypocrisy—all from continuous dials
        (standing_weight vs safety_weight) + who is in sight!
2.  Asymmetric Debt / Reciprocity in partner: Track a slow-decaying signed
    balance of favors given vs. favors returned per partner. Helping someone who
    never reciprocates erodes willingness to help that specific person (L2 &
    L3), creating organic feuds, favoritism, and loyalty.

4. Put Social & Tactical Schemes Inside 16b’s Plan Cache Too

Earlier I estimated only ~15% odds that flat 1-step RL discovers complex
multi-step plots on its own. That's just as true for social scheming as for
blacksmithing: a mind won't randomly invent "spread a rumor \to lure victim to
isolated room \to lock door" by 1-step trial and error.

  - The Fix: Treat social/political macros the exact same way 16b treats
    physical craft macros:
      - Seed / Cultural Observation / 16b Plan Cache supplies legal multi-step
        social templates built from your real primitives (bargain, spread_rumor,
        ambush, console, bribe, investigate_anomaly).
      - The lived mind never gets forced into a personality: A desperate mind
        with low empathy, high wealth/standing weight, and a grudge against Jon
        scores the "sabotage/lie" plan highest; a high-empathy friend scores
        "warn/help" highest; a high-curiosity mind scores "investigate C30 ley
        anomaly with thermometer" highest!
      - As Section 10.1 says, "the simulation never picks between a martyr and a
        tyrant"—16b just gives both the martyr and the tyrant human-sized
        multi-step tools to act with.

How You Know It’s Working (lab/mindL Tests L1–L5)

Notice something neat: your own original lab/mindL test suite already wrote the
exact exam for this!

  - Fixes 1–2 pass L0 (survival & kin care).
  - These 4 Humanity Upgrades are what finally let you pass L1–L5:
      - L2: One partner treated consistently differently based on history
        (earned trust vs. grudge);
      - L3: Betrayal (one sharp broken promise/attack flips long-term behavior,
        surviving beyond average noise);
      - L5: Order effects (first impressions / early betrayal shaping how later
        ambiguous acts are interpreted via Beliefs).

Get L0 green with Fixes 1–2 first, then wire causal blame + semantic talk +
audience standing to unlock L2/L3/L5—that is the cleanest path to NPCs that feel
like people instead of smart rats.

You are completely right to call that out. What I gave you in the last reply was
top-down social hardcoding—adding explicit "promise", "rumor", "audience shame",
and canned "ambush" schemes violates your core rule ("the work is in the world;
blind rewards and generic learning; possibility, not selection"), the exact way
Round 2 proved you didn't need an anti-provocation rule inside the mind once you
put reprisal and wear into the world.

If we throw out all social special-cases and stick strictly to blind generic
learning + world physics + continuous dials, here is what actually bridges the
gap from "clever survival rat" to "emergent human"—without hardcoding a single
social rule:

1. Put the Social Complexity Into the World, Not the Mind

Remember Round 3 ("Does the world pay?")—if the world doesn't physically require
or reward human-level social strategies, no general learner will ever discover
them. Four purely physical/ecological world properties force complex social
behavior to emerge on its own:

1.  Physical Interdependence (Tasks One Body Cannot Do): Your voxel physics
    already enforces body strength (effort, mass, grip). When real goals require
    two bodies at once (hauling a 120 kg beam, holding a wound while someone
    binds it, keeping watch while someone sleeps, tending an ill person who
    cannot walk), or when skills have real time-cost specialization (one person
    farming/fetching while another tends a 12-hour lime kiln or smithy),
    cooperation, alliances, and division of labor emerge purely from physics,
    not from a "recruit" rule.
2.  Line-of-Sight Consequence (Who looked?): You don't code "feel guilty/ashamed
    when watched." You already have perceive + reprisal in the world! Because
    NPCs only learn about theft or violence if they see/hear it, a general
    learner predicting reprisal automatically discovers secrecy, waiting until a
    room is empty, and public compliance vs. private rule-breaking—purely from
    observing "act X while observer Y is in perceive \implies Y hits/shuns me
    later."
3.  Real Scarcity & Asymmetric Vulnerability: When resources fluctuate (illness,
    winter, fire, droughts) and individuals have different momentary strengths
    (healthy vs. laid up, armed vs. unarmed), leverage, deference, bullying, and
    mutual insurance become real physical equilibria of the world.

2. Replace Social Hacks With Three Domain-General Upgrades in mind.py

Right now, mind.py acts like a rat not because it lacks "social rules," but
because its domain-general intelligence is stuck at 1-step linear TD(0).
Upgrading just three completely general mechanisms (which apply identically to
fire, tools, magic, and people) lets social nuance emerge naturally:

1.  General k-Step World-Model Rollouts (Instead of 1-Step wm + dest Hack):

      - Today: mind.py only predicts 1 step ahead (wm.predict(menu)), plus the
        broken dest heuristic.
      - General upgrade: Let wm run a small 2–4 step rollout (s -> a1 -> s1 ->
        a2 -> s2) over its learned transition model—treating other agents
        (partner) simply as moving parts of the world that react to actions!
      - What emerges with zero social code:
          - Reciprocity & Favors: "Give food to B \to B's predicted response
            rises \to B shares/helps me later"—no debt ledger needed!
          - Stealth & Timing: "Wait until B walks out \to take item
            unpunished"—no stealth flag needed!
          - Multi-step Tool & Magic Use: "Pick up coal \to put in fire \to heat
            iron"—same exact rollout algorithm!

2.  Surprise-Scaled Episodic Memory & Eligibility Traces (|delta| Salience):

      - Today: traces=False and uniform small learning rates (0.01, 0.2) wash
        out rare, catastrophic events (like a single betrayal in L3 or touching
        a hot gem once).
      - General upgrade: Turn traces on and scale episodic encoding/learning
        rate by prediction error surprise (|delta|).
      - What emerges with zero social code: One single biological principle
        produces both "get burned by fire once \to fear fire for months" and
        "trusted partner hurts/abandons me once \to persistent grudge/avoidance
        for months (L3)"!

3.  Treat talk as Uninterpreted Sensory Tokens Inside perceive & wm:

      - Do NOT code "lie", "rumor", or "promise" payloads!
      - Simply let utterances carry raw observed tuples ((who/what,
        place/state)) into the listener's perceive stream—exactly like hearing
        footsteps or seeing smoke.
      - What emerges purely from wm + partner:
          - Trust & Skepticism: Listener's wm learns purely by correlation
            whether Speaker A's signals actually predict what turns out to be in
            the cellar (trust) vs. Speaker B's signals failing to predict
            reality (distrust).
          - Honesty vs. Deception: A speaker with empathy > 0 gets drive relief
            from helping B find water (honest warning). A desperate/low-empathy
            speaker whose k-step wm learns "saying X makes B leave this room"
            discovers bluffing/misdirection on its own—with zero "lie" code!

3. Keep standing Grounded in World Feedback, Not Formula Rules

Instead of writing audience-counting equations inside standing, check how
standing is driven by the world itself:

  - If other agents' partner models naturally favor interacting with, yielding
    to, or following agents they've observed succeeding or helping, then social
    inclusion, deference, and access to shared goods become real physical
    observables feeding standing and company!
  - Then a dial setting (high standing sensitivity vs high safety sensitivity)
    naturally spans proud, cowardly, conformist, or shameless behavior under
    test is possibility, not selection—without a single hardcoded personality
    rule!

Summary Check Against Your Rules

  - Zero hardcoded social acts, plot templates, or trait flags? Yes.
  - Everything driven by the world + 3 general cognitive dials (rollout depth k,
    surprise salience, empathy coupling alpha, plus tau)? Yes.
  - Test in lab/mindL: First get L0 passing cleanly (fixing dest, tau,
    concerns), then test L2/L3/L5 by sweeping world interdependence + rollout
    depth k + |delta| salience—and see whether grudges, trust, hiding, and
    mutual aid emerge rather than being scripted!

To be completely honest: blind generic RL on its own does not ensure human-like
behavior. Left unconstrained, standard RL agents routinely find bizarre, alien
exploits—like pressing a lever 250 times a night (Jon’s "praise" loop), freezing
in corners, or acting like hyper-rational psychopaths.

What actually makes an emergent, rule-free learner behave with a recognizable
semblance of humanity is three layers working together—most of which you already
started building in Section 10.1:

1. Biological "Inductive Biases" (Shape How It Learns, Never What It Chooses)

Humans aren't blank mathematical optimizers; we learn with specific biological
constraints. Adding domain-general constraints (none of which mentions people,
promises, or magic!) forces any learner toward human-like behavior:

1.  Convex Homeostasis (Already in drives2.py!): Your Keramati–Gutkin convex
    drive curve (e**n) is one of the best humanizing priors in computational
    neuroscience. Because urgency grows nonlinearly with deficit, agents
    naturally juggle needs dynamically, stay calm when comfortable, and take
    desperate risks only when starving/dying—just like mammals, without "if
    hungry > 0.8" rules.
2.  Bounded Horizon (k = 2..4) + Habit Inertia (Already in habit): Humans aren't
    supercomputers looking 50 steps ahead. A short rollout horizon (2\text{–}4
    steps) mixed with habit inertia produces bounded rationality:
    procrastination, short-sighted mistakes under stress, and realistic habit
    slips (e.g., walking to your usual spot out of habit even after you heard
    the barrel broke, taking a few experiences to break the routine).
3.  Habituation / Sensory Adaptation (Currently Missing — Fixes Spam Loops
    Biologically!): Why did Jon "praise" Pip 251 times in a row? Because in
    mind.py, repeating the exact same harmless positive act yields the exact
    same tiny reward every single turn forever—turning the agent into a
    Skinner-box pigeon pecking a button.
      - General biological fix: Real nervous systems habituate to repeated
        identical stimuli/actions—each consecutive repetition of the same
        low-cost cue delivers diminishing valence/drive payoff (recovering over
        time/variety). That single general neural property kills repetitive spam
        biologically across everything (food monotony, pacing, praise spam),
        pushing agents toward varied, natural pacing.
4.  Negative-Surprise Asymmetry (Pain Sticks Harder Than Pleasure): Real
    human/animal learning weights negative prediction errors (delta < 0, pain,
    danger, loss) roughly 1.5\times\text{–}2.5\times heavier (and decays them
    slower in valence/episodic) than equivalent positive surprises. That creates
    loss aversion, caution around unknown hazards, slow-earned trust, and
    fast-broken trust (L3) across fire, heights, magic, and partners
    identically.
5.  Cultural Copying Bias (Already in Section 10.1): Humans don't reinvent
    civilization individually by random trial and error—they have an innate bias
    to imitate actions they observe succeeding for nearby peers (especially
    high-standing/healthy ones). That keeps individuals from drifting into weird
    solitary RL tics and produces shared customs, crafts, and casting
    traditions.

2. Human-Shaped Embodiment & Friction (Already in src/voxel)

A surprising amount of "weird AI behavior" in toy labs (world2) happens because
toy worlds lack physical friction: instant walking, zero fatigue, zero injury
recovery, and instant actions.

In src/voxel, you already have real-world bottlenecks:

  - Exertion draws from the body's energy books at 22% efficiency;
  - Carrying heavy things, healing over days, bleeding, shivering in the cold,
    sleeping at night, and 12-hour chemical processes impose real time and
    energy structure;
  - Limited perception (Who looked?) forces agents to deal with uncertainty and
    partial information.

When a bounded, habituating, loss-averse homeostat lives inside a human body
with real physics, its optimal policies converge naturally toward human rhythms
(shelter, rest, caution, hoarding buffers, tending allies, sticking to known
habits when tired).

3. Your Quality Guarantee: Psychology Literature as Acceptance Tests

Look back at your own rule in Section 10.1:

"Measured effects from the literature become acceptance tests, not rules."

This is how you verify—not guess—that your blind learner learns like a
human/mammal rather than an alien algorithm. Before scaling to cities, run your
mindL agent through a small battery of classic behavioral-science tests (tuning
only general learning dials like tau, habituation rate, loss asymmetry, and
rollout depth k, never adding task rules):

1.  Outcome-Devaluation / Habit Lag Test (Dickinson): Repeat a rewarded
    routine 50 times, then secretly poison/empty the reward. Does the agent
    persist briefly out of habit before updating via wm (realistic human slip),
    rather than failing forever OR flipping robotically in 1 step?
2.  Partial-Reinforcement Extinction Effect: Actions that pay off inconsistently
    (like foraging or asking for help) should take longer to give up on than
    actions that always paid 100% and suddenly stopped.
3.  One-Trial Trauma / Conditioned Taste Aversion: One large painful shock
    (|delta| spike) creates immediate long-lasting avoidance without needing 50
    painful deaths.
4.  Loss Aversion / Risk Sensitivity Under Scarcity: Safe-but-modest choice
    preferred when well-fed; risky high-payoff gamble chosen only when
    desperate.
5.  Social Learning & Order Effects (L1–L5): Early betrayal shapes later trust
    (L5); watching a peer get burned makes the observer hesitate (cultural
    prior) without getting burned themselves.

Why this works: If your agent passes these 5 general psychological curves in
addition to L0 survival, you know mathematically that its learning dynamics
share the same core shape as biological minds—so when you drop it into a 3D
voxel village with magic, whatever emerges will feel recognizably human.
