# H4: a condensed-matter foundation for MARK1's magic (specification v2, for review)

Draft of 2026-11-28. It replaces the particle-physics specification `docs/magic-eft-spec.md` (H3) as the working foundation, following the expert review of H3 (`references/reply_to_magic_spec.md`), which the owner adopted. H3's corrections are recorded in `docs/magic-science.md` ("H3 REVIEW"). This is a working hypothesis for criticism, not a decision on details.

## 0. What changed, in one paragraph

H3 treated magic as beyond-the-Standard-Model particle physics: a hidden gauge group, carriers, a charge-2 condensate, monopoles and moduli that vary the constants of nature. The review showed three structural problems: varying constants inside bulk matter moves enormous rest energy (the "energy bomb"), the moduli contradicted A2, and a relativistic particle theory bridges badly to a 5 cm, 25 ms dissipative engine. H4 moves the foundation into mesoscopic, non-equilibrium, topological condensed-matter physics: ONE patterned medium filling space, whose smooth modes and topological defects ARE magic's fields, charges, threads and knots; coupling to ordinary matter only through quantities that vanish identically in equilibrium isotropic matter; control of chemistry by polaritonic (cavity) hybridisation, not by changing constants; and an engine layer written directly in the GENERIC form, which conserves energy and produces entropy by construction.

## 1. Axioms (unchanged) and A2 made foundational

The axioms of `docs/magic-science.md` section 1 stand. A2 is restated as a DEFINITION rather than a defended property:

> **(Superseded in precise form by D4; see section 3.)** **A2 (H4 form).** The medium couples to ordinary matter only through observables that vanish IDENTICALLY in isotropic matter at equilibrium: (i) anisotropy, chirality and circulation (traceless or antisymmetric rank-2 tensors such as orientational order $Q_{ij}$, chirality pseudoscalars, current helicity $\mathbf J\cdot(\nabla\times\mathbf J)$, spin vorticity); (ii) broken detailed balance (probability currents and entropy production of driven, dissipative structures). A lump of granite (polycrystalline, isotropic on average, at equilibrium) has zero coupling, exactly; an aligned crystal, an engraved conductor, a brain or a lightning channel does not.

## 2. The medium

> **LORENTZ CHOICE DECIDED 2026-11-29 (D6, docs/magic-science.md):** one top speed c for all massless waves (magic, light, gravity), with equal electromagnetic and magic speeds protected by an exchange symmetry of the two gauge branches at Level 0, broken softly; the global clock's leak is bounded by MARK1's own resolution.

A single multi-component order parameter $\Psi(\mathbf x, t)$ fills space. Its order-parameter space $\mathcal R$ (the manifold of equivalent ordered states) is the main open choice. Candidates, each a real material that physicists understand well:

| Candidate | Order parameter | Why it is a candidate |
|---|---|---|
| superfluid helium-3-A-like | spin-triplet, orbital p-wave, $A_{\alpha i} = \Delta\,\hat d_\alpha(\hat m_i + i\hat n_i)$ | known to produce emergent gauge fields (the orbital vector $\hat l$ texture acts as a vector potential with an emergent "magnetic" field), half-quantum vortices, monopole-like defects and skyrmion textures (Volovik) |
| biaxial nematic | tensor $Q_{ij}$ with two axes | non-abelian line defects whose crossings leave connecting strings (a natural home for knots and braiding memory), rich defect zoo |
| crystal-like medium with a local frame (Cosserat) | a local triad (orientation) plus displacement | dislocations and disclinations map onto gauge fields, dual superconductors, torsion and curvature (Kleinert) |

