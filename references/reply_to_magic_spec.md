Using Effective Field Theory (EFT) as your specification layer is exactly what
theoretical physicists do when parameterizing unknown physics without knowing
the ultimate ultraviolet (UV) theory. By specifying the field content,
symmetries, and operator dimensions up front, you automatically buy:

  - Strict conservation laws (energy, momentum, and charge via Noether's
    theorem—solving A1 and A3 by construction),
  - Controlled decoupling (A8 as couplings go to zero, and clear scaling of
    suppressed effects),
  - Clean separation between microphysics (B3) and macro phenomenology
    (Section 6), so you can tune or simulate the medium later without rewriting
    the world's macroscopic laws.

Where this draft needs the most attention is in three places: (1) resolving a
genuine contradiction in how the moduli obey A2 while still doing B2 magic, (2)
fixing a few EFT normalization/dimension/decoupling traps in the gauge and
operator tables, and (3) deciding how the relativistic EFT bridges down to a 5
cm, 25 ms classical continuum engine.

Below is a technical review organized around the five review items in Section 0
and the open questions in Section 9.

1. Field Content, Symmetries, and the \chi Question (Q1, Q2, Q6, Q7, Q8)

  - The q_\Phi = 2, q_\chi = 1 split is very smart. As you noted in Section 8,
    the Fradkin–Shenker theorem says a charge-1 Higgs field smoothly connects
    confined and screened phases with no sharp phase boundary. Giving the
    condensate \Phi charge q_M = 2 while carriers \chi have q_M = 1 leaves an
    unbroken \mathbb{Z}_2 gauge symmetry in the condensed phase—giving you
    genuine sharp borders (R0 T10), half-flux vortices, and topological \pi
    Aharonov–Bohm phases.
  - Caveat on SU(2)_M \to U(1)_M and E4 (knotted solitons): Embedding U(1)_M in
    SU(2)_M with an adjoint \Sigma cleanly gives finite-mass 't Hooft–Polyakov
    monopoles (E2). However, while
    \pi_3(\text{SU}(2)/\text{U}(1)) = \pi_3(S^2) = \mathbb{Z} gives the topology
    for Hopfion/knot solitons (E4), Derrick's theorem forbids stable static 3D
    solitons in a standard two-derivative Yang–Mills–Higgs theory. To stabilize
    E4 knots you need either:
    1.  Higher-derivative Skyrme/Faddeev terms (dimension 6–8),
    2.  Dynamical stabilization (twisting/angular momentum/magnetic helicity),
        or
    3.  Monopole-vortex "necklaces" in the \Phi-condensed phase: a minimal
        U(1)_M monopole carries 2\pi/g_M magnetic flux, whereas a \Phi (q_M=2)
        vortex carries \pi/g_M, so each monopole naturally acts as a junction
        joining two half-flux tubes—forming closed or knotted string networks.
  - Anomaly check (Q8): With vector-like (Dirac) or scalar \chi neutral under
    the Standard Model (SM), SM \times U(1)_M is completely anomaly-free. Watch
    out if you take the SU(2)_M option with fermionic \chi in the fundamental
    representation: keep \chi Dirac (vector-like) or use an even number of Weyl
    doublets to avoid the Witten \mathbb{Z}_2 global SU(2) anomaly.
  - Which \chi option (Q2) — and a crucial catch with Option (iv):
      - Option (iv) (pure dark photon, no \chi) fails in unscreened space. For a
        massless dark photon (\Phi = 0), the kinetic mixing
        \frac{\epsilon}{2} F_{\mu\nu} M^{\mu\nu} can be removed completely by
        the field redefinition B_\mu = B'_\mu + \epsilon A_\mu. If nothing else
        couples to B_\mu, then B'_\mu decouples 100% from ordinary electric
        currents. Neurons, currents, and lightning would neither source nor feel
        B'_\mu in ordinary regions; kinetic mixing would only activate inside
        \Phi \neq 0 regions (where B_\mu is massive) or via dimension-8
        operators like F^2 M^2. So you do need \chi (Options i or iii).
      - Option (ii) (SM particles carry tiny q_M) collapses back into kinetic
        mixing. Above the electroweak scale, electric charge
        Q_{\text{EM}} = T_3 + Y is not a UV gauge symmetry; only hypercharge Y
        is, and Y does not cancel in neutrons (Y(n) = +1/2 in Q = T_3 + Y),
        which would give bulk neutral matter a net magic charge and violate A2.
        Below the EW scale, coupling B_\mu proportionally to Q_{\text{EM}} is
        physically redundant with kinetic mixing.
      - Consequence for Section 6 (Q6): With \chi present and C_M broken,
        diagonalizing B'_\mu = B_\mu - \epsilon A_\mu gives \chi an EM
        millicharge \epsilon g_M while J_{\text{EM}}^\mu couples only to A_\mu.
        That means magic currents do directly radiate EM waves (sparks,
        compasses), but lightning does not directly radiate B'_\mu—instead,
        lightning's A_\mu field accelerates local bound/free \chi carriers,
        which then radiate B'_\mu. (If \chi comes from loops of heavy
        bifundamental UV states,
        \epsilon \sim \frac{e g_M}{16\pi^2} \ln(\Lambda_{\text{UV}}/M) \sim 10^{-3} g_M–10^{-2} g_M,
        which leaves neutral matter silent since neutral atoms have no net \chi
        alignment unless organized.)
  - Can one medium yield both gauge and moduli sectors (Q7)? Yes. Superfluid
    ^3He-A (Volovik) famously produces emergent gauge fields, Weyl
    quasiparticles, monopoles/boojums, and local order-parameter textures that
    act as moduli (even varying the effective couplings and metric). The main
    caveat is that condensed-matter emergence does not automatically enforce
    c_M = c_{\text{EM}} unless the deeper medium is itself relativistic (or
    shares the same emergent metric).

