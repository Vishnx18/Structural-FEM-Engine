"""Rebuild from project root with reportlab 4.4.10 and DejaVu fonts."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

for font,style in [('Body',''),('Heavy','-Bold'),('Code','Mono')]:
    pdfmetrics.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+style+'.ttf'))
c=Canvas('docs/Truss-Report.pdf',pagesize=A4)
c.setTitle('Sparse 3D truss analysis | Day 001')
c.setAuthor('Advanced Engineering 365 | AI-assisted technical report')
navy='#112e42'
teal='#00766f'
def text(x,y,s,size=10,font='Body',color=navy):
    c.setFont(font,size)
    c.setFillColor(color)
    c.drawString(x,y,s)
def page(n,title):
    c.setFillColor(teal)
    c.rect(0,830,595,12,fill=1,stroke=0)
    text(42,786,'ADVANCED ENGINEERING 365    /    STRUCTURAL MECHANICS',10,'Heavy',teal)
    text(42,740,title,23,'Heavy')
    text(42,28,'001    /    AI-assisted implementation     •     19 December 2026',8,'Code')
    text(514,28,f'{n} / 3',9,'Heavy',teal)
def section(y,title,content):
    text(42,y,title,13,'Heavy',teal)
    y-=20
    for s in simpleSplit(content,'Body',10.4,510):
        text(42,y,s,10.4)
        y-=15
    return y-17
def table(y,rows,columns):
    for i,row in enumerate(rows):
        c.setFillColor(navy if i==0 else ('#edf4f5' if i%2 else '#f6f9fa'))
        c.rect(42,y-8,510,25,fill=1,stroke=0)
        for x,v in zip(columns,row):
            text(x,y,v,9,'Heavy' if not i else 'Body','white' if not i else navy)
        y-=25
    return y-22
page(1,'Sparse analysis of a 3D truss')
y=section(699,'Abstract','A sparse direct solver predicts axial stress, displacement and support reaction for pin-jointed elastic structures. Three synthetic examples agreed with an independently assembled SciPy model to within 4.69 × 10⁻¹⁷ m in displacement. The five-bay example below reached 6.785 mm peak translation.')
c.drawImage('assets/cantilever.png',42,315,width=510,height=286.875)
text(42,297,'Figure 1    Computed geometry at 85× displacement. Dashed lines show the original shape.',8.5,'Body',teal)
y=section(260,'Problem and motivation','For an open lattice carrying two unequal end loads, which bars carry tension, how large is tip motion and do support reactions balance the applied loads? A single browser file makes the calculation inspectable during an interview. A separate command-line path supports regression tests.')
y=section(y,'Scope and existing approaches','Direct stiffness analysis projects bar extensions onto their axes. Dense Cholesky offers a simple reference but stores zeros. The implementation uses sparse elimination to exploit locality. No laboratory observations were used. All loads and properties are synthetic.')
text(42,62,'Project specification by Vishnu Karthick Pandian C   /   B.Tech Mechanical Engineering',9,'Heavy')
c.showPage()
page(2,'Formulation and implementation')
y=section(698,'01    Constitutive law and geometry','Assume small displacement, constant area A, elastic modulus E, perfect pins and a stress-free reference. Only joint forces and zero translations are given. No time evolution or initial velocity is involved. For a member of length L and direction n, project the relative translation onto n.')
for formula in ['b = [−nᵀ, nᵀ]       δ = bq       ε = δ/L       σ = Eε',
                'U = EAδ²/(2L)       Kₑ = (EA/L) bᵀb       N = Aσ']:
    text(54,y,formula,11,'Code',teal)
    y-=24
y=section(y-8,'02    From energy to equilibrium','Linear interpolation yields constant strain. Differentiating the energy twice gives the element matrix above, equivalent to transforming the local two-node spring into global axes. Add each of the 36 coefficients into shared row maps. Stiffness has units N/m. The reduced matrix multiplies free translations to give applied forces in N.')
y=section(y,'03    Elimination and stability','Scale both sides by the inverse square root of the diagonal. For each active pivot p, subtract the outer product of its remaining column divided by p from the trailing block. Store multipliers for the transpose solve. Reject nonpositive diagonals, scaled pivots at or below 10⁻¹² and excessive free residuals. Small residuals alone do not bound forward error in ill-conditioned systems.')
y=section(y,'04    Recovery and complexity','Evaluate Ku − F at restrained coordinates. For axial yield screening divide yield strength by the absolute stress. Assembly is linear in members plus coordinates. A pivot with d remaining neighbors costs order d² work and stores d multipliers. Dense fill can drive time to cubic and memory to quadratic. Natural ordering and a work cap limit the current implementation.')
y=section(y,'05    Analytical checks','A bar under end force P extends by PL/(EA). The symmetric pyramid has four bars of length √6 m and height 2 m. Each contributes vertical stiffness EAh²/L³. A downward 60 kN load therefore gives −0.275568 mm apex motion and 15 kN vertical reaction at each support.')
text(42,65,'Full derivation, pivot rules and source references appear in THEORY.md.',9,'Heavy',teal)
c.showPage()
page(3,'Verification and performance')
y=section(698,'Experimental setup','Linux x64, AMD EPYC 9V74, Node 24.24.0. For each case and method, a separate process ran four warmups and 15 timed trials. Dense and sparse timings include extraction and solve from the same assembled operator. Full timings include assembly and recovery. RSS covers the process.')
y=table(y,[['Free DOF','Sparse ms','Dense ms','Full ms','Full RSS KiB'],['60','1.531','0.513','0.871','55,624'],['180','3.263','3.838','2.783','68,360'],['480','8.750','35.832','9.534','117,192']],[53,145,248,345,432])
y=section(y,'Interpreting the medians','Dense Cholesky won at 60 free coordinates. Sparse elimination took about one quarter of the dense time at 480, but sparse process RSS was higher. JIT optimization and shared-host noise make short timings variable. Independent process medians cannot be subtracted to infer assembly cost.')
y=section(y,'Accuracy, equilibrium and sensitivity','The 24-node cantilever carried 18 and 12 kN downward at the free end. Its peak stress magnitude was 29.651 MPa. Force and moment imbalances were 3.50 × 10⁻¹⁰ N and 3.52 × 10⁻⁹ N·m. For the 2 m bar, one element already reproduces the linear solution. At 128 elements, absolute tip error was 1.42 × 10⁻¹⁸ m. Raising E by 10% reduced extension from 0.1000 to 0.09091 mm.')
y=section(y,'Limitations and next experiment','The 26 local tests include a UI adapter. GitHub Actions also passed a Chromium end-to-end test. Numerical agreement does not validate physical connections or buckling capacity. Next, reuse the factors across load cases, compare against independent solutions and measure the memory trade-off.')
text(42,y,'References and reproducibility',13,'Heavy',teal)
for title,url in [('University of Wuppertal • Analytical stiffness matrices, truss element','https://cam.uni-wuppertal.de/fileadmin/bauing/baumechanik/FEM_1/Vorlesungen/L04_Analytical_Stiffness_Matrices.pdf'),('SciPy • scipy.linalg.solve, positive-definite systems','https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.solve.html')]:
    y-=18
    text(42,y,title,9,'Body',teal)
    c.linkURL(url,(42,y-2,535,y+10))
text(42,y-20,'Raw results and reference scripts are included under benchmarks/ and tests/.',9)
assert y>75
c.save()
