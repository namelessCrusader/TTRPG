Great catch—both on the A2 geometry and on my G2 round-trip bug.

You caught a genuine error in my previous formula:
T_{A\to B}(\mathbf{v}) = \mathbf{v}_A + R(\mathbf{v} - \mathbf{v}_A) is not the
inverse of
T_{B\to A}(\mathbf{w}) = \mathbf{v}_B + R^{-1}(\mathbf{w} - \mathbf{v}_B) when
R \neq I and \mathbf{v}_A \neq \mathbf{v}_B, leaving an illegal
(I - R^{-1})(\mathbf{v}_B - \mathbf{v}_A) loop exploit under G2.

And your geometric correction on A2 is also right: Option (a) (v_out - v_B =
R(v_in - v_A)) is the exact local gluing map of a moving Morris–Thorne wormhole
handle. It comes from the boundary identification of the two moving mouths—not
from a magic force pushing bulk atoms—so it obeys A2, passes A \to B \to A
identically, and stays independent of the medium's rest frame.

Choose Option (a). Option (b) (v_out = R v_in) is unusable on a
rotating/orbiting planet: simply rotating a ring 90^\circ in a workshop would
fling anyone stepping through it sideways at hundreds of m/s (from spin) or tens
of km/s (from orbit).

How to Make Option (a) Close Both Momentum and Kinetic Energy in ledgers.py

In Option (a), a traveler entering Mouth A with local velocity
\mathbf{w} = \mathbf{v}_{\text{in}} - \mathbf{v}_A gains total inertial
momentum:
\Delta \mathbf{p}_{\text{trav}} = m(\mathbf{v}_B - \mathbf{v}_A) + m(R - I)\mathbf{w}.

If you split that recoil 50/50 between the two rings' ground anchors along with
each mouth's local turning kick:
\mathbf{J}_A = m\mathbf{w} - \frac{1}{2}m(\mathbf{v}_B - \mathbf{v}_A), \qquad \mathbf{J}_B = -m(R\mathbf{w}) - \frac{1}{2}m(\mathbf{v}_B - \mathbf{v}_A),
two things hold identically for any \mathbf{v}_A, \mathbf{v}_B, \mathbf{w}, R:

1.  Exact momentum conservation:
    \mathbf{J}_A + \mathbf{J}_B + \Delta\mathbf{p}_{\text{trav}} = \mathbf{0}.
2.  Exact inertial kinetic-energy conservation
    (\Delta K_A + \Delta K_B + \Delta K_{\text{trav}} = \mathbf{0}):
    \mathbf{J}_A\cdot\mathbf{v}_A + \mathbf{J}_B\cdot\mathbf{v}_B = m\mathbf{w}\cdot\mathbf{v}_A - m(R\mathbf{w})\cdot\mathbf{v}_B - \frac{1}{2}m(v_B^2 - v_A^2) = -\Delta K_{\text{trav}}.

(Notice what that gives in the engine:) In your flat local voxel frame,
travelers cross smoothly without exploding, while each anchor ring experiences a
real physical shear load of \pm\frac{1}{2}m(\mathbf{v}_B - \mathbf{v}_A) per
tick of mass throughput—so a flimsy portal frame over a 1{,}000\text{ km}
East–West link rips right off its mounts under heavy cargo (~36.5 kN on each
anchor at 1 tonne/s), rewarding bedrock-anchored hubs and zero-load North–South
meridian pairs!