2. Operators, Normalizations, and Counting (Section 4)

The signs and kinetic normalizations of O1 and O4 are right for (+,-,-,-), and
overall the list captures the right physics. Before running Sym2Int/BasisGen,
note these concrete corrections and missing operators:

Normalization & Dimension Fixes

1.  Factor of 2 in O5 (Witten effect): With the standard dual
    \tilde{M}^{\mu\nu} = \frac{1}{2}\epsilon^{\mu\nu\rho\sigma} M_{\rho\sigma}
    (\epsilon^{0123}=+1), M\tilde{M} = -4\,\mathbf{E}_M\cdot\mathbf{B}_M. Then
    \frac{\theta_M g_M^2}{32\pi^2} M\tilde{M} shifts
    \mathbf{D}_M = \mathbf{E}_M - \frac{\theta_M g_M^2}{8\pi^2}\mathbf{B}_M.
    Integrating over a Dirac monopole with g_m = 2\pi n / g_M gives
    q_{\text{mon}} = \pm\frac{\theta_M g_M n}{4\pi}, which is half of the
    -\frac{\theta_M g_M n}{2\pi} quoted in Section 6.
      - For pure U(1)_M with g_m = 2\pi n / g_M, the 2\pi-periodic coefficient
        is \frac{\theta_M g_M^2}{16\pi^2} M_{\mu\nu}\tilde{M}^{\mu\nu} (or
        \frac{\theta_M g_M^2}{32\pi^2}\epsilon^{\mu\nu\rho\sigma}M_{\mu\nu}M_{\rho\sigma}
        without the 1/2 in \tilde{M}).
      - In the SU(2)_M embedding, if q_M=1 is a doublet then
        e_{\text{min}} = g_{\text{SU(2)}}/2 and g_m = 4\pi/g_{\text{SU(2)}},
        which restores the factor of 2—just keep g_M vs. g_{\text{SU(2)}}
        consistent between Sections 2, 4, and 6.
2.  O9 (\frac{\epsilon_\theta}{2} F\tilde{M}): Note what this does physically if
    monopoles exist—it induces a mixed Witten effect, giving magic monopoles an
    ordinary electric millicharge \propto \epsilon_\theta e (which you may or
    may not want for A2!).