**Selection rule:** compute the homotopy groups $\pi_0..\pi_3$ of each $\mathcal R$ and keep the candidate whose defects supply what R0 and the decisions need: point defects with a conserved charge (sources, monopoles: $\pi_2$), line defects including $\mathbb Z_2$ half-quantum threads (sharp borders and threads: $\pi_1$), textures with a conserved knot number (the ladder's knots: $\pi_3$), and an emergent long-range gauge field in the ordinary phase.

**What magic's former ingredients become:**

| H3 ingredient | In H4 |
|---|---|
| the magic gauge field $B_\mu$ | the emergent gauge field of the medium's texture (for helium-3-A-like media, from the $\hat l$ texture) |
| magic charge and carriers | TOPOLOGICAL charges of point defects; carriers are defects bound to structures (RQ3's "bound defects" survives); conservation is topological and exact |
| charge-2 condensate, sharp borders, half-quantum threads (E3) | phases of the medium with $\mathbb Z_2$ line defects; borders are phase boundaries |
| monopoles (E2) | point defects (hedgehogs) |
| knots (E4) | topological textures with a conserved knot number (hopfions), stabilised by the medium's own gradient energies or by driving |
| moduli (B2) | smooth amplitude and orientation modes of the medium |

## 3. Coupling to ordinary matter

> **SUPERSEDED by D4 (docs/magic-science.md, 2026-11-29).** Ordinary matter couples through two couplings only: the weak electromagnetic link and a spin-and-shape coupling (electron spin; the traceless part of fabric and strain). Channel 1's chirality term, channel 2's driven coupling and channel 3 are not written as laws; handedness (through CISS and chiral response), the fuel draw (through back-reaction) and the coherence filter (the medium's bandwidth) are consequences to verify. The text below is kept as the reviewed version.

Three channels, each written so that it vanishes in isotropic equilibrium matter:

1. **Anisotropic and chiral coupling** (reversible): terms in the energy coupling the medium's orientation to matter's rank-2 anisotropy and chirality, $E_{\text{c}} = \int g_Q\, Q^{\text{matter}}_{ij}\,\Pi^{\text{medium}}_{ij} + g_\chi\, \chi^{\text{matter}}\,\mathcal C^{\text{medium}} + \ldots$, where $\Pi$ and $\mathcal C$ are the medium's corresponding tensors. Aligned crystals, engraved conductor geometry and oriented biological arrays couple; isotropic matter does not.
2. **Driven coupling** (irreversible): terms in the friction operator coupling the medium to matter's dissipative currents (entropy production, probability currents of driven cycles). Brains, lightning and powered sigils couple; matter at equilibrium does not. The magic taps and steers power already flowing through the driven structure, so A3 holds.
3. **Polaritonic hybridisation** (B2, control of chemistry): inside organised resonant structures (engraved cavities, crystal lattices, coherent neural arrays), the medium's modes hybridise collectively with molecular transitions (the collective coupling grows as $\sqrt N$ with the number of coupled molecules), reshaping reaction barriers and equilibria WITHOUT changing any constant. This is real chemistry today in optical cavities (polaritonic chemistry, Ebbesen and others), with the caveat that some vibrational-strong-coupling results are debated and have had replication problems; the library is asked to establish what is solid. Rest energies are untouched: no energy bomb.

The weak link to ordinary electromagnetism (Q5.1) is one more anisotropic coupling (medium texture to electric current helicity and polarisation), kept small.

## 4. The engine layer: GENERIC on the voxel grid

Every state variable $\mathbf x$ on the 5 cm grid (ordinary fields plus the medium's amplitude and orientation fields, defect densities and filaments, and hybrid-mode occupations) evolves as

$$\frac{d\mathbf x}{dt} = L(\mathbf x)\frac{\delta E}{\delta \mathbf x} + M(\mathbf x)\frac{\delta S}{\delta \mathbf x},\qquad L\,\frac{\delta S}{\delta \mathbf x} = 0,\quad M\,\frac{\delta E}{\delta \mathbf x} = 0,$$

with $L$ antisymmetric (waves, phase, interference, advection) and $M$ symmetric positive semi-definite (dissipation, heat, decoherence). The two degeneracy conditions give $dE/dt = 0$ (A3) and $dS/dt \ge 0$ in every step. Numerics: structure-preserving (metriplectic) integrators. Long-range emergent fields: a quasi-static solve near sources plus ray-marched pulses (the grid cannot carry fast waves explicitly). Defects: tracked as sub-grid filaments and points carrying exact topological charges. Driven patterns: non-reciprocal Ginzburg-Landau terms (Section 7).

## 5. Sources, regions and the planetary field

- **Sources:** strong dissipation creates defect pairs (the energy-exchange portal); pairs annihilate to heat (the leak). The planet's large-scale field is a texture of the medium organised by the core's driven flows (Q1.2's dynamo, re-derived).
- **Regions:** phases of the medium. Ordinary magic is the ordered phase with long-range emergent fields; dead zones are phases where the emergent field is screened or the order is lost; sharp borders come from distinct phases ($\mathbb Z_2$ order needs the right $\mathcal R$); driven phases (non-reciprocal) give travelling and oscillating regions, a candidate for "wild" magic.

## 6. Doorways (E8)

> **DECIDED 2026-11-29 (D5, docs/magic-science.md):** local topological handle surgery on a fixed 3D Level-0 lattice, gated by organisation; mouths born together, one carried away; matter passes; pockets borrow volume; the engine form is paired ports transferring every conserved flux. Rival kept: a 4D bulk bridge. The text below is history.

**CORRECTED 2026-11-28 (library, responses/2026-11-28-mark1-h3-prior-work.md S4):** Maldacena-Milekhin-Popov need GAPLESS modes in a flux-threaded loop; gapped modes give Casimir energy falling as $e^{-mL}$ and hold nothing beyond their correlation length. A 1 m MATTER doorway would need a shell of about $-2.7\times10^{27}$ kg (about 1.4 Jupiter masses), short of ideal Casimir support by about $10^{43}$. What is lawful is a MEDIUM-ONLY GRAFT that passes the medium's waves, not ordinary matter, of size $L^* \sim \sqrt{N\hbar c_{\text{med}}/K}$ (quantum) or $N k_B T/K$ (thermal) with $N$ flux-threaded gapless channels and rim line energy $K$ (a 1 m graft needs about $3\times10^{14}$ quantum or $2.5\times10^{9}$ thermal channels). Built analogues exist (electromagnetic, magnetostatic, graphene and water-wave "wormholes" that route waves without changing spatial topology). The text below is the superseded first version; the owner's decision on matter doorways is pending.


Not general relativity's wormholes held by exotic fields (phantoms are unstable; Galileon and Horndeski theories are excluded by a no-go theorem; the known beyond-Horndeski example has a superluminal mode). Instead: a GRAFTED ADJACENCY DEFECT of the medium, where two rings in space are identified through a thin-shell throat, held open by the negative Casimir energy of the medium's own gapped modes inside the ring (the mechanism of the Maldacena-Milekhin-Popov traversable wormholes), with the exotic stress confined to the doorway's frame. Chronology protection: the global simulation clock foliates the world (a preferred-frame, khronon-like structure), so closed timelike curves cannot form. Mass, energy and momentum are booked across the junction.

## 7. The ladder (QSG) and self-sustaining patterns

Two real mechanisms, both native to H4:
- **topological textures** (hopfions, skyrmions, vortex knots) persist because their charge cannot be undone continuously; they can store information in their topology and, in media with non-abelian defects, in how lines are braided;
- **driven, non-reciprocal patterns**: coupled order parameters out of equilibrium generically show limit cycles, travelling waves, self-healing patterns and sharp boundaries governed by exceptional points (non-reciprocal phase transitions, Fruchart, Hanai, Littlewood and Vitelli). These are the "flames" of the medium: reactive patterns that persist while they feed on a flow.

How high the ladder reaches (RQ5) becomes: how much organised, interacting structure of these two kinds a place can sustain.

## 8. Earlier decisions under H4

| Decision | Under H4 |
|---|---|
| A1-A8, R0 | stand; A2 becomes a definition (Section 1) |
| FQ1, RQ1, RQ2 | stand: the root is the emergent medium; a quantum deeper theory, a classical macro model |
| RQ3 | stands in spirit: charges are defects of the medium, bound or free |
| RQ4 (E2, E3, E4) | becomes "which defects the chosen $\mathcal R$ has"; no longer separate additions |
| H2 (lattice gauge reading by phase), H3 (particle EFT) | superseded as the foundation; H2 remains a toy model of one sector |
| Q1.1 | re-derived: field = emergent gauge field of the texture; carriers = topological defects |
| Q1.2 | re-derived: sources by dissipation; planetary texture organised by driven flows |
| Q2.1 | re-derived and strengthened: brains couple as driven, anisotropic, coherent structures |
| Q2.2, MS2 | re-derived: material classes by anisotropy, chirality, conduction and resonance |
| Q3.1 | consistent: resonance selection is hybridisation with a substance's transitions |
| Q3.3 | consistent: the noise floor is fluctuation-dissipation of the medium |
| Q4.1 | consistent: valve, trigger and demon routes inside GENERIC |
| Q4.2 | open: the emergent wave speed is a property of the medium and need not equal light's |
| Q5.1 | re-derived: channels are the three couplings of Section 3 |
| Q5.2 | consistent: transmutation keeps its real nuclear cost (no varying-constant route) |
| Q5.3, Q5.4 | consistent |
| Q5.5 | re-derived: force at a distance is the medium's stress, with no running power to hold |
| QSG | consistent; Section 7 gives the mechanisms |
| E8 | re-derived: Section 6 |

## 8c. The library's H4 answer (2026-11-28, Library responses/2026-11-28-mark1-h4-foundation.md): what it changes

- **No single real medium does it all.** None gives point charges, Z2 threads, knots AND a long-range emergent gauge field at once, for structural reasons; helium-3-A does it only below its dipole length (about 10 micrometres), and at 5 cm it behaves as an O(3) medium with no point charges.
- **Recommended: ONE medium with THREE SECTORS.**
  - (a) THE GAUGE SECTOR: an O(2) lattice gauge theory ("Alice electrodynamics"): each link carries a U(1) angle plus a Z2 sign. It gives the long-range field (a photon of free, designed speed), charges, and threads; a direct extension of the lab's u1rt.py. Its price: charge is defined only up to sign (carrying a charge around an Alice thread flips it; "Cheshire charge" can sit non-locally on a thread loop). The alternative is charge-2 Higgs threads with confined monopoles (continuity with RQ4). Choose one.
  - (b) A CHIRAL ORIENTATIONAL SECTOR for knots: needs a Lifshitz (chiral) term and a pitch, as in cholesteric liquid crystals where 3D knots are stable.
  - (c) CRYSTAL-LIKE DENSITY FIELDS for hardening: the dislocation (Nye) tensor and density with Taylor and Kocks-Mecking laws (places that harden with use).
- **A field that reaches 5 cm must be a DESIGNED lattice gauge field**; no natural emergent field reaches the engine's scale.
- **Polaritonic control of chemistry is about zero** for thermal equilibria and rates (contested, a factor 0.2-5 at most) and about +/-10% for photochemistry. Delete the sqrt(N) barrier claim; channel 3 is not an A2 coupling. Large chemistry control needs ORIENTED LOCAL ELECTRIC FIELDS, as in enzymes (about -144 MV/cm lowers a barrier by 7.3 kcal/mol, about 10^5 times faster), itself an anisotropic coupling.
- **A2 restated in terms of LINEAR SOURCES**, with second-order bulk and noise terms written explicitly. Chirality does NOT vanish in homochiral matter (living tissue is homochiral, so life couples by chirality), and real granite is never exactly isotropic.
- **Driven couplings** are cross-blocks to an explicit FUEL coordinate's affinity (C proportional to the chemical-potential difference), bounded by sqrt(lambda gamma). Mirror effect: magic changes a structure's fuel draw (casting draws on metabolism or a battery).
- **Numerics:** an M/2-L-M/2 split with discrete-gradient and 4-bracket steps; explicit steps are stable only below 1.15 m/s.
- **Knots** are barrier-protected (permanent at micron scale); a Q8 braid (biaxial-nematic line defects) holds about 4.5 bits; the defect tracker needs pi1 colourings.
- Correction to the library's 2026-11-24 answer: a 3D fracton-elasticity duality exists (Pai-Pretko).

## 8b. Corrections from the library (2026-11-28)

- A medium gives MODULI for free, but a GAUGE FIELD only by structure: a Fermi point (as in helium-3-A) or a Gauss-law constraint (as in spin ice). Once a gauge field emerges, its coupling and speed are themselves moduli (helium-3-A: $\gamma^{-2} = \ln(\Delta_0^2/T^2)/12\pi^2$; Wen: $c_a \sim l_0\sqrt{J g_1}$), so the field's kinetic term carries a function of the order parameter: magic's strength and speed vary with the medium's local state.
- LORENTZ: a preferred frame leaks percent-level speed differences into ordinary physics through loops (Collins and others) unless magic waves move at exactly light's speed in vacuum, or no ordinary particle carries both charges (owner decision pending).
- The energy bomb is confirmed independently: changing alpha by 1% costs about $1.1$-$3.9\times10^{12}$ J per kg, whatever the mechanism.
- Vacuum energy is not a local dial (Volovik): local perturbations do not change the gravitating vacuum energy.
- The review's statement that beyond-Horndeski wormholes are "fine-tuned and superluminal" is HALF right (library, re-checked while carding arXiv:2212.05969): "fine-tuned" is unsupported (Franciolini and others find none is needed; the 2018 claim was withdrawn); "superluminal" stands for the 2022 example (at least one even-parity angular speed is superluminal, and tachyonic instabilities are left unconstrained).

## 9. Open questions for the reviewer

1. Which order-parameter space $\mathcal R$ (Section 2), by homotopy: does any single real-material-like $\mathcal R$ give point charges, $\mathbb Z_2$ threads, knots AND a long-range emergent gauge field in the ordinary phase?
2. Is a long-range emergent gauge field natural at the engine's scale in the chosen medium, and with what wave speed?
3. Polaritonic B2: what magnitude of rate and equilibrium change is physically credible, given the replication debate?
4. How to write the driven (broken-detailed-balance) coupling inside GENERIC without violating the degeneracy conditions.
5. The doorway: is a grafted adjacency defect held by Casimir energy of gapped medium modes consistent, and at what sizes?
6. The quantum deeper theory: which quantum medium (string-net, helium-3-like) has this classical limit?
7. Anything inconsistent we have missed.
