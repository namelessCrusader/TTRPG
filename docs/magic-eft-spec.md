# H3: effective field theory specification for MARK1's magic (draft for expert review)

Draft of 2026-11-28. Status: a working hypothesis to be criticised, not a decision. REVIEWED 2026-11-28 by an expert physicist (summary and corrections in docs/magic-science.md, "H3 REVIEW"): carriers are required, several normalisations and dimensions are wrong, operators are missing, the moduli as written contradict A2, and the reviewer proposes moving the foundation to mesoscopic non-equilibrium topological condensed matter (H4, owner decision pending). Do not use this version as is. Natural units ($\hbar = c = 1$) unless stated; metric signature $(+,-,-,-)$.

## 0. What this is and what we ask of the reviewer

MARK1 is a simulated world (a solo role-playing game) whose physics is a classical continuum engine with conserved energy, mass and momentum. Its magic is being designed as an extension of physics, not as game rules. The design record is `docs/magic-science.md` (decisions, axioms, a case bank of about 140 test cases) and `docs/magic-records.yaml` (each decision with its dependencies). Two write-ups exist: `docs/magic-science-tex/magic-science-formal.tex` and its plain companion.

The owner's latest decisions this specification must encode:
- **Root (FQ1):** magic's field EMERGES from a hidden medium filling space (RQ1), with a quantum deeper theory and a classical macro model (RQ2).
- **H3:** that medium's low-energy effective theory has a GAUGE sector (a new force with charges: "B1") and a MODULI sector (fields that locally set parameters of existing physics: "B2"), with every interaction allowed by the chosen symmetries and coefficients that are, in the end, outputs of the medium ("B3").
- **Objective:** the largest consistent set of magical phenomena from the smallest set of independent laws (`docs/magic-gap-analysis.md`). Magic is "engineered access to the extreme corners physics specifies".

**We ask the reviewer:** (1) is the field content and symmetry choice sound; (2) is the operator list complete to the stated dimension (Section 4), and are the signs, normalisations and counting right; (3) are the derived consequences (Section 6) right; (4) which everyday-physics constraints (Section 7) kill or force what; (5) the open questions in Section 9, especially the moduli and A2 problem and the doorway (null-energy-condition) sector.

## 1. Axioms the theory must respect (from `docs/magic-science.md` section 1)

- **A1** a patterned structure can move energy and momentum at a distance through a finite, conserved field; the pattern steers, it does not create energy.
- **A2 arrangement, not bulk:** the field couples through ORGANISED structures (brains, engraved conductors, aligned crystals), never as a bulk force on ordinary matter that everyday experience would notice.
- **A3** every joule booked: energy and momentum conserved including the new sector.
- **A6** only lawful end states; magic changes which lawful change happens and how fast (catalyst principle).
- **A8 zero-magic limit:** with the new couplings switched off, the engine's ordinary physics exactly.
- **R0** target list (`docs/magic-science.md` section 10): a conserved charge appearing only in pairs; a long-range field in ordinary regions; fast travelling waves with phase; neutral bulk matter silent; material classes; a small set of portals; sources and a planetary-scale structure; fluctuation-dissipation; static field stress as force; distinct regions WITH BORDERS (T10); the zero-magic limit; conservation; lawful end states; a runnable effective layer on 5 cm, 25 ms voxels; classical-looking macro effects.

## 2. Field content