3.  O15 (\frac{c_\Phi \sigma}{f_\sigma}|\Phi|^2 \Lambda_M): As a field monomial,
    \sigma|\Phi|^2 is dimension 3, not dimension 5 (inserting
    \Lambda_M / f_\sigma just parameterizes a dimensionful coefficient).
4.  O12 (\frac{c_e \sigma}{f_\sigma} m_e \bar{e}e): Dimension 4 below the EW
    scale, dimension 5 in SMEFT (\frac{\sigma}{f_\sigma} \bar{L} H e_R).
5.  O18 (F^2 M^2, (F\tilde{F})(M\tilde{M})): Both are dimension 8
    (\sim 1/\Lambda_M^4), not dimension 6. Magic lensing at dimension 6 instead
    comes from |\Phi|^2 F^2/\Lambda_M^2 or \sigma^2 F^2 / f_\sigma^2.
6.  O19 (R M^2, R\sigma^2): R M^2 is dimension 6, whereas R\sigma^2 is
    dimension 4 (and R\sigma is dimension 3).

Important Missing Operators up to Dimension 6

  - Dimension 3 & 4 (Carrier–Condensate pairing!): Because q_\Phi = 2 q_\chi,
    gauge invariance allows direct conversion between pairs and carriers:
      - If \chi is a scalar: \mu_{\chi\Phi}\,\Phi^* \chi^2 + \text{h.c.}
        (dim 3), plus \lambda_\chi |\chi|^4 and
        \lambda_{\chi\Phi} |\chi|^2 |\Phi|^2 (dim 4).
      - If \chi is a fermion:
        y_{\chi\Phi}\,\Phi^* \overline{\chi^c}\chi + \text{h.c.} (and the
        \gamma_5 version, dim 4). When \Phi condenses, this splits a Dirac
        carrier into two Majorana states and mediates
        \Phi \leftrightarrow \chi\chi.
      - Also, if shift symmetry is broken (as in O8), you must include
        \sigma |\Phi|^2, \sigma^2 |\Phi|^2, \sigma^2 |H|^2, \sigma|\chi|^2 (or
        \sigma\bar\chi\chi), \sigma^2|\chi|^2, and \sigma^3, \sigma^4.
  - Dimension 5:
      - Magic dipole of carriers:
        \frac{d_{\chi M}}{\Lambda_M}\bar\chi \sigma^{\mu\nu}\chi M_{\mu\nu} (and
        CP-odd \gamma_5 dipoles if CP_M is broken).
      - Modulus-modulated kinetic mixing:
        \frac{c_{\epsilon\sigma}}{f_\sigma}\sigma F_{\mu\nu} M^{\mu\nu} and
        \sigma F_{\mu\nu}\tilde{M}^{\mu\nu}—very natural for "thin places" where
        EM and magic interconvert locally.
      - Derivative axial couplings of \sigma:
        \frac{\partial_\mu\sigma}{f_\sigma}(\bar{e}\gamma^\mu\gamma_5 e),
        \frac{\partial_\mu\sigma}{f_\sigma}(\bar{\chi}\gamma^\mu\gamma_5 \chi),
        \frac{\partial_\mu\sigma}{f_\sigma}(\bar{q}\gamma^\mu\gamma_5 q). These
        are shift-symmetric and couple only to spin density, vanishing for
        unpolarized bulk matter.
      - Light-quark mass modulation: \frac{c_q \sigma}{f_\sigma} m_q \bar{q}q
        alongside O11/O12 (needed for nuclear/pion-mass shifts).
  - Dimension 6:
      - |\Phi|^2 F^2, |\Phi|^2 G^2, |\Phi|^2 M^2, \sigma^2 F^2, \sigma^2 G^2,
        \sigma^2 M^2, (\partial\sigma)^2 |\Phi|^2, (\partial\sigma)^2 |H|^2,
        (\bar\chi\gamma^\mu\chi)^2, and
        \Phi^\dagger \overleftrightarrow{D}_\mu \Phi\,\bar{e}\gamma^\mu e. (Note
        that M_{\mu\nu}M^{\nu\rho}M_\rho{}^\mu \equiv 0 identically for an
        abelian field strength.)

