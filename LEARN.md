# Learn the engine in 30 minutes

## Start with one physical question

Pull a 2 m steel rod with 10,000 N. Its cross section is 1,000 mm². How far should the tip move? Convert area first. One square millimetre is 10⁻⁶ m², so the area is 0.001 m². Stress is force divided by area, or 10 MPa. Divide stress by Young's modulus, 200 GPa, to get a strain of 0.00005. Multiply by 2 m to obtain 0.0001 m, or 0.1 mm. That single computation is your first test oracle.

## Mathematics and code, step by step

1. Review vectors, dot products, Hooke's law, matrix multiplication and simultaneous equations. A dot product with a unit vector returns the signed length along that direction. Practice with (2,1,2) divided by 3.
2. Read bar() in src/models.js. A bar cannot oppose sideways motion in this model. The free end therefore has two lateral restraints. Count six coordinates and five prescribed zeros.
3. In element(), find the difference of the endpoints and divide by length. Dot the resulting direction with the relative translation. The six coefficients are the negative direction at the start followed by the positive direction at the end. They turn global translation into extension.
4. Re-derive the energy. A spring force grows from zero to kδ. The area under that force curve is kδ²/2. With δ=bq, differentiating twice gives k bᵀb. Read THEORY.md for the coordinate transform.
5. In assemble(), find where two members sharing a node add to the same map entry. Each adds resistance in its own direction. The sum creates a coupled 3D system.
6. In factorSolve(), divide by square roots of diagonal stiffnesses. Eliminate one unknown at a time. Substitution changes the coefficients between remaining neighbors, creating fill. Back substitution retrieves the eliminated displacements.
7. In solve(), inspect the free entries of Ku−F before they are zeroed for support reporting. Then recover strain from the original extension. Follow the outputs to refresh() in src/app.js and the projected points in src/viewer.js.
8. Check the reference in tests/reference.py. Rebuilding the matrix by a different route can catch an assembly mistake that repeating the same code would miss.

## Common errors and where this matters

Using mm² as m² changes stiffness by a factor of a million. Using coordinate differences without normalization introduces a false length factor. Fixing every direction at a loaded node can send the entire force directly into a reaction. Multiplying the stress by the drawing scale confuses magnification with physics. A roof truss, lattice mast or space antenna can be studied at this level when pin and axial assumptions are defensible. Connection flexibility and member instability require further models.

## Today's practice

| Time | Activity | Evidence to keep |
|---|---|---|
|0–5 min|Calculate the bar example by hand|Unit conversions and predicted extension|
|5–10 min|Run the example and reverse its load|Record the signs of stress and reaction|
|10–17 min|Derive the 2×2 stiffness from energy|Show both derivatives|
|17–24 min|Trace one element into the global matrix|List its six indices|
|24–30 min|Attempt the debugging challenge|Write a failing then passing regression|

### Three features to implement yourself

1. Add an area conversion field with tests for 1,000 mm² and 10 cm².
2. Show free residual and support force components per node without mixing their meanings.
3. Cache the factor for repeated load cases. Compare a sweep against independent solves.

### Self-assessment

1. What happens to stress and displacement if area doubles under fixed force?
2. Why does the outer product have rank one?
3. What should reversing both bar endpoints do to strain?
4. If load doubles, how does strain energy change?
5. Can a small residual certify a stable structure?

Answers in order — both halve for a single bar. A single scalar extension stores energy. Consistent reversal preserves strain. Energy quadruples. No, check conditioning and omitted modes.

### Debugging challenge

Remove [1,2] from the bar restraints. Predict the zero-stiffness coordinate before running the model. Confirm rejection even with no Z load. Restore only the justified restraint. Then explain why adding an arbitrary small diagonal term can conceal a mechanism.

Read the [Wuppertal lecture](https://cam.uni-wuppertal.de/fileadmin/bauing/baumechanik/FEM_1/Vorlesungen/L04_Analytical_Stiffness_Matrices.pdf) and the independent solve reference in THEORY.md. All learning tasks await your confirmation.