Existing sector (at the engine's energies): the photon $A_\mu$ ($F_{\mu\nu}$), electrons and nuclei (effectively the low-energy Standard Model with the Higgs integrated out except through masses), gravity $g_{\mu\nu}$. We write $H$ for the Higgs doublet where a Higgs-portal operator is meant.

New sector (H3):

| Field | Type | Charges | Role | Decision |
|---|---|---|---|---|
| $B_\mu$, $M_{\mu\nu} = \partial_\mu B_\nu - \partial_\nu B_\mu$ | U(1)$_M$ gauge field | - | the magic field: force, waves with phase, sensing | E1, Q1.1 |
| $\chi$ | charged matter (fermion or scalar; open) | $q_M = 1$ | CARRIERS: bound in matter, aligned in organised structures; free pairs created by dissipation | E1, RQ3 |
| $\Phi$ | complex scalar | $q_M = 2$ | PAIR CONDENSATE: Higgs (screened) phase below a condition-dependent scale | E3, RQ4 |
| monopoles | solitons or point particles with magnetic U(1)$_M$ charge | $g_m = 2\pi n / g_M$ (Dirac) | strings (dual-superconductor confinement), oblique regions, Witten effect | E2, RQ4 |
| $\sigma_a$ | real scalar(s), the MODULI | - | local control of existing physics' parameters | B2, H3 |
| (option) SU(2)$_M$ with adjoint $\Sigma$ | non-abelian embedding, broken to U(1)$_M$ by $\langle \Sigma \rangle$ | - | gives 't Hooft-Polyakov monopoles (E2) and knot-like solitons (E4) from ONE choice | E2, E4 |

Remarks:
- What $\chi$ IS physically is open (owner's question "what is the charge a carrier carries"). Options for the reviewer: (i) a new particle species, present at low density and bound in some materials; (ii) existing particles carry a small U(1)$_M$ charge, with signs cancelling in neutral matter (note: among existing conserved charges only electric charge cancels in all neutral matter; $B-L$ does not, since it counts neutrons); (iii) $\chi$ are defects of the medium bound to structures (the B3 picture); (iv) no independent $\chi$ at low energy: carriers are ordinary electric charges, and the magic field couples to them only through kinetic mixing (a pure dark-photon picture, in which organised electrical activity, such as neurons, currents and lightning, is what couples).
- If the SU(2)$_M$ option is taken, E2 and E4 are not separate additions: monopoles and knotted solitons follow from the symmetry-breaking pattern.

## 3. Symmetries (choices, each a dial)

1. **Gauge:** SM $\times$ U(1)$_M$ (or SM $\times$ SU(2)$_M \to$ SM $\times$ U(1)$_M$).
2. **Lorentz invariance** of the low-energy theory. Exception under discussion: doorways (E8) need chronology protection; MARK1 enforces it with a global simulation clock. Whether to model this as an explicit preferred frame in the doorway sector is open (Section 9).
3. **Magic charge conjugation $C_M$** ($B_\mu \to -B_\mu$, $\chi \to \chi^c$, $\Phi \to \Phi^*$): if imposed, it FORBIDS kinetic mixing $F_{\mu\nu}M^{\mu\nu}$ and the mixed theta term. Mixing then vanishes and the zero-magic limit is a symmetry. If not imposed, mixing is generically present (about $10^{-2}\,g_M$ when particles carry both charges). The owner's Q5.1 wants a weak electromagnetic link, so the default is $C_M$ NOT imposed, with mixing small.
4. **CP$_M$:** forbids $\theta_M M\tilde M$. RQ4 WANTS the Witten effect, so $\theta_M$ is kept (it is physical only with monopoles).
5. **Shift symmetry for the moduli** ($\sigma \to \sigma + c$, approximate): restricts moduli to derivative and topological (axion-like) couplings, which do not produce static forces between unpolarised bulk bodies. This is our main candidate mechanism for A2 in the moduli sector (Section 7).

## 4. Operators, by dimension

$\Lambda_M$ is the magic sector's cutoff; $f_\sigma$ the moduli decay constant. Coefficients are dimensionless and $O(1)$ unless a symmetry protects them (Section 5).

**Dimension $\le 4$**

| # | Operator | Meaning |
|---|---|---|
| O1 | $-\tfrac14 M_{\mu\nu}M^{\mu\nu}$ | magic field dynamics: waves, Coulomb law |
| O2 | $\bar\chi(i\gamma^\mu D_\mu - m_\chi)\chi$ or $\lvert D\chi\rvert^2 - m_\chi^2\lvert\chi\rvert^2$, $D = \partial - i g_M q_M B$ | carriers and their coupling |
| O3 | $\lvert D\Phi\rvert^2 - V(\Phi)$, $V = -\mu^2(T,\ldots)\lvert\Phi\rvert^2 + \lambda\lvert\Phi\rvert^4$, $q_M = 2$ | pair condensate; $\mu^2$ changes sign below a pairing scale set by local conditions (Ginzburg-Landau form) |
| O4 | $\tfrac{\epsilon}{2} F_{\mu\nu}M^{\mu\nu}$ | kinetic mixing (absent under $C_M$) |
| O5 | $\tfrac{\theta_M g_M^2}{32\pi^2} M_{\mu\nu}\tilde M^{\mu\nu}$ | magic theta term: Witten effect with monopoles |
| O6 | $\kappa_\Phi \lvert H\rvert^2 \lvert\Phi\rvert^2$ (and $\kappa_\chi \lvert H\rvert^2\lvert\chi\rvert^2$ for scalar $\chi$) | Higgs portal: the condensate shifts masses (the "binding" portal) |
| O7 | $\tfrac12 (\partial\sigma)^2 - V(\sigma)$ | moduli dynamics |
| O8 | $\mu_\sigma \sigma \lvert H\rvert^2$ | moduli Higgs portal (dimension 3; breaks the shift symmetry; strongly constrained, see Section 7) |
| O9 | $\tfrac{\epsilon_\theta}{2} F_{\mu\nu}\tilde M^{\mu\nu}$ | mixed theta term (total derivative for abelian fields without monopoles; physical with them; absent under CP$_M$ or $C_M$) |

**Dimension 5** (suppressed by $1/f_\sigma$ or $1/\Lambda_M$)

| # | Operator | Meaning (B2: control of existing physics) |
|---|---|---|
| O10 | $\tfrac{c_F \sigma}{4 f_\sigma} F_{\mu\nu}F^{\mu\nu}$ | local fine-structure constant: chemistry, refraction (varying-alpha) |
| O11 | $\tfrac{c_G \sigma}{f_\sigma} G^a_{\mu\nu}G^{a\mu\nu}$ | local strong-coupling scale: nuclear masses and binding (relevant to transmutation, Q5.2) |
| O12 | $\tfrac{c_e \sigma}{f_\sigma} m_e \bar e e$ | local electron mass: atomic and chemical energies |
| O13 | $\tfrac{c_{\tilde F} \sigma}{4 f_\sigma} F_{\mu\nu}\tilde F^{\mu\nu}$ | shift-symmetric (axion-like) coupling: acts only where $\mathbf E \cdot \mathbf B \ne 0$; light-modulus conversion in fields |
| O14 | $\tfrac{c_M \sigma}{4 f_\sigma} M_{\mu\nu}M^{\mu\nu}$ | local magic coupling: places where magic is stronger or weaker |
| O15 | $\tfrac{c_\Phi \sigma}{f_\sigma}\lvert\Phi\rvert^2 \Lambda_M$ | moduli control the pairing scale: the medium's phase can be pushed |
| O16 | $\tfrac{d_\chi}{\Lambda_M}\bar\chi\sigma^{\mu\nu}\chi F_{\mu\nu}$ | electromagnetic dipole of carriers (if fermionic) |

**Dimension 6** (suppressed by $1/\Lambda_M^2$), a representative set, not yet complete:

| # | Operator | Meaning |
|---|---|---|
| O17 | $\lvert H\rvert^2 M_{\mu\nu}M^{\mu\nu}$ | Higgs-magic coupling |
| O18 | $F_{\mu\nu}F^{\mu\nu} M_{\rho\sigma}M^{\rho\sigma}$, $(F\tilde F)(M\tilde M)$ (dimension 8) | light by magic: the magic field changes how light propagates (magic lensing) |
| O19 | $R\, M_{\mu\nu}M^{\mu\nu}$, $R\,\sigma^2$ | non-minimal couplings to curvature |
| O20 | $(\bar\chi\gamma^\mu\chi)(\bar e\gamma_\mu e)$ | short-range contact between carriers and electrons |

**The doorway sector (E8), not yet written as operators.** A traversable wormhole needs the null energy condition violated at its throat. Known effective-theory routes: phantom fields (wrong-sign kinetic term; ghost instability), Galileon and beyond-Horndeski theories (NEC violation without ghosts in some backgrounds; there are no-go results for static wormhole support, with reported loopholes), and quantum effects bounded by Ford-Roman quantum inequalities. Candidate for H3: a moduli sector with higher-derivative (Galileon-like) terms that organised structures can drive into an NEC-violating configuration. For the reviewer (Section 9).

**Completeness.** The list above is by hand. The next step is a machine enumeration (Hilbert-series methods; tools such as Sym2Int or BasisGen) of every operator up to dimension 6 for the field content of Section 2 and the symmetry choices of Section 3, to be compared with this list.

## 5. Constants

| Constant | What it sets | Expectation | Set by |
|---|---|---|---|
| $g_M$ | magic coupling | free; the world's magic strength | medium (B3); design dial |
| $\Lambda_M$ | cutoff of the magic sector | above engine energies | medium |
| $m_\chi$ | carrier mass | open (light enough to bind in matter) | medium |
| $\epsilon$ | mixing with electromagnetism | small; 0 under $C_M$ | symmetry choice; loops of particles with both charges |
| $\theta_M$ | Witten effect | $[0, 2\pi)$ | choice |
| $\mu^2(T,\ldots)$, $\lambda$ | pairing transition and condensate | sign change at the pairing scale | medium; local conditions |
| $\kappa_\Phi, \kappa_\chi$ | Higgs portal | small | medium |
| $f_\sigma$; $c_F, c_G, c_e, c_{\tilde F}, c_M, c_\Phi$ | moduli couplings | heavily constrained (Section 7); shift symmetry sets $c_F = c_G = c_e = 0$ at leading order | symmetry choice; medium |
| $V(\sigma)$, $m_\sigma$ | moduli stiffness | large enough that bulk matter cannot move $\sigma$ | medium |
| $\mu_\sigma$ | moduli Higgs portal | tiny or zero | symmetry |
| the doorway-sector parameters | NEC violation | open | open |

The engine needs the classical limit of the theory: $B_\mu$ solved quasi-statically near sources plus ray-marched pulses (the 5 cm, 25 ms grid cannot carry light-like waves explicitly); $\Phi$ as a Ginzburg-Landau order-parameter field; $\sigma$ as slow scalar fields; carriers as densities and alignments in materials.

## 6. Derived interactions (what each part does in the world)

| From | Consequence in the world | Decision or case |
|---|---|---|
| O1 + O2 | Coulomb-like force between carriers; waves with phase (interference, counterspells, resonance); induced polarisation gives each material an index and an absorption (material classes) | E1, Q1.1, MS2, Q2.2 |
| O2 with organised carriers | only aligned or coherently moving carriers radiate or feel net effects (coherent $N$ against incoherent $\sqrt N$): A2 for the gauge sector | A2, Q2.1, Q2.2 |
| O4 | carriers acquire a millicharge of order $\epsilon g_M$ (massless case): magic currents make tiny electromagnetic fields (sparks, nerve currents, twitching compasses); strong electromagnetic events (lightning) drive the magic field | Q5.1, C29, C109, C110 |
| O3 below the pairing scale | Meissner screening of the magic field (dead zones); flux tubes carrying HALF the charge-1 flux quantum; Aharonov-Bohm phase $\pi$ for a charge-1 probe around a tube (sensing at a distance); $Z_2$ topological order; sharp borders (R0 T10); pinning of tubes by structures (engravings as pinning landscapes) | E3, RQ4, QSG |
| monopoles (+ O5) | condensed monopoles confine charge into strings (dual superconductor); mixed condensates give oblique phases; Witten effect: monopoles carry magic electric charge $-\theta_M g_M n/2\pi$ | E2, RQ4 |
| O6, O17 | the condensate and the magic field shift particle masses and energy levels slightly: the "binding" portal (chemistry shifts, triggers) | Q5.1 |
| energy exchange | strong fields and hot, dissipative regions create carrier pairs (thermal and Schwinger-like production); recombination releases heat: sources and the leak to heat | Q1.2, RQ3 |
| O10-O16 (B2) | organised structures that drive $\sigma$ locally change existing physics: barrier heights and reaction rates (catalysis), the local strength of electromagnetism (chemistry, light), nuclear binding (transmutation pathways), the local magic coupling (strong and weak places), the pairing scale (pushing a region's phase) | B2, Q4.1, Q5.2 |
| nonlinear terms ($\lambda\lvert\Phi\rvert^4$, compact U(1) or SU(2)$_M$ monopoles, vortices, knotted solitons) and driven dissipative structures | self-sustaining patterns: imprints, reactive patterns, and networks of them up the ladder | QSG, E-ladder, RQ5 |
| doorway sector | traversable wormholes from shaped NEC-violating configurations; chronology protection by the global clock | E8, Q10 |
| gravity | all new energy gravitates; non-minimal couplings (O19) | A3 |

## 7. Everyday-physics checks (constraints)

An important framing for the reviewer: MARK1's world must LOOK ORDINARY to its inhabitants at everyday scales (chemistry works, the sun shines, the planet is stable, bulk matter shows no new force), but it does NOT have to pass modern precision experiments. In-world science discovering magic is wanted (case C30: a natural philosopher finds a ley line with a thermometer). So we split the constraints:

**Mandatory (everyday):**
- chemistry and biology unchanged in ordinary places: $\sigma$ must not drift in bulk matter; O10-O12 must be negligible unless driven;
- stellar and planetary stability (the sun, the planet's heat budget) with the new sector present, including carrier production in stars (energy loss);
- no bulk fifth force noticeable by people: equivalence-principle violation and composition-dependent forces at everyday sizes must be below human perception, not below laboratory bounds;
- magic radiation and the dynamo source must not cook or chill the world (energy budget).

**Optional (precision; violations become discoverable in-world science):** torsion-balance and satellite equivalence-principle tests (MICROSCOPE: violation below about $10^{-15}$), atomic-clock limits on varying alpha (about $10^{-18}$ per year), the Oklo natural reactor, stellar-cooling bounds on light hidden particles and millicharges, precision QED.

**A2 in the moduli sector (the main open problem).** Generic moduli couple to all mass and energy and would act on bulk matter. Candidate mechanisms: (i) shift symmetry, which leaves only derivative and axion-like couplings (O13), so static unpolarised matter does not source or feel $\sigma$ at leading order; (ii) heavy moduli ($m_\sigma$ large), so only strong, coherent driving moves them, over short ranges; (iii) moduli sourced through the gauge sector (for example through $M_{\mu\nu}M^{\mu\nu}$ in O14) rather than through mass, so only organised magic currents move them. Screening mechanisms (chameleon and similar) hide forces by bulk density, which A2 rejects as the primary mechanism.

## 8. What the medium (B3) must supply

Every constant in Section 5. The working model of the medium is H2 (`docs/magic-science.md` section 9): a compact U(1) lattice gauge theory with charged matter, read by phase, with corrections from the library and the lab (classical confinement is impossible, R2.1; charge-1 matter merges confined and screened phases). H3 adds the requirement that the medium also yields moduli. Precedent to examine: emergent gauge fields AND order-parameter textures in superfluid helium-3 (Volovik), string-net condensation (Wen), analogue gravity. The magic lab's toy simulations (`lab/magicL`) are where these coefficients are to be computed rather than chosen.

## 9. Open questions for the reviewer

1. Is SM $\times$ U(1)$_M$ (with the SU(2)$_M \to$ U(1)$_M$ option) the right gauge structure, and does the option correctly give E2 and E4 together?
2. What should $\chi$ be (Section 2, options i-iv)? Option (iv), a pure dark photon coupled through ordinary charges, would make organised electrical activity the coupling, which suits brains, engravings and lightning.
3. Is the operator list complete to dimension 6 for this content and symmetry? (We plan a machine enumeration.)
4. The moduli and A2: which mechanism (Section 7) works, and at what cost in tuning?
5. The doorway sector: is there a stable, ghost-free NEC-violating sector that organised structures could drive, and how should chronology protection enter (a preferred frame)?
6. With $C_M$ not imposed, how large does mixing come out from particles carrying both charges, and is that compatible with "neutral matter silent"?
7. The quantum deeper theory: does a string-net or helium-3-like medium plausibly produce BOTH this gauge sector and these moduli?
8. Anything that makes the theory inconsistent (anomalies, instabilities, causality problems) that we have missed.

References for the reviewer are in the MARK1 library answers cited in `docs/magic-science.md` (frameworks, emergent media, minimal extensions), and a prior-work request for H3 is open (Library `requests/2026-11-28-mark1-h3-prior-work.md`).