3. The Moduli & A2 Problem (Section 7, Q4)

Right now there is an internal contradiction between Sections 3/5 and
Sections 4/6:

  - Section 5 says "shift symmetry sets c_F = c_G = c_e = 0 at leading order."
  - Yet B2 magic (Section 6) relies directly on O10 (c_F), O11 (c_G), O12 (c_e),
    O14 (c_M), and O15 (c_\Phi)—every single one of which breaks shift symmetry.

Why this matters: if c_F, c_G, c_e \neq 0 linearly in \sigma, then ordinary bulk
matter acts as a linear source for \sigma. A planet or iron ingot has enormous
energy density in G_{\mu\nu}^2 (nucleon mass is almost entirely the QCD trace
anomaly) and F_{\mu\nu}^2 (nuclear Coulomb energy). Making m_\sigma heavy
shrinks the range of the fifth force, but inside dense matter the equilibrium
value still shifts by
\langle\sigma\rangle \sim \frac{c_G \rho_{\text{nuc}}}{f_\sigma m_\sigma^2},
shifting \alpha and nuclear binding proportionally to local bulk density. If
f_\sigma m_\sigma^2 is large enough to hide that inside the Earth/Sun, organized
magic structures won't be able to move \sigma either.

A clean EFT resolution (Pseudoscalar / \mathbb{Z}_2-symmetric PNGB): Make \sigma
a parity-odd (pseudoscalar, P: \sigma \to -\sigma), periodic
pseudo-Nambu–Goldstone boson (\sigma \equiv \sigma + 2\pi f_\sigma) centered at
\sigma = 0 in vacuum:

1.  Linear scalar couplings O8, O10, O11, O12, O14, O15 are forbidden by parity
    / \mathbb{Z}_2. Ordinary unpolarized bulk matter produces zero linear source
    for \sigma, and around \sigma = 0 there is zero bulk fifth force—exact A2!
2.  Sourcing happens only via organized/helical configurations, using the
    shift-symmetric, parity-allowed couplings:
    \frac{c_{\tilde M}\sigma}{4 f_\sigma} M_{\mu\nu}\tilde{M}^{\mu\nu}, \qquad \frac{c_{\tilde F}\sigma}{4 f_\sigma} F_{\mu\nu}\tilde{F}^{\mu\nu}, \qquad \frac{\partial_\mu \sigma}{f_\sigma} \bar{\chi}\gamma^\mu\gamma_5 \chi.
    Because \mathbf{E}_M\cdot\mathbf{B}_M, \mathbf{E}\cdot\mathbf{B}, and net
    spin polarization all average to zero in unpolarized bulk matter, only
    coherent/helical magic structures displace \sigma from 0.
3.  B2 control turns on quadratically via parity- and \mathbb{Z}_2-allowed
    operators (at dimension 6 / periodic cosine form):
    \frac{1 - \cos(\sigma/f_\sigma)}{4} \left( c_F^{(2)} F^2 + c_G^{(2)} G^2 + \dots \right) \approx \frac{\sigma^2}{8 f_\sigma^2} \left( c_F^{(2)} F^2 + c_G^{(2)} G^2 + \dots \right),
    along with \sigma^2 m_e \bar{e}e / f_\sigma^2 and \sigma^2 |\Phi|^2.
    Wherever an organized structure drives \sigma \neq 0, \alpha, nuclear
    binding, and m_e shift locally; everywhere else (\sigma = 0), bulk matter is
    silent.

(Two caveats to check with this mechanism: (i) quadratic couplings to F^2, G^2
renormalize m_\sigma^2 at loop level, so m_\sigma requires UV protection or
fine-tuning; (ii) you must ensure the effective mass-squared
m_{\sigma,\text{eff}}^2 = m_\sigma^2 + c_G^{(2)}\langle G^2\rangle / f_\sigma^2
stays positive inside normal planetary and stellar densities, otherwise dense
matter will spontaneously "scalarize" via tachyonic instability—though
triggering that only past some extreme threshold could even be a deliberate
feature.)

4. The Doorway / NEC-Violation Sector (E8, Q5)

Your summary of the NEC status is accurate, with one sharp update on the
literature:

  - Phantom fields are unusable in a conserved continuum engine (catastrophic
    classical/quantum vacuum instability).
  - Galileon / Horndeski theories are ruled out for static, spherically
    symmetric, asymptotically flat wormholes by the Rubakov / Evseev–Melichev
    no-go theorem (ghost or radial gradient instability somewhere along the
    profile).
  - Beyond-Horndeski / DHOST theories can evade that no-go theorem
    mathematically, but the resulting wormholes are heavily fine-tuned,
    sensitive to subtle perturbation instabilities, and generally exhibit
    superluminal modes (violating standard Lorentzian S-matrix positivity
    bounds).

Practical recommendation for MARK1: Since your engine already enforces
chronology protection via a global simulation clock t, you do not need to force
a Lorentz-invariant DHOST PDE to stabilize wormholes on a 5 cm grid. Instead:

  - Model the doorway sector as explicitly foliated by the global clock (an
    Einstein–Aether / Khronon preferred-frame structure where
    u_\mu \propto \partial_\mu t_{\text{global}}). Causality is locked to
    increasing global t, making closed timelike curves structurally impossible
    across mouths.
  - Implement doorways at the continuum level as Visser-style thin-shell
    topological junctions on constant-t slices: the exotic (NEC-violating)
    surface stress-energy is confined to the engineered doorway frame
    (\Phi/\sigma boundary ring) rather than permeating bulk space, with
    mass/energy bookkeeping satisfied across the junction.

5. Bridging to the 5 cm, 25 ms Classical Engine

Finally, keep an eye on the huge scale gap between the relativistic EFT
(\hbar=c=1) and your voxel engine (5 cm, 25 ms). To turn Sections 4–6 into
simulation code cleanly, your next step after finalizing the operator list
should be writing an explicit macroscopic reduction:

1.  B_\mu (O1 + O2 + O4): Quasi-static Maxwell-like equations with material
    constitutive parameters
    (\varepsilon_M(\mathbf{x}), \mu_M(\mathbf{x}), \sigma_M(\mathbf{x}))
    determined by local bound/aligned \chi susceptibility, plus ray-marched wave
    packets for fast phase-carrying pulses.
2.  \Phi (O3 + O5 + O15): Time-dependent Ginzburg–Landau (TDGL) PDE on the 5 cm
    grid, coupled to B_\mu and local conditions \mu^2(T, \sigma, \ldots), giving
    sharp Meissner borders and quantized vortex cores (or pinned vortex
    filaments tracked as sub-grid line defects).
3.  \sigma (O7 + quadratic B2): A damped Klein–Gordon / reaction-diffusion field
    on the grid whose local value updates lookup tables for local reaction
    barriers, \alpha_{\text{eff}}, and \Phi critical temperature.

If you fix the \chi requirement (dropping Option iv), the Witten factor of 2 in
O5, the dimension-6/8 misclassifications in Section 4, and switch the moduli to
the parity-odd / quadratic mechanism for A2, you will have an exceptionally
clean, internally consistent foundation.

If I were starting from your core goals—a physical, conserved, emergent magic
system that ignores bulk rocks, responds to organized patterns, forms sharp
phase-bordered regions, and actually runs on a 5 cm / 25 ms continuum
engine—without being bound to your current H3 decisions, I would change the
center of gravity of the theory.

Right now, H3 is modeled like Beyond-the-Standard-Model (BSM) particle physics:
Higgs doublets, QCD gluons, varying fundamental constants, Horndeski wormholes,
and a hidden gauge group, with the hope that a condensed-matter medium (B3)
generates all of it and somehow coarse-grains cleanly to a 5 cm voxel grid.

If unconstrained, I would move the entire foundation out of high-energy particle
EFT and into mesoscopic, non-equilibrium, topological condensed-matter physics.
Here is why—and the four directions and literature I would pursue.

First, the Biggest Hidden Trap in H3: The B2 "Energy Bomb"

Before changing the framework, notice a severe physical consequence of strict
energy conservation (A3) combined with O10–O12 (moduli shifting \alpha,
\Lambda_{\text{QCD}}, and m_e):

  - Roughly 99\% of a rock's mass-energy (9 \times 10^{16}\text{ J/kg}) comes
    from \Lambda_{\text{QCD}}, and \sim 0.1\%\text{–}0.3\%
    (\sim 10^{14}\text{ J/kg}) comes from nuclear Coulomb energy
    (\propto \alpha).
  - If an organized structure drives a modulus \sigma to shift
    \Lambda_{\text{QCD}} by even 10^{-6} across 1\text{ kg} of ordinary matter,
    the rest energy of that matter changes by \sim 10^{11}\text{ J} (about 24
    tons of TNT). Even shifting \alpha by 10^{-4} in 1\text{ kg} of stone
    changes its mass-energy by \sim 10^{10}\text{ J}.
  - Under strict A3 conservation, either the caster has to supply gigajoules
    just to warm/catalyze a reaction via varying constants, or \sigma hits a
    brick-wall restoring force from ambient nuclear energy density and refuses
    to budge!

This is why I would abandon "locally changing fundamental UV constants" as the
mechanism for B2.

Four Directions I Would Think In

1. Replace "Varying Constants" with Polaritonic / Vacuum-Cavity Engineering

Instead of changing \alpha or \Lambda_{\text{QCD}}, real physics already has a
way for macroscopic organized structures to dramatically alter chemical reaction
rates, barriers, and phase equilibria without changing fundamental constants:
polaritonic chemistry (vibrational/electronic strong coupling).

  - When molecules sit inside a resonant structure (an optical/metamaterial
    cavity, engraved waveguide, or coherent biological array), their transitions
    hybridize with confined field modes to form polaritons.
  - Crucially, this shifts reaction pathways, equilibrium constants, and
    catalysis collectively—recent NMR experiments under vibrational strong
    coupling show altered chemical equilibria without shifting individual
    ground-state electron densities.
  - Why this is better for MARK1:
      - No nuclear energy bomb: Rest masses and deep nuclear energies are
        untouched; only resonant transition states and low-energy
        chemical/electronic landscapes are reshaped.
      - Automatic A2 ("Arrangement, not bulk"): A random lump of granite has no
        coherent cavity modes; an engraved crystal, neural loop, or tuned
        conductor does.
      - True catalysis (A6): It literally changes which lawful transition
        happens and how fast without violating thermodynamics.

2. Make A2 Foundational via Non-Equilibrium & Higher-Rank Couplings (Not Symmetry Suppression)

In H3, A2 is defensive: you introduce a scalar \sigma (which naturally wants to
couple to bulk mass T^\mu_\mu) and then try to suppress that coupling with
symmetries.

If unconstrained, I would refuse to use scalar densities as the source
altogether, and instead ask: What physical quantity is strictly zero in an
ordinary equilibrium rock, and strictly nonzero in brains, engraved circuits,
and active engines? Two things:

1.  Anisotropy, Chirality, and Circulation (Higher-Rank / Tensor Order): Couple
    the magic field exclusively to antisymmetric or traceless rank-2 tensors
    (nematic alignment Q_{ij}, Cosserat micro-rotation/torsion, current helicity
    \mathbf{J}\cdot(\nabla\times\mathbf{J}), or spin vorticity). Isotropic bulk
    matter has Q_{ij} = 0 identically—not suppressed, mathematically zero.
2.  Broken Detailed Balance (Non-Equilibrium Steady States): A rock is in
    thermal equilibrium; a brain, a lightning bolt, and a powered sigil are
    dissipative, driven systems breaking the fluctuation–dissipation theorem
    (FDT). If your magic sector couples to FDT-violating currents /
    non-reciprocal couplings, equilibrium bulk matter is completely blind to it,
    while active/living/powered structures light up naturally. (Energy
    conservation A3 still holds cleanly because the magic field taps/steers a
    fraction of the metabolic or electrical power already flowing through the
    active structure.)

3. Collapse Fields + Moduli + Monopoles + Knots into One Defect-Gauge Theory

Right now Section 2 lists B_\mu, \chi, \Phi, monopoles, \sigma_a, and optional
\text{SU}(2)_M/\Sigma as separate ingredients. In condensed-matter physics, you
get all of those from one single order parameter:

  - Take a multi-component complex/tensor order parameter filling space (like
    superfluid ^3He-A, a biaxial nematic, or a crystalline "world medium" with a
    local frame/triad).
  - Amplitude & orientation modes of the medium \longrightarrow your "moduli"
    (local refractive index, anisotropy, effective dielectric/catalytic
    coupling).
  - Topological defects (dislocations, disclinations, half-quantum vortices,
    skyrmions/hopfions, hedgehogs) \longrightarrow automatically behave as gauge
    fields (B_\mu), magnetic monopoles, flux tubes, and knotted solitons (E2,
    E3, E4) with exact conserved topological charges!
  - You don't need to postulate "what if we add monopoles AND a charge-2
    condensate AND moduli"—all of them are different excitations of one medium.

4. Model the Engine Layer Directly as a Mesoscopic Thermodynamic Field Theory (Not Particle QFT)

Particle QFT Lagrangians (\hbar=c=1) do not naturally express dissipation, heat
leaks, arrow of time, or 5 cm voxel rules. Instead of treating the continuum
engine as an awkward approximation to a particle Lagrangian, make
non-equilibrium continuum EFT your primary formal layer:

  - Use the GENERIC formalism (General Equation for Non-Equilibrium
    Reversible-Irreversible Coupling): Every state variable \mathbf{x} on your 5
    cm grid evolves as
    \frac{d\mathbf{x}}{dt} = L(\mathbf{x})\frac{\delta E}{\delta \mathbf{x}} + M(\mathbf{x})\frac{\delta S}{\delta \mathbf{x}},
    where L is antisymmetric (reversible waves, phase, interference, advection),
    M is symmetric positive semi-definite (dissipation, heat, decoherence), and
    two degeneracy conditions (L\,\delta S = 0, M\,\delta E = 0) guarantee exact
    conservation of energy (dE/dt = 0, A3) and non-negative entropy production
    (dS/dt \ge 0, A6) in every single voxel step!
  - Use Non-Reciprocal Ginzburg–Landau theory for driven patterns ("imprints,
    reactive structures, spell networks"): Out of equilibrium, coupled order
    parameters (e.g., magic field + chemical/carrier polarization) generically
    have non-reciprocal interactions, producing limit cycles, traveling waves,
    self-healing patterns, and sharp phase boundaries governed by exceptional
    points.
  - Rethink Doorways (E8) via Topological Medium Grafting + Casimir Gaps:
    Instead of Horndeski/DHOST gravity (which struggles with stability and
    superluminality), treat a doorway as a rewired adjacency defect in the
    underlying medium—a portal boundary where two rings in 3D space are
    identified via a thin-shell throat stabilized by the negative Casimir energy
    of the medium's own gapped modes inside the ring (the same physical
    mechanism behind 4D traversable wormholes in Maldacena–Milekhin–Popov), with
    your global simulation clock enforcing chronology protection.

The Literature I Would Read & Synthesize

If you want to push MARK1 in this sharper, more unified direction, here is the
exact reading list—each targeting one of your core open problems:

1.  Unifying Gauge Fields, Moduli, Monopoles, and Knots from One Medium:

      - Grigory Volovik, The Universe in a Helium Droplet (Oxford University
        Press, 2003) — The bible of how one fermionic/order-parameter medium
        simultaneously produces emergent gauge fields, chiral fermions,
        effective coupling constants, half-quantum vortices, monopoles, and
        effective curved metrics.
      - Hagen Kleinert, Gauge Fields in Condensed Matter (Vol. 1 & 2, World
        Scientific, 1989) — Shows mathematically how elastic crystals/continua
        with topological defects (dislocations and disclinations) map
        identically onto gauge theories, dual superconductors, and
        Einstein–Cartan torsion/curvature.
      - Xiao-Gang Wen, Quantum Field Theory of Many-Body Systems (2004) / Levin
        & Wen, "String-net condensation" (2005) — For discrete
        lattice/topological substrates where gauge fields and fractionalized
        charges emerge cleanly.

2.  Replacing Varying-\alpha B2 Magic with Safe, Arrangement-Sensitive
    Catalysis:

      - T. W. Ebbesen, A. Rubio, G. D. Scholes (eds.), "Introduction:
        Polaritonic Chemistry" (Chem. Rev. 2023) and J. Flick, M. Ruggenthaler,
        H. Appel, A. Rubio (Nat. Rev. Chem. 2018 / Chem. Rev. 2025) — How
        structured cavities/resonators alter chemistry, reaction barriers, and
        material phases via collective vacuum/field hybridization without
        touching UV constants.
      - B. Patrahau et al. (Ebbesen group), "Direct Observation of Polaritonic
        Chemistry by Nuclear Magnetic Resonance Spectroscopy" (Angew. Chem. Int.
        Ed. 2024) — Crucial insight into how collective coupling changes
        conformational/reaction equilibria without altering local molecular
        electron density.

3.  Making A2 ("Arrangement, Not Bulk") and Self-Sustaining Patterns Exact:

      - M. Fruchart, R. Hanai, P. B. Littlewood, V. Vitelli, "Non-reciprocal
        phase transitions" (Nature 2021) — Extends Ginzburg–Landau theory to
        driven, non-equilibrium systems; explains how coupled active/dissipative
        fields spontaneously form self-sustaining oscillations, traveling
        patterns, and sharp phase boundaries.
      - C. Scheibner et al. & V. Vitelli, "Odd elasticity" (Nature Physics 2020)
        and Fruchart, Scheibner, Vitelli (Annual Review 2023) — How
        active/structured media generate antisymmetric elastic/force responses
        that extract work only from driven internal cycles, never from static
        bulk equilibrium.

4.  Bridging Field Theory Directly to a Conserved 5 cm / 25 ms Voxel Simulator:

      - M. Grmela & H. C. Öttinger, "Dynamics and thermodynamics of complex
        fluids. I" (Phys. Rev. E 1997) and Öttinger, Beyond Equilibrium
        Thermodynamics (2005) — The GENERIC framework. Honestly, for a game
        physics engine with conserved energy and dissipative magic, this is pure
        gold: it gives you PDE templates that cannot leak energy or violate
        thermodynamics numerically.
      - H. Liu & P. Glorioso, "Lectures on non-equilibrium effective field
        theories and fluctuating hydrodynamics" (2018) — How to write rigorous
        Schwinger–Keldysh EFTs that bridge microscopic quantum symmetries
        directly to classical, dissipative, fluctuating continuum PDEs.

5.  Cleanest Physical Route for Doorways (E8):

      - J. Maldacena, A. Milekhin, F. Popov, "Traversable wormholes in four
        dimensions" (Class. Quant. Grav. 2018/2023) & Maldacena & Milekhin,
        "Humanly traversable wormholes" (Phys. Rev. D 2021) — The best modern
        benchmarks for how Casimir negative energy of confined fermions/gauge
        modes (or a warped higher dimension) supports traversable throats
        cleanly without phantom ghosts, and why chronology protection puts tight
        geometric constraints on mouth separation.

Bottom Line

Your H3 draft already shows rare discipline for worldbuilding physics. If you
pivot (1) B2 from varying UV constants to cavity/polaritonic restructuring, (2)
A2 from symmetry-suppressed scalars to anisotropic/chiral/non-equilibrium
couplings, and (3) the macro engine spec from particle Lagrangians to GENERIC +
Defect-Gauge / Non-Reciprocal Ginzburg–Landau, you will eliminate your worst
tuning headaches and end up with a theory that is both more physically unified
and dramatically easier to implement on a 5 cm voxel grid.
