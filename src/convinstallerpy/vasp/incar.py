"""Typed INCAR tags: the Incar class.

GENERATED from data/incar_tags.toml by table.incar_module_text(): do not
edit. Each field is one INCAR tag; None (the default) means not written,
so VASP's own default applies. Hovering a field shows its documentation.
"""

from dataclasses import dataclass

from convinstallerpy.vasp.table import Value


@dataclass(kw_only=True)
class Incar:
    """INCAR tags of a VASP calculation (fields in the order of the file)."""

    system: str | None = None
    """Title of the calculation: only copied to the outputs, to recognise the run.

    Type: string
    Default: unknown system

    Block: First
    https://vasp.at/wiki/index.php/SYSTEM (revision 27057)
    """

    istart: int | None = None
    """Whether VASP starts from WAVECAR: 0 no, 1 yes (constant cutoff), 2 yes (constant
    basis set), 3 yes (full restart).

    Values: 0, 1, 2, 3
    Default: 1 if a WAVECAR file exists; 0 else

    Block: Essential
    https://vasp.at/wiki/index.php/ISTART (revision 37120)
    """

    encut: float | None = None
    """Plane-wave cutoff energy (eV), the size of the basis set; keep it the same in
    calculations you compare.

    Type: real
    Default: largest ENMAX in the POTCAR file

    Block: Essential
    https://vasp.at/wiki/index.php/ENCUT (revision 26956)
    """

    gga: str | None = None
    """LDA or GGA exchange-correlation functional (PE: PBE, PS: PBEsol, ...); default:
    the functional of the POTCAR.

    Type: string
    Default: The functional specified by LEXCH in the POTCAR if METAGGA and XC are
    also not specified.

    Block: Essential
    https://vasp.at/wiki/index.php/GGA (revision 34546)
    """

    isym: int | None = None
    """Use of symmetry: -1 none at all, 0 only k and -k (usual in MD), 1 to 3 the
    symmetry of the structure.

    Values: -1, 0, 1, 2, 3
    Default: 1 if VASP runs with USPPs; 3 if LHFCALC=.TRUE.; 2 else

    Block: Essential
    https://vasp.at/wiki/index.php/ISYM (revision 26986)
    """

    prec: str | None = None
    """Precision mode: sets the default FFT grids and cutoffs (Normal or Accurate for
    production, Low for tests).

    Values: Normal, Single, SingleN, Accurate, Low, Medium, High
    Default: Medium for VASP.4.X; Normal since VASP.5.X

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/PREC (revision 31482)
    """

    lreal: bool | str | None = None
    """Projectors in real space (Auto: faster for large cells, small errors) or
    reciprocal space (.FALSE.: exact).

    Values: .FALSE., Auto or A, On or O, .TRUE.
    Default: .FALSE.

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/LREAL (revision 27291)
    """

    enaug: float | None = None
    """Cutoff (eV) of the plane-wave representation of the augmentation charges.

    Type: real
    Default: largest EAUG read from the POTCAR file

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/ENAUG (revision 26953)
    """

    addgrid: bool | None = None
    """Extra fine grid for the augmentation charges, which can reduce noise in the
    forces.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/ADDGRID (revision 35979)
    """

    lmaxpaw: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 2l max, where l max is the maximum angular quantum number of the PAW
    partial waves in the POTCAR file.

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/LMAXPAW (revision 32795)
    """

    lnoaugxc: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.
    Since VASP 6.5.0

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/LNOAUGXC (revision 37789)
    """

    ngx: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: set in accordance with PREC and ENCUT

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/NGX (revision 26990)
    """

    ngxf: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: set in accordance with PREC, NGX, ENCUT and ENAUG

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/NGXF (revision 26995)
    """

    ngy: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: set in accordance with PREC and ENCUT

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/NGY (revision 26991)
    """

    ngyf: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: set in accordance with PREC, NGY, ENCUT and ENAUG

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/NGYF (revision 26997)
    """

    ngz: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: set in accordance with PREC and ENCUT

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/NGZ (revision 26992)
    """

    ngzf: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: set in accordance with PREC, NGZ, ENCUT and ENAUG

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/NGZF (revision 26998)
    """

    pomass: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: values read from POTCAR

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/POMASS (revision 26981)
    """

    qmaxfockae: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 0

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/QMAXFOCKAE (revision 37846)
    """

    ropt: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array (, one entry for each species on the {{FILE|POTCAR}} file)
    Default: -5E-4 if LREAL=Auto and PREC=Normal; -5E-4 if LREAL=Auto and
    PREC=Single or SingleN; -2.5E-4 if LREAL=Auto and PREC=Accurate; -0.01 if
    LREAL=Auto and PREC=Low; -0.002 if LREAL=Auto and PREC=Medium; -4E-4 if
    LREAL=Auto and PREC=High

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/ROPT (revision 27293)
    """

    vca: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: read from the POTCAR file

    Block: PAW and POTCAR
    https://vasp.at/wiki/index.php/VCA (revision 36620)
    """

    metagga: str | None = None
    """Meta-GGA exchange-correlation functional (SCAN, R2SCAN, ...), used instead of
    GGA.

    Type: string
    Default: The functional specified by LEXCH in the POTCAR if GGA and XC are also
    not specified.

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/METAGGA (revision 35874)
    """

    lasph: bool | None = None
    """Non-spherical gradient corrections inside the PAW spheres; advised for DFT+U,
    hybrids, meta-GGAs and vdW-DF.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/LASPH (revision 35705)
    """

    ltau: bool | None = None
    """Compute (and write) the kinetic energy density even when the functional does not
    need it.

    Values: .True., .False.
    Default: .False.; .True. if the XC functional depends on the kinetic energy
    density (see metaGGAs).

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/LTAU (revision 37116)
    """

    cmbj: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)
    Default: calculated self-consistently

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/CMBJ (revision 29388)
    """

    cmbja: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: −0.012 if METAGGA=MBJ; 0.488 if METAGGA=LMBJ

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/CMBJA (revision 29389)
    """

    cmbjb: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.023 if METAGGA=MBJ; 0.5 if METAGGA=LMBJ

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/CMBJB (revision 29390)
    """

    cmbje: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.5

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/CMBJE (revision 29398)
    """

    lmaxtau: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 6 if LASPH=.TRUE.; 0 else

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/LMAXTAU (revision 29387)
    """

    ltboundlibxc: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/LTBOUNDLIBXC (revision 29391)
    """

    rsmbj: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 7

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/RSMBJ (revision 29399)
    """

    smbj: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 2

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/SMBJ (revision 29400)
    """

    voskown: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1
    Default: 0

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/VOSKOWN (revision 17005)
    """

    xc: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: Combination of functionals
    Default: GGA if the GGA tag is used; METAGGA if the METAGGA tag is used; The
    functional specified by LEXCH in the POTCAR file if neither GGA nor METAGGA is
    used
    Since VASP 6.4.3

    Block: Exchange-correlation
    https://vasp.at/wiki/index.php/XC (revision 34547)
    """

    lhfcalc: bool | None = None
    """Switch on Hartree-Fock / hybrid functional calculations.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LHFCALC (revision 38320)
    """

    aexx: float | None = None
    """Fraction of exact (Hartree-Fock) exchange of a hybrid functional (0.25 in PBE0
    and HSE).

    Type: real
    Default: 0.25 if LHFCALC=.TRUE. .AND. LRHFCALC=.FALSE.; 1 if LRHFCALC=.TRUE.; 0
    if LHFCALC=.FALSE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/AEXX (revision 33504)
    """

    hfscreen: float | None = None
    """Range-separation parameter (1/Angstrom) of screened hybrids (0.2 in HSE06); 0:
    unscreened.

    Type: real
    Default: 0 (none)

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/HFSCREEN (revision 31117)
    """

    aggac: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0 if LHFCALC=.FALSE. or AEXX\\neq1.0; 0.0 if LHFCALC=.TRUE. and
    AEXX=1.0

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/AGGAC (revision 23577)
    """

    aggax: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0-AEXX if LHFCALC=.TRUE.; 1.0 if LHFCALC=.FALSE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/AGGAX (revision 24206)
    """

    aldac: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0 if LHFCALC=.FALSE. or AEXX\\neq1.0; 0.0 if LHFCALC=.TRUE. and
    AEXX=1.0

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/ALDAC (revision 23561)
    """

    aldax: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0-AEXX if LHFCALC=.TRUE.; 1.0 if LHFCALC=.FALSE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/ALDAX (revision 24207)
    """

    amggac: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0 if LHFCALC=.FALSE. or AEXX\\neq1.0; 0.0 if LHFCALC=.TRUE. and
    AEXX=1.0
    Since VASP 6.4.0

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/AMGGAC (revision 25514)
    """

    amggax: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0-AEXX if LHFCALC=.TRUE.; 1.0 if LHFCALC=.FALSE.
    Since VASP 6.4.0

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/AMGGAX (revision 25513)
    """

    bexx: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1 if LHFCALC=.TRUE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/BEXX (revision 34283)
    """

    encutfock: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/ENCUTFOCK (revision 21508)
    """

    evenonly: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/EVENONLY (revision 21679)
    """

    fockcorr: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 1, 2
    Default: 2 if LMAXFOCKAE>0; 1 else
    Since VASP 6.3.1

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/FOCKCORR (revision 22327)
    """

    hfalpha: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 6/sqrt(ENMAX)/(2π) if HFRCUT is 0

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/HFALPHA (revision 21505)
    """

    hflmax: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 4

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/HFLMAX (revision 16750)
    """

    hfrcut: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/HFRCUT (revision 21504)
    """

    lfockace: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LFOCKACE (revision 38071)
    """

    lfockaedft: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: False most calculations; True optimized-potential methods with shape
    restoration active

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LFOCKAEDFT (revision 37847)
    """

    libxc1: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string (or [integer])
    Since VASP 6.3.0

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LIBXC1 (revision 34548)
    """

    libxc1_pn: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LIBXC1_Pn (revision 34552)
    """

    libxc2: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string (or [integer])

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LIBXC2 (revision 34550)
    """

    libxc2_pn: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LIBXC2_Pn (revision 34355)
    """

    lmaxfock: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 4

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LMAXFOCK (revision 17785)
    """

    lmaxfockae: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1 DFT, Hartree-Fock; 4 post-DFT methods

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LMAXFOCKAE (revision 37853)
    """

    lmodelhf: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LMODELHF (revision 34378)
    """

    lrhfcalc: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LRHFCALC (revision 34131)
    """

    lthomas: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/LTHOMAS (revision 34304)
    """

    nkred: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/NKRED (revision 21675)
    """

    nkredx: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/NKREDX (revision 21676)
    """

    nkredy: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/NKREDY (revision 21677)
    """

    nkredz: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/NKREDZ (revision 21678)
    """

    nmaxfockae: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 1, 2
    Default: 1

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/NMAXFOCKAE (revision 37849)
    """

    oddonly: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/ODDONLY (revision 21680)
    """

    precfock: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: Normal, Accurate, Fast, Medium, Single, Low
    Default: Fast for RPAR calculations; Single if PREC=Single or SingleN; Normal
    else

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/PRECFOCK (revision 34420)
    """

    xc_c: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 1.0*NXC

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/XC_C (revision 34353)
    """

    xcm_pn: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Hybrid functionals
    https://vasp.at/wiki/index.php/XCm_Pn (revision 34551)
    """

    ldau: bool | None = None
    """Switch on DFT+U.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: DFT+U and strong correlation
    https://vasp.at/wiki/index.php/LDAU (revision 36499)
    """

    ldautype: int | None = None
    """DFT+U variant: 1 Liechtenstein, 2 Dudarev (only U - J matters), 4 Liechtenstein
    without exchange splitting.

    Values: 1, 2, 4
    Default: 2

    Block: DFT+U and strong correlation
    https://vasp.at/wiki/index.php/LDAUTYPE (revision 36503)
    """

    ldaul: list[int] | None = None
    """Angular momentum that gets the U, per species (-1 none, 1 p, 2 d, 3 f).

    Type: integer array
    Default: NTYP*2

    Block: DFT+U and strong correlation
    https://vasp.at/wiki/index.php/LDAUL (revision 36501)
    """

    ldauu: list[float] | None = None
    """Effective on-site Coulomb interaction U (eV), per species.

    Type: real array
    Default: NTYP*0.0

    Block: DFT+U and strong correlation
    https://vasp.at/wiki/index.php/LDAUU (revision 36504)
    """

    ldauj: list[float] | None = None
    """Effective on-site exchange interaction J (eV), per species.

    Type: real array
    Default: NTYP*0.0

    Block: DFT+U and strong correlation
    https://vasp.at/wiki/index.php/LDAUJ (revision 36500)
    """

    ldauprint: int | None = None
    """Verbosity of DFT+U: 1 also writes the occupation matrices.

    Values: 0, 1
    Default: 0

    Block: DFT+U and strong correlation
    https://vasp.at/wiki/index.php/LDAUPRINT (revision 36502)
    """

    ntarget_states: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer array

    Block: DFT+U and strong correlation
    https://vasp.at/wiki/index.php/NTARGET_STATES (revision 36496)
    """

    ivdw: int | None = None
    """Dispersion correction: 0 none, 11 DFT-D3 (zero damping), 12 DFT-D3
    (Becke-Johnson), 4 dDsC, 20 Tkatchenko-Scheffler, ...

    Type: integer
    Default: 0 (no correction)

    Block: Van der Waals
    https://vasp.at/wiki/index.php/IVDW (revision 34375)
    """

    alpha_vdw: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.94950 for IVDW_NL=3 or; 0.28248 for IVDW_NL=4

    Block: Van der Waals
    https://vasp.at/wiki/index.php/ALPHA_VDW (revision 24421)
    """

    bparam: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 6.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/BPARAM (revision 35886)
    """

    cparam: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.0093

    Block: Van der Waals
    https://vasp.at/wiki/index.php/CPARAM (revision 24546)
    """

    dftd4_model: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string
    Default: D4

    Block: Van der Waals
    https://vasp.at/wiki/index.php/DFTD4_MODEL (revision 34381)
    """

    dftd4_xc: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string
    Default: The functional set by the GGA, METAGGA or XC tag.

    Block: Van der Waals
    https://vasp.at/wiki/index.php/DFTD4_XC (revision 34410)
    """

    gamma_vdw: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.12 for IVDW_NL=3 or; 1.29 for IVDW_NL=4

    Block: Van der Waals
    https://vasp.at/wiki/index.php/GAMMA_VDW (revision 24423)
    """

    hitoler: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: a formula: see the wiki page

    Block: Van der Waals
    https://vasp.at/wiki/index.php/HITOLER (revision 21825)
    """

    ivdw_nl: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1 for a GGA; 2 for a METAGGA
    Since VASP 6.4.0

    Block: Van der Waals
    https://vasp.at/wiki/index.php/IVDW_NL (revision 19710)
    """

    libmbd_alpha: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_ALPHA (revision 35876)
    """

    libmbd_c6au: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_C6AU (revision 24449)
    """

    libmbd_k_grid: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: array of three integers
    Default: determined in libMBD according to the cell shape
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_K_GRID (revision 24448)
    """

    libmbd_k_grid_shift: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.5 (default in libMBD)
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_K_GRID_SHIFT (revision 24442)
    """

    libmbd_mbd_a: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 6.0
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_MBD_A (revision 24443)
    """

    libmbd_mbd_beta: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: value that was determined for the exchange-correlation functional set
    with LIBMBD_XC
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_MBD_BETA (revision 24445)
    """

    libmbd_method: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string
    Default: mbd-rsscs (default in libMBD)
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_METHOD (revision 37375)
    """

    libmbd_n_omega_grid: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 15 (default in libMBD)
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_N_OMEGA_GRID (revision 24440)
    """

    libmbd_parallel_mode: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: auto, kpoints, atoms

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_PARALLEL_MODE (revision 24444)
    """

    libmbd_r0au: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_R0AU (revision 24451)
    """

    libmbd_ts_d: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 20
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_TS_D (revision 24447)
    """

    libmbd_ts_sr: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: value that was determined for the exchange-correlation functional set
    with LIBMBD_XC
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_TS_SR (revision 24450)
    """

    libmbd_vdw_params_kind: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: ts, tssurf
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_VDW_PARAMS_KIND (revision 24441)
    """

    libmbd_xc: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: pbe, pbe0, hse, blyp, b3lyp, revpbe, am05, none
    Since VASP 6.4.3

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LIBMBD_XC (revision 33442)
    """

    lscaler0: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE.

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LSCALER0 (revision 28097)
    """

    lscsgrad: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE.

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LSCSGRAD (revision 17148)
    """

    lspin_vdw: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.
    Since VASP 6.4.0

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LSPIN_VDW (revision 24543)
    """

    ltssurf: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LTSSURF (revision 23853)
    """

    luse_vdw: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LUSE_VDW (revision 28627)
    """

    lvdwexpansion: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LVDWEXPANSION (revision 17152)
    """

    lvdwscs: Value | None = None
    """Not reviewed yet: see the wiki page.

    Default: .TRUE. if IVDW=202 (MBD@rsSCS method); .FALSE. otherwise

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LVDWSCS (revision 37527)
    """

    lvdw_ewald: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: logical
    Default: .FALSE.

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LVDW_EWALD (revision 24156)
    """

    lvdw_onecell: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical ([logical][logical])
    Default: .FALSE. .FALSE. .FALSE.

    Block: Van der Waals
    https://vasp.at/wiki/index.php/LVDW_ONECELL (revision 16913)
    """

    param1: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.1234

    Block: Van der Waals
    https://vasp.at/wiki/index.php/PARAM1 (revision 24425)
    """

    param2: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0

    Block: Van der Waals
    https://vasp.at/wiki/index.php/PARAM2 (revision 24427)
    """

    scsrad: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 120

    Block: Van der Waals
    https://vasp.at/wiki/index.php/SCSRAD (revision 24547)
    """

    sdftd3_damping: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: zero, rational, mzero, mrational, optimizedpower

    Block: Van der Waals
    https://vasp.at/wiki/index.php/SDFTD3_DAMPING (revision 34363)
    """

    sdftd3_xc: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string
    Default: The functional set by the GGA, METAGGA or XC tag.

    Block: Van der Waals
    https://vasp.at/wiki/index.php/SDFTD3_XC (revision 34411)
    """

    vdw_a1: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_A1 (revision 34370)
    """

    vdw_a2: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_A2 (revision 34372)
    """

    vdw_alpha: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_ALPHA (revision 38177)
    """

    vdw_beta: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_BETA (revision 34380)
    """

    vdw_c6: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_C6 (revision 38178)
    """

    vdw_c6au: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_C6AU (revision 38179)
    """

    vdw_cnradius: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 21.17 if IVDW=11, 12 or 15; 15.88 if IVDW=13

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_CNRADIUS (revision 34377)
    """

    vdw_d: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 20 for DFT-D2 and Tkatchenko-Scheffler; 0.6966 for DFT-ulg; 6 for
    Many-body dispersion energy

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_D (revision 24050)
    """

    vdw_r0: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_R0 (revision 24041)
    """

    vdw_r0au: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_R0AU (revision 24059)
    """

    vdw_radius: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 50 if IVDW=1, 2, 3, 4, or 21; 50.20 if IVDW=11, 12, or 15; 31.75 if
    IVDW=13

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_RADIUS (revision 34376)
    """

    vdw_s6: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_S6 (revision 34373)
    """

    vdw_s8: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_S8 (revision 34384)
    """

    vdw_s9: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1 if IVDW=13 (DFT-D4 package); 0 if IVDW=15 (simple DFT-D3 package); 0
    if IVDW=11 or 12 (cannot be changed)

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_S9 (revision 34383)
    """

    vdw_sr: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_SR (revision 34374)
    """

    vdw_sr8: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Van der Waals
    https://vasp.at/wiki/index.php/VDW_SR8 (revision 34368)
    """

    zab_vdw: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: -0.8491

    Block: Van der Waals
    https://vasp.at/wiki/index.php/ZAB_VDW (revision 24544)
    """

    ispin: int | None = None
    """1: not spin-polarised; 2: spin-polarised (collinear).

    Values: 1, 2
    Default: 1

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/ISPIN (revision 36282)
    """

    magmom: list[float] | None = None
    """Initial magnetic moment of each atom (three values per atom when noncollinear);
    also lowers the symmetry used.

    Type: real array
    Default: NIONS * 1.0 for ISPIN=2; 3 * NIONS * 1.0 for noncollinear magnetic
    systems (LNONCOLLINEAR=.TRUE.)

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/MAGMOM (revision 36612)
    """

    lnoncollinear: bool | None = None
    """Noncollinear magnetism (needs the vasp_ncl executable).

    Values: .True., .False.
    Default: .False.; .True. if spin-orbit coupling is included (LSORBIT=.True.)

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LNONCOLLINEAR (revision 36602)
    """

    lsorbit: bool | None = None
    """Spin-orbit coupling; implies noncollinear magnetism (vasp_ncl).

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LSORBIT (revision 38321)
    """

    saxis: list[float] | None = None
    """Spin quantisation axis (Cartesian) of noncollinear and spin-orbit runs.

    Type: real array
    Default: (0, 0, 1)

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/SAXIS (revision 36604)
    """

    bext: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (( [real] [real] ))
    Default: 0.0 if ISPIN=2; 3*0.0 if LNONCOLLINEAR=.TRUE.; N/A else

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/BEXT (revision 35038)
    """

    i_constrained_m: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 1, 2, 4
    Default: none

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/I_CONSTRAINED_M (revision 34761)
    """

    lambda_: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LAMBDA (revision 16799)
    """

    lorbmom: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LORBMOM (revision 36605)
    """

    lsfbxc: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LSFBXC (revision 31419)
    """

    lsoshift: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: LSORBIT
    Since VASP 6.6.0

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LSOSHIFT (revision 34271)
    """

    lspiral: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LSPIRAL (revision 16895)
    """

    lwrite_spn: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LWRITE_SPN (revision 26483)
    """

    lzeroz: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LZEROZ (revision 26253)
    """

    lzora: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .False.
    Since VASP 6.6.0

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/LZORA (revision 36619)
    """

    m_constr: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 3*NIONS*0.0

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/M_CONSTR (revision 16918)
    """

    nupdown: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: positive real
    Default: not set

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/NUPDOWN (revision 33286)
    """

    qspiral: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 3*0.0

    Block: Magnetism and spin-orbit
    https://vasp.at/wiki/index.php/QSPIRAL (revision 16995)
    """

    idipol: int | None = None
    """Direction of the dipole (and quadrupole) correction: 1 to 3 along a lattice
    vector (slabs), 4 all directions (molecules).

    Values: 1, 2, 3, 4

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/IDIPOL (revision 37673)
    """

    ldipol: bool | None = None
    """Correct the potential and forces for the dipole too, not only the energy; needs
    IDIPOL.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/LDIPOL (revision 37672)
    """

    dipol: list[float] | None = None
    """Centre (direct coordinates) about which the dipole moment of the cell is
    computed.

    Type: real array

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/DIPOL (revision 32772)
    """

    efield: float | None = None
    """Strength (eV/Angstrom) of an applied electric field, along the IDIPOL direction.

    Type: real

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/EFIELD (revision 37485)
    """

    ewald_cutoff: float | None = None
    """Cutoff radius of the Ewald sum of the electrostatic interaction (real and
    reciprocal space).

    Type: real
    Default: 4.0

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/EWALD_CUTOFF (revision 35860)
    """

    epsilon: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/EPSILON (revision 22413)
    """

    kernel_truncation_factor: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: real
    Default: a formula: see the wiki page

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/KERNEL_TRUNCATION/FACTOR (revision 35976)
    """

    kernel_truncation_idimensionality: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 2, 3
    Default: 3

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/KERNEL_TRUNCATION/IDIMENSIONALITY (revision
    34863)
    """

    kernel_truncation_ipad: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: integer
    Default: 3 if KERNEL_TRUNCATION/IDIMENSIONALITY = 0; 2 if
    KERNEL_TRUNCATION/IDIMENSIONALITY = 2

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/KERNEL_TRUNCATION/IPAD (revision 34843)
    """

    kernel_truncation_isurface: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 1, 2, 3

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/KERNEL_TRUNCATION/ISURFACE (revision 34868)
    """

    kernel_truncation_lcoarsen: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .True., .False.
    Default: .False.

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/KERNEL_TRUNCATION/LCOARSEN (revision 38383)
    """

    kernel_truncation_ltruncate: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .True., .False.
    Default: .False.

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/KERNEL_TRUNCATION/LTRUNCATE (revision 38330)
    """

    lmono: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/LMONO (revision 37671)
    """

    lvacpotav: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .True., .False.
    Default: .False.

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/LVACPOTAV (revision 24020)
    """

    vacpotflat: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.1

    Block: Electrostatics, surfaces and molecules
    https://vasp.at/wiki/index.php/VACPOTFLAT (revision 23548)
    """

    kspacing: float | None = None
    """Largest spacing (1/Angstrom) between the k-points of the automatic mesh; used
    only without a KPOINTS file.

    Type: real
    Default: 0.5

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/KSPACING (revision 35382)
    """

    kgamma: bool | None = None
    """Whether the automatic KSPACING mesh is centred at Gamma.

    Type: logical
    Default: .TRUE.

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/KGAMMA (revision 35395)
    """

    gga_compat: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE.

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/GGA_COMPAT (revision 31519)
    """

    kspacing_opt: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.5

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/KSPACING_OPT (revision 35396)
    """

    lkpoints_opt: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE. if KPOINTS_OPT file is present.

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/LKPOINTS_OPT (revision 35399)
    """

    lkpoints_wan: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE. if KPOINTS_WAN file is present.

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/LKPOINTS_WAN (revision 35410)
    """

    lkproj: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/LKPROJ (revision 27288)
    """

    lnmr_sym_red: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/LNMR_SYM_RED (revision 32804)
    """

    nlspline: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/NLSPLINE (revision 27292)
    """

    symprec: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 10^{-5}

    Block: Symmetry and k-points
    https://vasp.at/wiki/index.php/SYMPREC (revision 27002)
    """

    algo: str | None = None
    """Electronic minimisation algorithm (Normal: Davidson, Fast: Davidson then
    RMM-DIIS, VeryFast, All, Damped, ...) or many-body method.

    Type: string
    Default: Normal

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/ALGO (revision 37346)
    """

    ismear: int | None = None
    """Partial occupations: 0 Gaussian, -5 tetrahedron with Bloechl corrections, 1 or 2
    Methfessel-Paxton (metals only), -1 Fermi-Dirac.

    Type: integer (>0)
    Values: -15, -14, -5, -4, -3, -2, -1, 0
    Default: 1

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/ISMEAR (revision 38241)
    """

    icharg: int | None = None
    """Initial charge density: 0 from the orbitals, 1 read CHGCAR, 2 superposition of
    atoms; 11 keeps CHGCAR fixed (bands, DOS).

    Values: 0, 1, 2, 4, 5
    Default: 2 if ISTART=0; 0 else

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/ICHARG (revision 37119)
    """

    nbands: int | None = None
    """Number of bands; raise it when empty states matter (optics, GW).

    Type: integer
    Default: a formula: see the wiki page

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/NBANDS (revision 31110)
    """

    nelect: float | None = None
    """Total number of electrons; another value than the neutral one charges the cell.

    Type: real
    Default: number of valence electrons

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/NELECT (revision 32552)
    """

    nelmin: int | None = None
    """Minimum number of electronic steps per ionic step.

    Type: integer
    Default: 2

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/NELMIN (revision 16120)
    """

    nelmdl: int | None = None
    """Non-self-consistent steps at the start; negative: only at the first ionic step.

    Type: integer
    Default: -12 if ISTART=0, INIWAV=1, and IALGO=48 or IALGO=50; 0 if WAVECAR is
    present; -5 else

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/NELMDL (revision 22877)
    """

    imix: int | None = None
    """Density mixing scheme (4: Pulay/Broyden).

    Values: 0, 1, 2, 4
    Default: 4

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/IMIX (revision 27203)
    """

    amix: float | None = None
    """Linear mixing parameter of the charge density.

    Type: real
    Default: 0.8 if ISPIN=1 and one uses US-PPs; 0.4 if ISPIN=2 and one uses US-PPs;
    0.4 if one uses PAW datasets

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/AMIX (revision 27038)
    """

    bmix: float | None = None
    """Cutoff wave vector of the Kerker mixing of the charge density.

    Type: real
    Default: 1.0

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/BMIX (revision 28223)
    """

    amix_mag: float | None = None
    """Linear mixing parameter of the magnetisation density.

    Type: real
    Default: 1.6

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/AMIX_MAG (revision 27042)
    """

    bmix_mag: float | None = None
    """Cutoff wave vector of the Kerker mixing of the magnetisation density.

    Type: real
    Default: 1.0

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/BMIX_MAG (revision 28224)
    """

    maxmix: int | None = None
    """Steps kept by the Broyden mixer; negative: the mixer restarts at every ionic
    step.

    Type: integer
    Default: -45

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/MAXMIX (revision 27068)
    """

    lmaxmix: int | None = None
    """Highest l of the one-centre PAW densities that are mixed and written to CHGCAR
    (4 for d, 6 for f elements).

    Type: integer
    Default: 2

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/LMAXMIX (revision 27290)
    """

    amin: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: min(0.1,AMIX,AMIX_MAG)

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/AMIN (revision 27037)
    """

    deper: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.3

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/DEPER (revision 26938)
    """

    ebreak: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: EDIFF/NBANDS/4

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/EBREAK (revision 16726)
    """

    efermi_nedos: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 21

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/EFERMI_NEDOS (revision 35851)
    """

    elph_fermi_nedos: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 501

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/ELPH_FERMI_NEDOS (revision 33096)
    """

    enini: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: ENCUT

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/ENINI (revision 26957)
    """

    ferdo: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/FERDO (revision 28538)
    """

    ferwe: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/FERWE (revision 32801)
    """

    ialgo: int | str | None = None
    """Not reviewed yet: see the wiki page.

    Values: -1, 2-4, 5-8, 15-18, 28, 38, 44-48, 53-58
    Default: 8 for VASP.4.4 and older; 38 else (if ALGO is not set)

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/IALGO (revision 29456)
    """

    inimix: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1, 2
    Default: 1

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/INIMIX (revision 27012)
    """

    iniwav: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1
    Default: 1

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/INIWAV (revision 32791)
    """

    isearch: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1
    Default: 0

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/ISEARCH (revision 34440)
    """

    kpoints_opt_mode: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1, 2
    Default: 1

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/KPOINTS_OPT_MODE (revision 32889)
    """

    ldiag: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE.

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/LDIAG (revision 27004)
    """

    lmixtau: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/LMIXTAU (revision 29384)
    """

    lsubrot: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .FALSE., .TRUE.
    Default: .FALSE.

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/LSUBROT (revision 16896)
    """

    mixpre: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1, 2, 3
    Default: 1

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/MIXPRE (revision 27064)
    """

    nrmm: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 4

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/NRMM (revision 27051)
    """

    plugins_occupancies: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .True., .False.
    Default: .False.

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/PLUGINS/OCCUPANCIES (revision 38159)
    """

    smearings: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array of length (2 * {{tag|nsw}})
    Default: not set

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/SMEARINGS (revision 32811)
    """

    time: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.4

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/TIME (revision 25497)
    """

    wc: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1000.

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/WC (revision 27059)
    """

    weimin: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.001 for IBRION≥0; 0 for IBRION=−1

    Block: Electronic minimization and mixing
    https://vasp.at/wiki/index.php/WEIMIN (revision 27056)
    """

    nelm: int | None = None
    """Maximum number of electronic steps per ionic step.

    Type: integer
    Default: 60

    Block: Loops or thresholds
    https://vasp.at/wiki/index.php/NELM (revision 25364)
    """

    ediff: float | None = None
    """Convergence threshold (eV) of the electronic loop: change of the total energy.

    Type: real
    Default: 10^{-4}

    Block: Loops or thresholds
    https://vasp.at/wiki/index.php/EDIFF (revision 32792)
    """

    ediffg: float | None = None
    """Stop criterion of the ionic loop: positive, change of energy (eV); negative,
    largest force (eV/Angstrom).

    Type: real
    Default: EDIFF×10

    Block: Loops or thresholds
    https://vasp.at/wiki/index.php/EDIFFG (revision 32794)
    """

    sigma: float | None = None
    """Width (eV) of the smearing of the occupations.

    Type: real
    Default: 0.2

    Block: Loops or thresholds
    https://vasp.at/wiki/index.php/SIGMA (revision 29259)
    """

    nfree: int | None = None
    """Steps remembered by the relaxation (IBRION = 1), or displacements per direction
    in finite differences (IBRION = 5, 6).

    Type: integer
    Default: 2 if IBRION=5 or 6; 0 else

    Block: Ionic relaxation
    https://vasp.at/wiki/index.php/NFREE (revision 38297)
    """

    efor: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 3 * NIONS * 0.0

    Block: Ionic relaxation
    https://vasp.at/wiki/index.php/EFOR (revision 27938)
    """

    iwavpr: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1, 2, 3, 10, 11, 12, 13
    Default: 12 if IBRION=0 (MD) and 11 (relaxation, on-the-fly machine learning
    MD); 0 else (static calculation)

    Block: Ionic relaxation
    https://vasp.at/wiki/index.php/IWAVPR (revision 28111)
    """

    lcorr: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE.

    Block: Ionic relaxation
    https://vasp.at/wiki/index.php/LCORR (revision 21819)
    """

    lrpaforce: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Ionic relaxation
    https://vasp.at/wiki/index.php/LRPAFORCE (revision 34943)
    """

    ibrion: int | None = None
    """How the ions move: -1 fixed, 0 molecular dynamics, 1 RMM-DIIS, 2 conjugate
    gradient, 3 damped MD, 5 to 8 phonons.

    Values: -1, 0, 1, 2, 3, 5, 6, 7, 8, 11, 12, 40, 44
    Default: -1 for NSW=−1 or 0; 0 else

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/IBRION (revision 37190)
    """

    mdalgo: int | None = None
    """Thermostat of the MD (IBRION = 0): 0 none, 1 Andersen, 2 Nose-Hoover, 3
    Langevin, 4 Nose-Hoover chains, 5 CSVR.

    Values: 0, 1, 2, 3, 4, 5, 11, 21, 13
    Default: 0

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/MDALGO (revision 32807)
    """

    isif: int | None = None
    """Whether the stress is computed and what moves: ions, cell shape, cell volume (2:
    ions; 3: ions, shape and volume).

    Values: 0, 1, 2, 3, 4, 5, 6, 7, 8
    Default: 0 for IBRION = 0 (molecular dynamics) or LHFCALC = .TRUE. (hybrid
    functionals); 2 else

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/ISIF (revision 34129)
    """

    potim: float | None = None
    """Time step (fs) of the MD; step width of the relaxations.

    Type: real
    Default: none, must be set if IBRION= 0 (MD); 0.5 if IBRION= 1, 2, and 3 (ionic
    relaxation), and 5 (up to VASP.4.6); 0.015 if IBRION=5, and 6 (as of VASP.5.1)

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/POTIM (revision 27209)
    """

    nsw: int | None = None
    """Maximum number of ionic steps (MD steps).

    Type: integer
    Default: 0

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/NSW (revision 33294)
    """

    nblock: int | None = None
    """Every NBLOCK ionic steps, the pair correlation function and the DOS are updated.

    Type: integer
    Default: 1

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/NBLOCK (revision 32796)
    """

    tebeg: float | None = None
    """Temperature (K) at the start of the MD.

    Type: real
    Default: 0

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/TEBEG (revision 32295)
    """

    teend: float | None = None
    """Temperature (K) at the end of the MD (default: TEBEG).

    Type: real
    Default: TEBEG

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/TEEND (revision 30093)
    """

    maxdis: float | None = None
    """Largest move (Angstrom) of an atom between two steps before the charge density
    is reset to atomic densities; 0: off.

    Type: real
    Default: 0.0 (switched off)

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/MAXDIS (revision 38251)
    """

    random_seed: int | None = None
    """Seed of the random-number generator (initial velocities, stochastic
    thermostats).

    Type: integer ([integer][integer])
    Default: based on the system clock

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/RANDOM_SEED (revision 37188)
    """

    apaco: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 10

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/APACO (revision 16360)
    """

    interactive: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/INTERACTIVE (revision 36973)
    """

    kblock: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: NSW

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/KBLOCK (revision 24216)
    """

    lattice_constraints: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical ([logical][logical])

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/LATTICE_CONSTRAINTS (revision 28162)
    """

    npaco: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 256

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/NPACO (revision 16356)
    """

    nsubsys: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer array

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/NSUBSYS (revision 16065)
    """

    psubsys: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/PSUBSYS (revision 16074)
    """

    tsubsys: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/TSUBSYS (revision 16096)
    """

    velocity: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .false.
    Since VASP 6.4.0

    Block: Molecular dynamics
    https://vasp.at/wiki/index.php/VELOCITY (revision 32707)
    """

    andersen_prob: float | None = None
    """Collision probability of the Andersen thermostat (MDALGO = 1).

    Type: real (0≤x≤1)
    Default: 0

    Block: Thermostats and ensembles
    https://vasp.at/wiki/index.php/ANDERSEN_PROB (revision 16018)
    """

    fmp_active: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: logical
    Default: NIONS * False

    Block: Thermostats and ensembles
    https://vasp.at/wiki/index.php/FMP_ACTIVE (revision 27496)
    """

    fmp_direction: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 1, 2, 3
    Default: 3

    Block: Thermostats and ensembles
    https://vasp.at/wiki/index.php/FMP_DIRECTION (revision 27503)
    """

    fmp_period: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: integer
    Default: 10

    Block: Thermostats and ensembles
    https://vasp.at/wiki/index.php/FMP_PERIOD (revision 27502)
    """

    fmp_snumber: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: integer
    Default: 10

    Block: Thermostats and ensembles
    https://vasp.at/wiki/index.php/FMP_SNUMBER (revision 27498)
    """

    fmp_swapnum: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: integer
    Default: 1

    Block: Thermostats and ensembles
    https://vasp.at/wiki/index.php/FMP_SWAPNUM (revision 27497)
    """

    nhc_nchains: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0

    Block: Thermostats and ensembles
    https://vasp.at/wiki/index.php/NHC_NCHAINS (revision 32337)
    """

    nhc_nrespa: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Thermostats and ensembles
    https://vasp.at/wiki/index.php/NHC_NRESPA (revision 32339)
    """

    nhc_ns: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer (1)
    Values: 3, 7
    Default: 1

    Block: Thermostats and ensembles
    https://vasp.at/wiki/index.php/NHC_NS (revision 32340)
    """

    smass: float | None = None
    """Mass of the Nose thermostat; -3: NVE, -2: velocities kept, -1: temperature
    rescaled every NBLOCK steps.

    Type: real (≥ 0)
    Values: -3, -2, -1
    Default: -3

    Block: Nose-Hoover
    https://vasp.at/wiki/index.php/SMASS (revision 32799)
    """

    value_max: list[float] | None = None
    """Upper limits of the monitored geometric parameters (VASP compiled with -Dtbdyn).

    Type: real array

    Block: Nose-Hoover
    https://vasp.at/wiki/index.php/VALUE_MAX (revision 16098)
    """

    value_min: list[float] | None = None
    """Lower limits of the monitored geometric parameters (VASP compiled with -Dtbdyn).

    Type: real array

    Block: Nose-Hoover
    https://vasp.at/wiki/index.php/VALUE_MIN (revision 16100)
    """

    langevin_gamma: list[float] | None = None
    """Langevin friction (1/ps) of the atoms, per species (MDALGO = 3).

    Type: real array
    Default: NTYP×0

    Block: Langevin
    https://vasp.at/wiki/index.php/LANGEVIN_GAMMA (revision 36570)
    """

    langevin_gamma_l: float | None = None
    """Langevin friction (1/ps) of the lattice, in Parrinello-Rahman NpT runs.

    Type: real
    Default: 0

    Block: Langevin
    https://vasp.at/wiki/index.php/LANGEVIN_GAMMA_L (revision 36572)
    """

    pmass: float | None = None
    """Fictitious mass (amu) of the lattice in Parrinello-Rahman NpT runs.

    Type: real
    Default: 1000

    Block: Langevin
    https://vasp.at/wiki/index.php/PMASS (revision 34227)
    """

    pstress: float | None = None
    """External pressure (kB): target of NpT runs and of cell relaxations.

    Type: real
    Default: 0

    Block: Langevin
    https://vasp.at/wiki/index.php/PSTRESS (revision 25988)
    """

    fbias_a: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/FBIAS_A (revision 29881)
    """

    fbias_d: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/FBIAS_D (revision 29882)
    """

    fbias_r0: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/FBIAS_R0 (revision 29883)
    """

    hills_bin: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: NSW

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/HILLS_BIN (revision 36172)
    """

    hills_h: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 10^{-3}

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/HILLS_H (revision 26679)
    """

    hills_w: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 10^{-3}

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/HILLS_W (revision 26681)
    """

    image_1: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: block construct
    Default: None

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/IMAGE_1 (revision 37294)
    """

    increm: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 0

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/INCREM (revision 26809)
    """

    lblueout: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/LBLUEOUT (revision 36167)
    """

    ltemper: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/LTEMPER (revision 33094)
    """

    ntemper: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 200

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/NTEMPER (revision 33095)
    """

    ofield_a: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/OFIELD_A (revision 26658)
    """

    ofield_kappa: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/OFIELD_KAPPA (revision 35868)
    """

    ofield_q6_far: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/OFIELD_Q6_FAR (revision 26662)
    """

    ofield_q6_near: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/OFIELD_Q6_NEAR (revision 26663)
    """

    scalee: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/SCALEE (revision 26796)
    """

    shakemaxiter: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1000

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/SHAKEMAXITER (revision 36165)
    """

    shaketol: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 10^{-5}

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/SHAKETOL (revision 36168)
    """

    shaketolsoft: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: SHAKETOL

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/SHAKETOLSOFT (revision 36166)
    """

    spring_k: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/SPRING_K (revision 29885)
    """

    spring_r0: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/SPRING_R0 (revision 29886)
    """

    spring_v0: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (array)
    Default: 0 for all coordinates with status=8 in ICONST.

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/SPRING_V0 (revision 29887)
    """

    tilambda: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: real
    Default: 0.0

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/TILAMBDA (revision 35579)
    """

    vcaimages: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: -1

    Block: Advanced MD sampling
    https://vasp.at/wiki/index.php/VCAIMAGES (revision 38173)
    """

    ml_lmlff: bool | None = None
    """Switch on VASP's machine-learned force fields.

    Type: logical
    Default: .FALSE.

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LMLFF (revision 22182)
    """

    ml_mode: str | None = None
    """What to do with the force field: train, select, refit, run, ...

    Values: train, select, refit, refitbayesian, run, delta, none
    Default: none
    Since VASP 6.4.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MODE (revision 38115)
    """

    ml_mconf: int | None = None
    """Maximum number of training structures kept in memory.

    Type: integer
    Default: see below

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MCONF (revision 20334)
    """

    ml_mb: int | None = None
    """Maximum number of local reference configurations (basis functions of the
    kernel).

    Type: integer
    Default: see below

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MB (revision 32824)
    """

    ml_rcut1: float | None = None
    """Cutoff radius (Angstrom) of the radial descriptor.

    Type: real
    Default: 8.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_RCUT1 (revision 20396)
    """

    ml_rcut2: float | None = None
    """Cutoff radius (Angstrom) of the angular descriptor.

    Type: real
    Default: 5.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_RCUT2 (revision 20385)
    """

    ml_ctifor: float | None = None
    """Threshold of the estimated force error above which training adds a
    first-principles step.

    Type: real
    Default: 0.002 if ML_CALGO = 0; 0.02 if ML_CALGO = 1

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_CTIFOR (revision 27675)
    """

    ml_wtoten: float | None = None
    """Weight of the energies in the fit.

    Type: real
    Default: 0.005 if ML_IWEIGHT=1; 1.0 otherwise

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_WTOTEN (revision 20743)
    """

    ml_wtifor: float | None = None
    """Weight of the forces in the fit.

    Type: real
    Default: 0.05 if ML_IWEIGHT=1; 1.0 otherwise

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_WTIFOR (revision 16662)
    """

    ml_wtsif: float | None = None
    """Weight of the stresses in the fit.

    Type: real
    Default: 5.0 if ML_IWEIGHT=1; 1.0 otherwise

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_WTSIF (revision 16664)
    """

    ml_afilt2: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.002

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_AFILT2 (revision 16596)
    """

    ml_calgo: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_CALGO (revision 27674)
    """

    ml_cdoub: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 4.0 for ML_MODE = select; 2.0 else

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_CDOUB (revision 32817)
    """

    ml_csig: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.4

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_CSIG (revision 25145)
    """

    ml_cslope: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.2

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_CSLOPE (revision 25143)
    """

    ml_cx: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_CX (revision 25140)
    """

    ml_desc_type: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0
    Since VASP 6.4.3

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_DESC_TYPE (revision 32859)
    """

    ml_eatom_ref: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 0.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_EATOM_REF (revision 32818)
    """

    ml_emppot_rcut: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_EMPPOT_RCUT (revision 34780)
    """

    ml_eps_low: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1E-11 for ML_MODE = SELECT, REFIT; 1E-9 else (vasp.6.3.0 default was
    1E-10, see comments below)

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_EPS_LOW (revision 20411)
    """

    ml_eps_reg: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1E-15

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_EPS_REG (revision 17769)
    """

    ml_estblock: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: ML_OUTBLOCK

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_ESTBLOCK (revision 36276)
    """

    ml_grace_model: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string
    Default: ./SavedModel

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_GRACE_MODEL (revision 35695)
    """

    ml_iafilt2: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 2

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_IAFILT2 (revision 18616)
    """

    ml_ialgo_linreg: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 4 if ML_MODE=refit; 1 otherwise

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_IALGO_LINREG (revision 31448)
    """

    ml_icouple: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer array

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_ICOUPLE (revision 16612)
    """

    ml_icriteria: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 3 if ML_MODE = SELECT and ML_CALGO = 0; 1 if ML_MODE and ML_CALGO = 0;
    0 if ML_CALGO = 1

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_ICRITERIA (revision 36300)
    """

    ml_ireg: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 2

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_IREG (revision 16615)
    """

    ml_iscale_toten: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 2

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_ISCALE_TOTEN (revision 32823)
    """

    ml_istart: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_ISTART (revision 22174)
    """

    ml_iweight: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 3

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_IWEIGHT (revision 31943)
    """

    ml_lafilt2: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE.

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LAFILT2 (revision 16620)
    """

    ml_lbasis_discard: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE.

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LBASIS_DISCARD (revision 26476)
    """

    ml_lcouple: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE. if ML_LEMPPOT=.TRUE.; .FALSE. otherwise

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LCOUPLE (revision 35686)
    """

    ml_leatom: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LEATOM (revision 16624)
    """

    ml_lemppot: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LEMPPOT (revision 34754)
    """

    ml_lerr: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE.

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LERR (revision 22227)
    """

    ml_lfast: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE. for ML_MODE = refit; .FALSE. else

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LFAST (revision 32849)
    """

    ml_lheat: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LHEAT (revision 17626)
    """

    ml_lib: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE. if compiled with VASPml library (precompiler flag -Dlibvaspml);
    .FALSE. else

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LIB (revision 29884)
    """

    ml_lmax2: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 3 for ML_LAFILT2 = .TRUE.; 6 else

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LMAX2 (revision 20377)
    """

    ml_lsparsdes: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.
    Since VASP 6.4.3

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LSPARSDES (revision 26031)
    """

    ml_luse_names: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_LUSE_NAMES (revision 26028)
    """

    ml_mb_min: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 3
    Since VASP 6.4.3

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MB_MIN (revision 32857)
    """

    ml_mconf_new: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 5

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MCONF_NEW (revision 32822)
    """

    ml_mhis: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 10

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MHIS (revision 25142)
    """

    ml_mopot_dm: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MOPOT_DM (revision 35109)
    """

    ml_mopot_ijm: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer array
    Default: none

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MOPOT_IJM (revision 35137)
    """

    ml_mopot_nm: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MOPOT_NM (revision 35107)
    """

    ml_mopot_rkm: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MOPOT_RKM (revision 35111)
    """

    ml_mopot_rm: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MOPOT_RM (revision 35110)
    """

    ml_mrb1: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 12

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MRB1 (revision 20374)
    """

    ml_mrb2: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 8

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_MRB2 (revision 20008)
    """

    ml_natom_coupled: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_NATOM_COUPLED (revision 16643)
    """

    ml_ncshmem: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: komplex see below VASP.6.6.0 or higher; Number of available ranks per
    computational node else

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_NCSHMEM (revision 35190)
    """

    ml_nhyp: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 4

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_NHYP (revision 16644)
    """

    ml_nmdint: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1 for ML_MODE = SELECT; 10 else

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_NMDINT (revision 22750)
    """

    ml_nrank_sparsdes: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 5
    Since VASP 6.4.3

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_NRANK_SPARSDES (revision 24474)
    """

    ml_outblock: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1 if 0<=VCAIMAGES<=1 and ML_LMLFF=.FALSE. in one of the two images; 10
    else
    Since VASP 6.4.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_OUTBLOCK (revision 35213)
    """

    ml_output_mode: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0 if ML_MODE = run; 1 else
    Since VASP 6.4.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_OUTPUT_MODE (revision 32851)
    """

    ml_rcouple: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.0 if ML_LEMPPOT=.TRUE.; 1.0 otherwise

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_RCOUPLE (revision 35325)
    """

    ml_rdes_sparsdes: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.5
    Since VASP 6.4.3

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_RDES_SPARSDES (revision 24473)
    """

    ml_sclc_ctifor: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.6

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_SCLC_CTIFOR (revision 25148)
    """

    ml_sigv0: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_SIGV0 (revision 20553)
    """

    ml_sigw0: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1E-7 for ML_MODE = REFIT; 1.0 else

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_SIGW0 (revision 26081)
    """

    ml_sion1: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.5

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_SION1 (revision 16658)
    """

    ml_sion2: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: ML_SION1

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_SION2 (revision 16660)
    """

    ml_srpot_b0: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_SRPOT_B0 (revision 35546)
    """

    ml_srpot_n0: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 10

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_SRPOT_N0 (revision 35548)
    """

    ml_srpot_s0: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 2.0

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_SRPOT_S0 (revision 35547)
    """

    ml_type: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: kernel, vasp, grace
    Default: kernel

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_TYPE (revision 35694)
    """

    ml_w1: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.1

    Block: Machine Learning
    https://vasp.at/wiki/index.php/ML_W1 (revision 16661)
    """

    images: int | None = None
    """Number of images of a nudged elastic band run (folders 01, 02, ...).

    Type: integer
    Default: 0

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/IMAGES (revision 37269)
    """

    spring: int | None = None
    """Spring constant between images (eV/Angstrom^2); negative: nudged elastic band.

    Type: integer
    Default: -5

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/SPRING (revision 27428)
    """

    dimer_dist: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.01

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/DIMER_DIST (revision 22488)
    """

    findiff: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/FINDIFF (revision 22767)
    """

    irc_delta0: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: real
    Default: 0.0015

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/IRC_DELTA0 (revision 22773)
    """

    irc_direction: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: -1, 1
    Default: 1

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/IRC_DIRECTION (revision 22768)
    """

    irc_maxstep: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: real
    Default: 3.000

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/IRC_MAXSTEP (revision 22783)
    """

    irc_minstep: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: real
    Default: 0.0250

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/IRC_MINSTEP (revision 22781)
    """

    irc_stop: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: integer
    Default: 20

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/IRC_STOP (revision 22772)
    """

    irc_vnorm0: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: real
    Default: 0.002

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/IRC_VNORM0 (revision 22785)
    """

    minrot: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.01

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/MINROT (revision 22490)
    """

    step_max: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.1

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/STEP_MAX (revision 22491)
    """

    step_size: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.01

    Block: Transition states (NEB, dimer)
    https://vasp.at/wiki/index.php/STEP_SIZE (revision 22492)
    """

    checkpoint_fd: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: CONTINUE, RESET, NONE, SINGLE
    Default: RESET

    Block: Phonons
    https://vasp.at/wiki/index.php/CHECKPOINT_FD (revision 34625)
    """

    lphon_dispersion: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.
    Since VASP 6.3.2

    Block: Phonons
    https://vasp.at/wiki/index.php/LPHON_DISPERSION (revision 18395)
    """

    lphon_polar: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.
    Since VASP 6.3.2

    Block: Phonons
    https://vasp.at/wiki/index.php/LPHON_POLAR (revision 27678)
    """

    lphon_read_force_constants: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.
    Since VASP 6.4.0

    Block: Phonons
    https://vasp.at/wiki/index.php/LPHON_READ_FORCE_CONSTANTS (revision 18945)
    """

    phon_born_charges: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: 3x3xnions real
    Default: None
    Since VASP 6.3.2

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_BORN_CHARGES (revision 22584)
    """

    phon_dielectric: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: 3x3 real
    Default: None
    Since VASP 6.3.2

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_DIELECTRIC (revision 22583)
    """

    phon_dos: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1, 2
    Default: 0
    Since VASP 6.4.0

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_DOS (revision 18804)
    """

    phon_g_cutoff: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 8.0
    Since VASP 6.3.2

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_G_CUTOFF (revision 22585)
    """

    phon_lbose: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE.

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_LBOSE (revision 33380)
    """

    phon_lmc: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_LMC (revision 33382)
    """

    phon_nedos: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 2000
    Since VASP 6.4.0

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_NEDOS (revision 24233)
    """

    phon_nstruct: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: none

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_NSTRUCT (revision 33381)
    """

    phon_nwrite: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1
    Since VASP 6.3.2

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_NWRITE (revision 22586)
    """

    phon_sigma: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.0005 eV
    Since VASP 6.4.0

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_SIGMA (revision 24232)
    """

    phon_tlist: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: none

    Block: Phonons
    https://vasp.at/wiki/index.php/PHON_TLIST (revision 33379)
    """

    lorbit: int | None = None
    """Projected DOS and PROCAR: 10 to 12 use the PAW spheres (11: lm-resolved), 0 to 2
    need RWIGS.

    Values: 0, 1, 2, 5, 10, 11, 12
    Default: 0

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/LORBIT (revision 37170)
    """

    nedos: int | None = None
    """Number of points of the DOS (and dielectric function) energy grid.

    Type: integer
    Default: 301

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/NEDOS (revision 27011)
    """

    emin: float | None = None
    """Lower bound (eV) of the energy range of the DOS.

    Type: real
    Default: lowest KS eigenvalue - \\Delta

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/EMIN (revision 26951)
    """

    emax: float | None = None
    """Upper bound (eV) of the energy range of the DOS.

    Type: real
    Default: highest KS eigenvalue + \\Delta

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/EMAX (revision 26949)
    """

    rwigs: list[float] | None = None
    """Wigner-Seitz radius (Angstrom) per species, for the projections when LORBIT <
    10.

    Type: real array
    Default: -1

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/RWIGS (revision 27061)
    """

    bandgap: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: COMPACT, WEIGHT, KPOINT
    Default: COMPACT

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/BANDGAP (revision 37606)
    """

    efermi: float | str | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Values: MIDGAP, LEGACY
    Default: LEGACY

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/EFERMI (revision 32630)
    """

    ldmatrix: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/LDMATRIX (revision 37380)
    """

    lwrt_augmented_density: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE.

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/LWRT_AUGMENTED_DENSITY (revision 34639)
    """

    wrt_density: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: string
    Default: None

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/WRT_DENSITY (revision 37791)
    """

    wrt_potential: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: string
    Default: None

    Block: Density of states and bands
    https://vasp.at/wiki/index.php/WRT_POTENTIAL (revision 37891)
    """

    lepsilon: bool | None = None
    """Static dielectric tensor, Born effective charges and piezoelectric tensor by
    perturbation theory.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/LEPSILON (revision 34646)
    """

    loptics: bool | None = None
    """Frequency-dependent dielectric function after the ground state (needs extra
    empty bands).

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/LOPTICS (revision 31076)
    """

    cshift: float | None = None
    """Complex shift (eV) broadening the dielectric function in the Kramers-Kronig
    transformation.

    Type: real
    Default: 0.1 for LOPTICS; OMEGAMAX*1.3 / max(NOMEGA,40) for GW calculations; 0.1
    for BSE calculations/Casida TDDFT calculations; 0.1 for Time Evolution TDDFT
    calculations

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/CSHIFT (revision 26978)
    """

    deg_threshold: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: a formula: see the wiki page

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/DEG_THRESHOLD (revision 36280)
    """

    efield_pead: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 3*0.01 if LCALCEPS=.TRUE.; 3*0.0 else

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/EFIELD_PEAD (revision 33129)
    """

    igpar: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 1, 2, 3

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/IGPAR (revision 31520)
    """

    ipead: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 1, 2, 3, 4
    Default: 4

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/IPEAD (revision 19210)
    """

    lberry: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/LBERRY (revision 38339)
    """

    lcalceps: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/LCALCEPS (revision 33371)
    """

    lcalcpol: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/LCALCPOL (revision 31524)
    """

    lnabla: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/LNABLA (revision 18255)
    """

    lpead: bool | str | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE
    Default: .FALSE.

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/LPEAD (revision 27977)
    """

    lrpa: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/LRPA (revision 25292)
    """

    nppstr: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer

    Block: Linear response and dielectric
    https://vasp.at/wiki/index.php/NPPSTR (revision 31526)
    """

    elph_decompose: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string
    Default: VDPR

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_DECOMPOSE (revision 33076)
    """

    elph_driver: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: el, mels
    Default: el

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_DRIVER (revision 37379)
    """

    elph_ignore_imag_phonons: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_IGNORE_IMAG_PHONONS (revision 32872)
    """

    elph_ismear: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer (>0)
    Values: -15, -14, -5, -4, -1, 0
    Default: 0

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_ISMEAR (revision 32980)
    """

    elph_kpar: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: number of MPI ranks / NCORE

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_KPAR (revision 38349)
    """

    elph_kspacing: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.5

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_KSPACING (revision 27920)
    """

    elph_lr: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_LR (revision 32879)
    """

    elph_mode: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_MODE (revision 32938)
    """

    elph_nbands: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: NBANDS

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_NBANDS (revision 31108)
    """

    elph_nbands_sum: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer array
    Default: ELPH_NBANDS

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_NBANDS_SUM (revision 32868)
    """

    elph_pot_fft_mesh: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real real real

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_POT_FFT_MESH (revision 29446)
    """

    elph_pot_generate: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: False

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_POT_GENERATE (revision 32886)
    """

    elph_pot_lattice: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: 3x3 real

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_POT_LATTICE (revision 32887)
    """

    elph_prepare: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_PREPARE (revision 32888)
    """

    elph_run: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .false.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_RUN (revision 32867)
    """

    elph_scattering_approx: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string
    Default: SERTA MRTA_LAMBDA

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SCATTERING_APPROX (revision 32864)
    """

    elph_selfen_band_start: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_BAND_START (revision 27930)
    """

    elph_selfen_band_start_kp: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_BAND_START_KP (revision 37523)
    """

    elph_selfen_band_stop: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: ELPH_NBANDS

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_BAND_STOP (revision 27931)
    """

    elph_selfen_band_stop_kp: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_BAND_STOP_KP (revision 37524)
    """

    elph_selfen_broad_tol: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1e-6

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_BROAD_TOL (revision 32935)
    """

    elph_selfen_carrier_den: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 0.0

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_CARRIER_DEN (revision 32873)
    """

    elph_selfen_carrier_den_range: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_CARRIER_DEN_RANGE (revision 34575)
    """

    elph_selfen_carrier_per_cell: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 0.0

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_CARRIER_PER_CELL (revision 32875)
    """

    elph_selfen_delta: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 0.01

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_DELTA (revision 37526)
    """

    elph_selfen_dw: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_DW (revision 27935)
    """

    elph_selfen_energy_window: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real, real
    Default: 0.0 0.0

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_ENERGY_WINDOW (revision 32913)
    """

    elph_selfen_fan: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_FAN (revision 27936)
    """

    elph_selfen_gaps: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_GAPS (revision 33009)
    """

    elph_selfen_g_skip: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_G_SKIP (revision 32738)
    """

    elph_selfen_ikpt: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: All k-points

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_IKPT (revision 27939)
    """

    elph_selfen_imag_skip: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_IMAG_SKIP (revision 32992)
    """

    elph_selfen_kpts: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: All k-points

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_KPTS (revision 27940)
    """

    elph_selfen_mu: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 0.0

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_MU (revision 32878)
    """

    elph_selfen_mu_range: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_MU_RANGE (revision 32909)
    """

    elph_selfen_nw: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_NW (revision 32869)
    """

    elph_selfen_static: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_STATIC (revision 27951)
    """

    elph_selfen_temps: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: 0 100 200 300 400 500

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_TEMPS (revision 32626)
    """

    elph_selfen_temps_range: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_TEMPS_RANGE (revision 32911)
    """

    elph_selfen_wrange: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_SELFEN_WRANGE (revision 27949)
    """

    elph_transport: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_TRANSPORT (revision 32891)
    """

    elph_transport_dfermi_tol: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1e-6

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_TRANSPORT_DFERMI_TOL (revision 32753)
    """

    elph_transport_driver: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 2

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_TRANSPORT_DRIVER (revision 32881)
    """

    elph_transport_emax: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_TRANSPORT_EMAX (revision 27945)
    """

    elph_transport_emax_plot: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: a formula: see the wiki page

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_TRANSPORT_EMAX_PLOT (revision 32962)
    """

    elph_transport_emin: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_TRANSPORT_EMIN (revision 27944)
    """

    elph_transport_emin_plot: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: a formula: see the wiki page

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_TRANSPORT_EMIN_PLOT (revision 32961)
    """

    elph_transport_nedos_plot: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_TRANSPORT_NEDOS_PLOT (revision 32965)
    """

    elph_useblas: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_USEBLAS (revision 32880)
    """

    elph_userecip: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_USERECIP (revision 37252)
    """

    elph_wf_cache_mb: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: real
    Default: 1000

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_WF_CACHE_MB (revision 37241)
    """

    elph_wf_cache_prefill: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: logical
    Default: .TRUE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_WF_CACHE_PREFILL (revision 37222)
    """

    elph_wf_comm_opt: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_WF_COMM_OPT (revision 32914)
    """

    elph_wf_redistribute: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_WF_REDISTRIBUTE (revision 32991)
    """

    elph_write_hdf5vel: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_WRITE_HDF5VEL (revision 31230)
    """

    elph_write_textvel: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ELPH_WRITE_TEXTVEL (revision 31231)
    """

    encutlr: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 50 eV

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/ENCUTLR (revision 27959)
    """

    ifc_asr: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/IFC_ASR (revision 32876)
    """

    ifc_lr: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/IFC_LR (revision 32877)
    """

    transport_nedos: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 501

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/TRANSPORT_NEDOS (revision 32984)
    """

    transport_relaxation_time: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1E-14

    Block: Electron-phonon
    https://vasp.at/wiki/index.php/TRANSPORT_RELAXATION_TIME (revision 32865)
    """

    dq: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.001

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/DQ (revision 29599)
    """

    ichibare: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 1, 2, 3
    Default: 1

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/ICHIBARE (revision 29603)
    """

    inmrprint: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: -1, 0, 1
    Default: 0
    Since VASP 6.6.0

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/INMRPRINT (revision 34243)
    """

    lbone: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LBONE (revision 29600)
    """

    lchimag: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LCHIMAG (revision 37785)
    """

    lefg: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LEFG (revision 30743)
    """

    lhyperfine: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.
    Since VASP 5.3.2

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LHYPERFINE (revision 37371)
    """

    llraug: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LLRAUG (revision 29602)
    """

    lnicsall: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LNICSALL (revision 34599)
    """

    lnmrcar: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LNMRCAR (revision 34760)
    """

    lnmrleg: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LNMRLEG (revision 34241)
    """

    lnmrshield: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LNMRSHIELD (revision 34600)
    """

    lposnics: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE. if POSNICS file is present.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LPOSNICS (revision 34598)
    """

    lvgvappl: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LVGVAPPL (revision 29601)
    """

    lvgvcalc: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/LVGVCALC (revision 29604)
    """

    ngyromag: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: NTYP*1.0

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/NGYROMAG (revision 30749)
    """

    nics: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: not given by the wiki

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/NICS (revision 34570)
    """

    nmrcar_magres: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: not given by the wiki

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/NMRCAR.magres (revision 34765)
    """

    nucind: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/NUCIND (revision 34906)
    """

    posnics: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: not given by the wiki

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/POSNICS (revision 34574)
    """

    quad_efg: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array
    Default: NTYP*1.0

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/QUAD_EFG (revision 30853)
    """

    wrt_nmrcur: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1, 2, 3, 4
    Default: 0

    Block: NMR and EFG
    https://vasp.at/wiki/index.php/WRT_NMRCUR (revision 35862)
    """

    ch_amplification: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.0

    Block: Core-level spectroscopy (XAS)
    https://vasp.at/wiki/index.php/CH_AMPLIFICATION (revision 30083)
    """

    ch_lspec: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Core-level spectroscopy (XAS)
    https://vasp.at/wiki/index.php/CH_LSPEC (revision 28405)
    """

    ch_nedos: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1000

    Block: Core-level spectroscopy (XAS)
    https://vasp.at/wiki/index.php/CH_NEDOS (revision 28410)
    """

    ch_sigma: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.3

    Block: Core-level spectroscopy (XAS)
    https://vasp.at/wiki/index.php/CH_SIGMA (revision 28409)
    """

    cll: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0

    Block: Core-level spectroscopy (XAS)
    https://vasp.at/wiki/index.php/CLL (revision 28648)
    """

    cln: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Core-level spectroscopy (XAS)
    https://vasp.at/wiki/index.php/CLN (revision 36617)
    """

    clnt: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: Core-level spectroscopy (XAS)
    https://vasp.at/wiki/index.php/CLNT (revision 28291)
    """

    clz: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0

    Block: Core-level spectroscopy (XAS)
    https://vasp.at/wiki/index.php/CLZ (revision 28435)
    """

    icorelevel: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1, 2
    Default: 0

    Block: Core-level spectroscopy (XAS)
    https://vasp.at/wiki/index.php/ICORELEVEL (revision 31344)
    """

    cutoff_mu: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (( [real] ))
    Default: 0.8 * Fermi level of a system with NUM_WANN orbitals occupied

    Block: Wannier functions
    https://vasp.at/wiki/index.php/CUTOFF_MU (revision 32845)
    """

    cutoff_sigma: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real (( [real] ))
    Default: 0.1

    Block: Wannier functions
    https://vasp.at/wiki/index.php/CUTOFF_SIGMA (revision 32844)
    """

    cutoff_type: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: erfc, gaussian, fermi, num_wann
    Default: erfc

    Block: Wannier functions
    https://vasp.at/wiki/index.php/CUTOFF_TYPE (revision 32843)
    """

    k_multiply: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer array
    Default: -1 -1 -1 if not set in INCAR

    Block: Wannier functions
    https://vasp.at/wiki/index.php/K_MULTIPLY (revision 35907)
    """

    ldownsample: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Wannier functions
    https://vasp.at/wiki/index.php/LDOWNSAMPLE (revision 35909)
    """

    lscdm: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Wannier functions
    https://vasp.at/wiki/index.php/LSCDM (revision 23559)
    """

    lwannier90: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Wannier functions
    https://vasp.at/wiki/index.php/LWANNIER90 (revision 30237)
    """

    lwannier90_run: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Wannier functions
    https://vasp.at/wiki/index.php/LWANNIER90_RUN (revision 35704)
    """

    lwrite_mmn_amn: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .TRUE. if LWANNIER90=.TRUE.; .FALSE. otherwise

    Block: Wannier functions
    https://vasp.at/wiki/index.php/LWRITE_MMN_AMN (revision 18095)
    """

    lwrite_unk: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Wannier functions
    https://vasp.at/wiki/index.php/LWRITE_UNK (revision 18096)
    """

    lwrite_wanproj: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Wannier functions
    https://vasp.at/wiki/index.php/LWRITE_WANPROJ (revision 30240)
    """

    num_wann: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: NBANDS

    Block: Wannier functions
    https://vasp.at/wiki/index.php/NUM_WANN (revision 30236)
    """

    wannier90_win: str | None = None
    """Not reviewed yet: see the wiki page.

    Type: string
    Default: None

    Block: Wannier functions
    https://vasp.at/wiki/index.php/WANNIER90_WIN (revision 22341)
    """

    encutgw: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 2/3 ENCUT

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/ENCUTGW (revision 20307)
    """

    encutgwsoft: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: ENCUTGW\\times 0.8 for ALGO=ACFDT; ENCUTGW\\times 0.8 as of VASP.6.3;
    ENCUTGW else

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/ENCUTGWSOFT (revision 26011)
    """

    estop: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0.05

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/ESTOP (revision 35882)
    """

    evenonlygw: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/EVENONLYGW (revision 18000)
    """

    iall_in_one: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1 for LALL_IN_ONE=.TRUE. or NBANDS<0; -1 for LALL_IN_ONE=.FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/IALL_IN_ONE (revision 24267)
    """

    lall_in_one: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .FALSE., .TRUE.
    Default: .FALSE. for NBANDS>0; .TRUE. for NBANDS<0

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LALL_IN_ONE (revision 24254)
    """

    ldisentangled: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LDISENTANGLED (revision 35237)
    """

    lfinite_temperature: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LFINITE_TEMPERATURE (revision 24255)
    """

    lfockstd: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: False

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LFOCKSTD (revision 37848)
    """

    lmp2lt: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .FALSE., .TRUE.
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LMP2LT (revision 24259)
    """

    lsck: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LSCK (revision 35875)
    """

    lscrpa: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LSCRPA (revision 35660)
    """

    lselfenergy: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LSELFENERGY (revision 32808)
    """

    lsingles: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LSINGLES (revision 24262)
    """

    lsmp2lt: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .FALSE., .TRUE.
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LSMP2LT (revision 24263)
    """

    lspectral: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .FALSE., .TRUE.
    Default: .TRUE. if NOMEGA>2

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LSPECTRAL (revision 18018)
    """

    lspectralgw: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .FALSE., .TRUE.
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LSPECTRALGW (revision 18019)
    """

    ltwo_centre: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LTWO_CENTRE (revision 36302)
    """

    lweighted: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/LWEIGHTED (revision 35238)
    """

    maxmem: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 2800 (VASP.5.4.4. and older), automatically set as of VASP.6

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/MAXMEM (revision 24269)
    """

    msdgw_f: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: -1

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/MSDGW_F (revision 36380)
    """

    naturalo: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0; for low scaling GW type calculations the default is 4

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/NATURALO (revision 27413)
    """

    nbandsexact: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1 for LALL_IN_ONE=.FALSE.; maximum number of plane waves for
    LALL_IN_ONE=.TRUE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/NBANDSEXACT (revision 24272)
    """

    nbandsgw: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: twice the number of occupied states

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/NBANDSGW (revision 18031)
    """

    nbands_wave: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: NBANDSGW for LALL_IN_ONE=.TRUE. and NBANDS<1; NBANDS for
    LALL_IN_ONE=.TRUE. and NBANDS>0; NBANDSEXACT for LALL_IN_ONE=.FALSE. and
    NBANDS<1; NBANDS for LALL_IN_ONE=.FALSE. and NBANDS>0

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/NBANDS_WAVE (revision 24555)
    """

    ncrpa_bands: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer array

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/NCRPA_BANDS (revision 35239)
    """

    nelmgw: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 1

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/NELMGW (revision 26712)
    """

    nomega: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 100 for GW calculations; 12 for ACFDT calculations

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/NOMEGA (revision 33377)
    """

    nomegar: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: NOMEGA for GW calculations; 0 for ACFDT calculations

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/NOMEGAR (revision 16970)
    """

    nstorb: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/NSTORB (revision 35870)
    """

    oddonlygw: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/ODDONLYGW (revision 18044)
    """

    omegamax: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: outermost node in dielectric function \\epsilon(\\omega)/1.3

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/OMEGAMAX (revision 31075)
    """

    omegamin: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: minimum transition energy (0.05 for metals)

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/OMEGAMIN (revision 18046)
    """

    omegatl: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 10 \\times outermost node in dielectric function \\epsilon(\\omega)

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/OMEGATL (revision 18047)
    """

    vcutoff: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 1.1 ENCUTGW

    Block: GW, RPA and MP2
    https://vasp.at/wiki/index.php/VCUTOFF (revision 30233)
    """

    antires: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1, 2
    Default: 0

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/ANTIRES (revision 15891)
    """

    bseelectron: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/BSEELECTRON (revision 24373)
    """

    bsehole: list[float] | None = None
    """Not reviewed yet: see the wiki page.

    Type: real array

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/BSEHOLE (revision 24372)
    """

    bseprec: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: Low, Medium, High, Accurate
    Default: Medium

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/BSEPREC (revision 31968)
    """

    ibse: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 0, 1, 2, 3
    Default: 2

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/IBSE (revision 37229)
    """

    iepsilon: int | None = None
    """Not reviewed yet: see the wiki page.

    Values: 1, 2, 3, 4

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/IEPSILON (revision 15949)
    """

    kpoint_bse: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer ((optionally [integer],[integer],[integer]))

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/KPOINT_BSE (revision 36381)
    """

    ladder: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .NOT. LRPA

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/LADDER (revision 33016)
    """

    lanczosthr: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 10^{-3}

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/LANCZOSTHR (revision 31823)
    """

    lfxc: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/LFXC (revision 37075)
    """

    lhartree: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE.

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/LHARTREE (revision 33015)
    """

    ltriplet: bool | None = None
    """Not reviewed yet: see the wiki page.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/LTRIPLET (revision 22325)
    """

    nbandso: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: number of occupied orbitals

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/NBANDSO (revision 17869)
    """

    nbandsv: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/NBANDSV (revision 17873)
    """

    nbseblocko: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/NBSEBLOCKO (revision 27485)
    """

    nbseblockv: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/NBSEBLOCKV (revision 27481)
    """

    nbseeig: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/NBSEEIG (revision 26034)
    """

    nomega_dump: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/NOMEGA_DUMP (revision 30229)
    """

    scissor: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real
    Default: 0

    Block: BSE and optical spectra
    https://vasp.at/wiki/index.php/SCISSOR (revision 25097)
    """

    ncore: int | None = None
    """Number of MPI ranks sharing the work on one band.

    Type: integer
    Default: 1

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/NCORE (revision 34976)
    """

    kpar: int | None = None
    """Number of groups of k-points treated in parallel.

    Type: integer
    Default: 1
    Since VASP 5.3.2

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/KPAR (revision 36272)
    """

    npar: int | None = None
    """Number of bands treated in parallel; older form of NCORE (set only one of them).

    Type: integer
    Default: available ranks

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/NPAR (revision 34975)
    """

    nsim: int | None = None
    """Number of bands optimised together by RMM-DIIS (blocking).

    Type: integer
    Default: 4

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/NSIM (revision 32108)
    """

    lplane: bool | None = None
    """Plane-wise distribution of the real-space data, to reduce communication.

    Type: logical
    Default: .TRUE.

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/LPLANE (revision 16867)
    """

    lasync: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/LASYNC (revision 17936)
    """

    lscaaware: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE. if VASP is compiled with scaLAPACK support (precompiler flag
    -DscaLAPACK); .FALSE. otherwise

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/LSCAAWARE (revision 16870)
    """

    lscalapack: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE. if VASP is compiled with scaLAPACK support (precompiler flag
    -DscaLAPACK); .FALSE. otherwise

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/LSCALAPACK (revision 16871)
    """

    lscalu: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/LSCALU (revision 16874)
    """

    lusenccl: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .TRUE.

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/LUSENCCL (revision 18490)
    """

    nblk: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: -1 VASP.4.6; 256 in VASP.5.2, if dfast

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/NBLK (revision 16937)
    """

    nblock_fock: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 64 CPU build; 32 GPU build (OpenACC/OpenMP offload)); OMP_NUM_THREADS
    CPU build that is compiled with OpenMP support and threading is active
    (OMP_NUM_THREADS > 1)

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/NBLOCK_FOCK (revision 35690)
    """

    ncore_in_image1: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: 0

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/NCORE_IN_IMAGE1 (revision 26797)
    """

    nomegapar: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: NOMEGA used in low scaling GW and RPA/ACFDT calculations.

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/NOMEGAPAR (revision 24276)
    """

    ntaupar: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer
    Default: depends on MAXMEM used in low scaling GW and RPA/ACFDT calculations.

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/NTAUPAR (revision 24279)
    """

    pflat: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/PFLAT (revision 16988)
    """

    plevel: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/PLEVEL (revision 27063)
    """

    proutine: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/PROUTINE (revision 16992)
    """

    pthreshold: float | None = None
    """Not reviewed yet: see the wiki page.

    Type: real

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/PTHRESHOLD (revision 16993)
    """

    stop_on: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: Error, Alert
    Default: Error

    Block: Parallelisation and efficiency
    https://vasp.at/wiki/index.php/STOP_ON (revision 27225)
    """

    lcharg: bool | None = None
    """Write CHGCAR and CHG at the end.

    Type: logical
    Default: .True.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LCHARG (revision 37108)
    """

    lwave: bool | None = None
    """Write WAVECAR at the end.

    Type: logical
    Default: .TRUE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LWAVE (revision 37111)
    """

    lvtot: bool | None = None
    """Write the total local potential to LOCPOT.

    Type: logical
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LVTOT (revision 27052)
    """

    lvhar: bool | None = None
    """Write the ionic plus Hartree potential to LOCPOT (work functions).

    Type: logical
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LVHAR (revision 24756)
    """

    laechg: bool | None = None
    """Write the all-electron charge density (AECCAR0, AECCAR1, AECCAR2; for Bader
    analysis).

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LAECHG (revision 27070)
    """

    lelf: bool | None = None
    """Write the electron localisation function to ELFCAR.

    Values: .TRUE., .FALSE.
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LELF (revision 38346)
    """

    nwrite: int | None = None
    """How much is written to OUTCAR (0: least, 4: most).

    Values: 0, 1, 2, 3, 4
    Default: 2

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/NWRITE (revision 38316)
    """

    lsynch5: bool | None = None
    """Keep vaspout.h5 synchronised while VASP runs (to read it during the run).

    Type: logical
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LSYNCH5 (revision 27700)
    """

    lwaveh5: bool | None = None
    """Write the wavefunctions to vaspwave.h5 at the end (HDF5 build of VASP).

    Type: logical
    Default: LH5

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LWAVEH5 (revision 37115)
    """

    eint: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: real1, real1 ([real2])
    Default: not set

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/EINT (revision 27582)
    """

    iband: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer array
    Default: not set

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/IBAND (revision 27580)
    """

    kpuse: list[int] | None = None
    """Not reviewed yet: see the wiki page.

    Type: integer array
    Default: not set

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/KPUSE (revision 27583)
    """

    lchargh5: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: LH5

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LCHARGH5 (revision 37114)
    """

    lh5: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LH5 (revision 37113)
    """

    locproj: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: : :
    Default: None

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LOCPROJ (revision 26048)
    """

    lpard: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LPARD (revision 27579)
    """

    lpardh5: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LPARDH5 (revision 31720)
    """

    lsepb: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LSEPB (revision 32810)
    """

    lsepk: bool | None = None
    """Not reviewed yet: see the wiki page.

    Type: logical
    Default: .FALSE.

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/LSEPK (revision 32854)
    """

    nbmod: int | None = None
    """Not reviewed yet: see the wiki page.

    Type: positive integer
    Values: -3, -2, -1, 0
    Default: n if IBAND is set and contains n values; -2 if EINT is set and IBAND is
    not set; -1 if neither EINT nor IBAND are set

    Block: Charge density and output files
    https://vasp.at/wiki/index.php/NBMOD (revision 27581)
    """

    plugins_structure: bool | None = None
    """Call the structure Python plugin at every ionic step.

    Values: .True., .False.
    Default: .False.

    Block: Python plugins
    https://vasp.at/wiki/index.php/PLUGINS/STRUCTURE (revision 34751)
    """

    plugins_force_and_stress: bool | None = None
    """Call the force and stress Python plugin at every ionic step.

    Values: .True., .False.
    Default: .False.

    Block: Python plugins
    https://vasp.at/wiki/index.php/PLUGINS/FORCE_AND_STRESS (revision 34748)
    """

    plugins_local_potential: bool | None = None
    """Call the local potential Python plugin at every electronic step.

    Values: .True., .False.
    Default: .False.

    Block: Python plugins
    https://vasp.at/wiki/index.php/PLUGINS/LOCAL_POTENTIAL (revision 34749)
    """

    plugins_machine_learning: bool | None = None
    """Call the machine learning Python plugin at every ionic step.

    Values: .True., .False.
    Default: .False.

    Block: Python plugins
    https://vasp.at/wiki/index.php/PLUGINS/MACHINE_LEARNING (revision 34715)
    """

    plugins_ml_mode: str | None = None
    """Mode of the force and stress plugins: none or run.

    Values: none, run
    Default: none

    Block: Python plugins
    https://vasp.at/wiki/index.php/PLUGINS/ML_MODE (revision 34743)
    """

    plugins_neighbor_cutoff: float | None = None
    """Cutoff of the neighbour list passed to the Python plugins; unset: empty list.

    Type: real

    Block: Python plugins
    https://vasp.at/wiki/index.php/PLUGINS/NEIGHBOR_CUTOFF (revision 34742)
    """

    plugins_ml_outblock: int | None = None
    """As ML_OUTBLOCK, for force fields run through plugins.

    Type: integer
    Default: 1

    Block: Python plugins
    https://vasp.at/wiki/index.php/PLUGINS/ML_OUTBLOCK (revision 34746)
    """

    plugins_ml_output_mode: int | None = None
    """As ML_OUTPUT_MODE, for force fields run through plugins.

    Type: integer
    Default: 1

    Block: Python plugins
    https://vasp.at/wiki/index.php/PLUGINS/ML_OUTPUT_MODE (revision 34752)
    """

    kpoints_opt_nkbatch: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: Number of k-points in the irreducible Brillouin zone of the
    self-consistent calculation.

    Block: General
    https://vasp.at/wiki/index.php/KPOINTS_OPT_NKBATCH (revision 22352)
    """

    profiling: Value | None = None
    """Not reviewed yet: see the wiki page.

    Type: not given by the wiki

    Block: General
    https://vasp.at/wiki/index.php/Profiling (revision 16991)
    """

    random_generator: str | None = None
    """Not reviewed yet: see the wiki page.

    Values: default, pcg_32

    Block: General
    https://vasp.at/wiki/index.php/RANDOM_GENERATOR (revision 32915)
    """


TAG_NAMES: dict[str, str] = {
    "system": "SYSTEM",
    "istart": "ISTART",
    "encut": "ENCUT",
    "gga": "GGA",
    "isym": "ISYM",
    "prec": "PREC",
    "lreal": "LREAL",
    "enaug": "ENAUG",
    "addgrid": "ADDGRID",
    "lmaxpaw": "LMAXPAW",
    "lnoaugxc": "LNOAUGXC",
    "ngx": "NGX",
    "ngxf": "NGXF",
    "ngy": "NGY",
    "ngyf": "NGYF",
    "ngz": "NGZ",
    "ngzf": "NGZF",
    "pomass": "POMASS",
    "qmaxfockae": "QMAXFOCKAE",
    "ropt": "ROPT",
    "vca": "VCA",
    "metagga": "METAGGA",
    "lasph": "LASPH",
    "ltau": "LTAU",
    "cmbj": "CMBJ",
    "cmbja": "CMBJA",
    "cmbjb": "CMBJB",
    "cmbje": "CMBJE",
    "lmaxtau": "LMAXTAU",
    "ltboundlibxc": "LTBOUNDLIBXC",
    "rsmbj": "RSMBJ",
    "smbj": "SMBJ",
    "voskown": "VOSKOWN",
    "xc": "XC",
    "lhfcalc": "LHFCALC",
    "aexx": "AEXX",
    "hfscreen": "HFSCREEN",
    "aggac": "AGGAC",
    "aggax": "AGGAX",
    "aldac": "ALDAC",
    "aldax": "ALDAX",
    "amggac": "AMGGAC",
    "amggax": "AMGGAX",
    "bexx": "BEXX",
    "encutfock": "ENCUTFOCK",
    "evenonly": "EVENONLY",
    "fockcorr": "FOCKCORR",
    "hfalpha": "HFALPHA",
    "hflmax": "HFLMAX",
    "hfrcut": "HFRCUT",
    "lfockace": "LFOCKACE",
    "lfockaedft": "LFOCKAEDFT",
    "libxc1": "LIBXC1",
    "libxc1_pn": "LIBXC1_Pn",
    "libxc2": "LIBXC2",
    "libxc2_pn": "LIBXC2_Pn",
    "lmaxfock": "LMAXFOCK",
    "lmaxfockae": "LMAXFOCKAE",
    "lmodelhf": "LMODELHF",
    "lrhfcalc": "LRHFCALC",
    "lthomas": "LTHOMAS",
    "nkred": "NKRED",
    "nkredx": "NKREDX",
    "nkredy": "NKREDY",
    "nkredz": "NKREDZ",
    "nmaxfockae": "NMAXFOCKAE",
    "oddonly": "ODDONLY",
    "precfock": "PRECFOCK",
    "xc_c": "XC_C",
    "xcm_pn": "XCm_Pn",
    "ldau": "LDAU",
    "ldautype": "LDAUTYPE",
    "ldaul": "LDAUL",
    "ldauu": "LDAUU",
    "ldauj": "LDAUJ",
    "ldauprint": "LDAUPRINT",
    "ntarget_states": "NTARGET_STATES",
    "ivdw": "IVDW",
    "alpha_vdw": "ALPHA_VDW",
    "bparam": "BPARAM",
    "cparam": "CPARAM",
    "dftd4_model": "DFTD4_MODEL",
    "dftd4_xc": "DFTD4_XC",
    "gamma_vdw": "GAMMA_VDW",
    "hitoler": "HITOLER",
    "ivdw_nl": "IVDW_NL",
    "libmbd_alpha": "LIBMBD_ALPHA",
    "libmbd_c6au": "LIBMBD_C6AU",
    "libmbd_k_grid": "LIBMBD_K_GRID",
    "libmbd_k_grid_shift": "LIBMBD_K_GRID_SHIFT",
    "libmbd_mbd_a": "LIBMBD_MBD_A",
    "libmbd_mbd_beta": "LIBMBD_MBD_BETA",
    "libmbd_method": "LIBMBD_METHOD",
    "libmbd_n_omega_grid": "LIBMBD_N_OMEGA_GRID",
    "libmbd_parallel_mode": "LIBMBD_PARALLEL_MODE",
    "libmbd_r0au": "LIBMBD_R0AU",
    "libmbd_ts_d": "LIBMBD_TS_D",
    "libmbd_ts_sr": "LIBMBD_TS_SR",
    "libmbd_vdw_params_kind": "LIBMBD_VDW_PARAMS_KIND",
    "libmbd_xc": "LIBMBD_XC",
    "lscaler0": "LSCALER0",
    "lscsgrad": "LSCSGRAD",
    "lspin_vdw": "LSPIN_VDW",
    "ltssurf": "LTSSURF",
    "luse_vdw": "LUSE_VDW",
    "lvdwexpansion": "LVDWEXPANSION",
    "lvdwscs": "LVDWSCS",
    "lvdw_ewald": "LVDW_EWALD",
    "lvdw_onecell": "LVDW_ONECELL",
    "param1": "PARAM1",
    "param2": "PARAM2",
    "scsrad": "SCSRAD",
    "sdftd3_damping": "SDFTD3_DAMPING",
    "sdftd3_xc": "SDFTD3_XC",
    "vdw_a1": "VDW_A1",
    "vdw_a2": "VDW_A2",
    "vdw_alpha": "VDW_ALPHA",
    "vdw_beta": "VDW_BETA",
    "vdw_c6": "VDW_C6",
    "vdw_c6au": "VDW_C6AU",
    "vdw_cnradius": "VDW_CNRADIUS",
    "vdw_d": "VDW_D",
    "vdw_r0": "VDW_R0",
    "vdw_r0au": "VDW_R0AU",
    "vdw_radius": "VDW_RADIUS",
    "vdw_s6": "VDW_S6",
    "vdw_s8": "VDW_S8",
    "vdw_s9": "VDW_S9",
    "vdw_sr": "VDW_SR",
    "vdw_sr8": "VDW_SR8",
    "zab_vdw": "ZAB_VDW",
    "ispin": "ISPIN",
    "magmom": "MAGMOM",
    "lnoncollinear": "LNONCOLLINEAR",
    "lsorbit": "LSORBIT",
    "saxis": "SAXIS",
    "bext": "BEXT",
    "i_constrained_m": "I_CONSTRAINED_M",
    "lambda_": "LAMBDA",
    "lorbmom": "LORBMOM",
    "lsfbxc": "LSFBXC",
    "lsoshift": "LSOSHIFT",
    "lspiral": "LSPIRAL",
    "lwrite_spn": "LWRITE_SPN",
    "lzeroz": "LZEROZ",
    "lzora": "LZORA",
    "m_constr": "M_CONSTR",
    "nupdown": "NUPDOWN",
    "qspiral": "QSPIRAL",
    "idipol": "IDIPOL",
    "ldipol": "LDIPOL",
    "dipol": "DIPOL",
    "efield": "EFIELD",
    "ewald_cutoff": "EWALD_CUTOFF",
    "epsilon": "EPSILON",
    "kernel_truncation_factor": "KERNEL_TRUNCATION/FACTOR",
    "kernel_truncation_idimensionality": "KERNEL_TRUNCATION/IDIMENSIONALITY",
    "kernel_truncation_ipad": "KERNEL_TRUNCATION/IPAD",
    "kernel_truncation_isurface": "KERNEL_TRUNCATION/ISURFACE",
    "kernel_truncation_lcoarsen": "KERNEL_TRUNCATION/LCOARSEN",
    "kernel_truncation_ltruncate": "KERNEL_TRUNCATION/LTRUNCATE",
    "lmono": "LMONO",
    "lvacpotav": "LVACPOTAV",
    "vacpotflat": "VACPOTFLAT",
    "kspacing": "KSPACING",
    "kgamma": "KGAMMA",
    "gga_compat": "GGA_COMPAT",
    "kspacing_opt": "KSPACING_OPT",
    "lkpoints_opt": "LKPOINTS_OPT",
    "lkpoints_wan": "LKPOINTS_WAN",
    "lkproj": "LKPROJ",
    "lnmr_sym_red": "LNMR_SYM_RED",
    "nlspline": "NLSPLINE",
    "symprec": "SYMPREC",
    "algo": "ALGO",
    "ismear": "ISMEAR",
    "icharg": "ICHARG",
    "nbands": "NBANDS",
    "nelect": "NELECT",
    "nelmin": "NELMIN",
    "nelmdl": "NELMDL",
    "imix": "IMIX",
    "amix": "AMIX",
    "bmix": "BMIX",
    "amix_mag": "AMIX_MAG",
    "bmix_mag": "BMIX_MAG",
    "maxmix": "MAXMIX",
    "lmaxmix": "LMAXMIX",
    "amin": "AMIN",
    "deper": "DEPER",
    "ebreak": "EBREAK",
    "efermi_nedos": "EFERMI_NEDOS",
    "elph_fermi_nedos": "ELPH_FERMI_NEDOS",
    "enini": "ENINI",
    "ferdo": "FERDO",
    "ferwe": "FERWE",
    "ialgo": "IALGO",
    "inimix": "INIMIX",
    "iniwav": "INIWAV",
    "isearch": "ISEARCH",
    "kpoints_opt_mode": "KPOINTS_OPT_MODE",
    "ldiag": "LDIAG",
    "lmixtau": "LMIXTAU",
    "lsubrot": "LSUBROT",
    "mixpre": "MIXPRE",
    "nrmm": "NRMM",
    "plugins_occupancies": "PLUGINS/OCCUPANCIES",
    "smearings": "SMEARINGS",
    "time": "TIME",
    "wc": "WC",
    "weimin": "WEIMIN",
    "nelm": "NELM",
    "ediff": "EDIFF",
    "ediffg": "EDIFFG",
    "sigma": "SIGMA",
    "nfree": "NFREE",
    "efor": "EFOR",
    "iwavpr": "IWAVPR",
    "lcorr": "LCORR",
    "lrpaforce": "LRPAFORCE",
    "ibrion": "IBRION",
    "mdalgo": "MDALGO",
    "isif": "ISIF",
    "potim": "POTIM",
    "nsw": "NSW",
    "nblock": "NBLOCK",
    "tebeg": "TEBEG",
    "teend": "TEEND",
    "maxdis": "MAXDIS",
    "random_seed": "RANDOM_SEED",
    "apaco": "APACO",
    "interactive": "INTERACTIVE",
    "kblock": "KBLOCK",
    "lattice_constraints": "LATTICE_CONSTRAINTS",
    "npaco": "NPACO",
    "nsubsys": "NSUBSYS",
    "psubsys": "PSUBSYS",
    "tsubsys": "TSUBSYS",
    "velocity": "VELOCITY",
    "andersen_prob": "ANDERSEN_PROB",
    "fmp_active": "FMP_ACTIVE",
    "fmp_direction": "FMP_DIRECTION",
    "fmp_period": "FMP_PERIOD",
    "fmp_snumber": "FMP_SNUMBER",
    "fmp_swapnum": "FMP_SWAPNUM",
    "nhc_nchains": "NHC_NCHAINS",
    "nhc_nrespa": "NHC_NRESPA",
    "nhc_ns": "NHC_NS",
    "smass": "SMASS",
    "value_max": "VALUE_MAX",
    "value_min": "VALUE_MIN",
    "langevin_gamma": "LANGEVIN_GAMMA",
    "langevin_gamma_l": "LANGEVIN_GAMMA_L",
    "pmass": "PMASS",
    "pstress": "PSTRESS",
    "fbias_a": "FBIAS_A",
    "fbias_d": "FBIAS_D",
    "fbias_r0": "FBIAS_R0",
    "hills_bin": "HILLS_BIN",
    "hills_h": "HILLS_H",
    "hills_w": "HILLS_W",
    "image_1": "IMAGE_1",
    "increm": "INCREM",
    "lblueout": "LBLUEOUT",
    "ltemper": "LTEMPER",
    "ntemper": "NTEMPER",
    "ofield_a": "OFIELD_A",
    "ofield_kappa": "OFIELD_KAPPA",
    "ofield_q6_far": "OFIELD_Q6_FAR",
    "ofield_q6_near": "OFIELD_Q6_NEAR",
    "scalee": "SCALEE",
    "shakemaxiter": "SHAKEMAXITER",
    "shaketol": "SHAKETOL",
    "shaketolsoft": "SHAKETOLSOFT",
    "spring_k": "SPRING_K",
    "spring_r0": "SPRING_R0",
    "spring_v0": "SPRING_V0",
    "tilambda": "TILAMBDA",
    "vcaimages": "VCAIMAGES",
    "ml_lmlff": "ML_LMLFF",
    "ml_mode": "ML_MODE",
    "ml_mconf": "ML_MCONF",
    "ml_mb": "ML_MB",
    "ml_rcut1": "ML_RCUT1",
    "ml_rcut2": "ML_RCUT2",
    "ml_ctifor": "ML_CTIFOR",
    "ml_wtoten": "ML_WTOTEN",
    "ml_wtifor": "ML_WTIFOR",
    "ml_wtsif": "ML_WTSIF",
    "ml_afilt2": "ML_AFILT2",
    "ml_calgo": "ML_CALGO",
    "ml_cdoub": "ML_CDOUB",
    "ml_csig": "ML_CSIG",
    "ml_cslope": "ML_CSLOPE",
    "ml_cx": "ML_CX",
    "ml_desc_type": "ML_DESC_TYPE",
    "ml_eatom_ref": "ML_EATOM_REF",
    "ml_emppot_rcut": "ML_EMPPOT_RCUT",
    "ml_eps_low": "ML_EPS_LOW",
    "ml_eps_reg": "ML_EPS_REG",
    "ml_estblock": "ML_ESTBLOCK",
    "ml_grace_model": "ML_GRACE_MODEL",
    "ml_iafilt2": "ML_IAFILT2",
    "ml_ialgo_linreg": "ML_IALGO_LINREG",
    "ml_icouple": "ML_ICOUPLE",
    "ml_icriteria": "ML_ICRITERIA",
    "ml_ireg": "ML_IREG",
    "ml_iscale_toten": "ML_ISCALE_TOTEN",
    "ml_istart": "ML_ISTART",
    "ml_iweight": "ML_IWEIGHT",
    "ml_lafilt2": "ML_LAFILT2",
    "ml_lbasis_discard": "ML_LBASIS_DISCARD",
    "ml_lcouple": "ML_LCOUPLE",
    "ml_leatom": "ML_LEATOM",
    "ml_lemppot": "ML_LEMPPOT",
    "ml_lerr": "ML_LERR",
    "ml_lfast": "ML_LFAST",
    "ml_lheat": "ML_LHEAT",
    "ml_lib": "ML_LIB",
    "ml_lmax2": "ML_LMAX2",
    "ml_lsparsdes": "ML_LSPARSDES",
    "ml_luse_names": "ML_LUSE_NAMES",
    "ml_mb_min": "ML_MB_MIN",
    "ml_mconf_new": "ML_MCONF_NEW",
    "ml_mhis": "ML_MHIS",
    "ml_mopot_dm": "ML_MOPOT_DM",
    "ml_mopot_ijm": "ML_MOPOT_IJM",
    "ml_mopot_nm": "ML_MOPOT_NM",
    "ml_mopot_rkm": "ML_MOPOT_RKM",
    "ml_mopot_rm": "ML_MOPOT_RM",
    "ml_mrb1": "ML_MRB1",
    "ml_mrb2": "ML_MRB2",
    "ml_natom_coupled": "ML_NATOM_COUPLED",
    "ml_ncshmem": "ML_NCSHMEM",
    "ml_nhyp": "ML_NHYP",
    "ml_nmdint": "ML_NMDINT",
    "ml_nrank_sparsdes": "ML_NRANK_SPARSDES",
    "ml_outblock": "ML_OUTBLOCK",
    "ml_output_mode": "ML_OUTPUT_MODE",
    "ml_rcouple": "ML_RCOUPLE",
    "ml_rdes_sparsdes": "ML_RDES_SPARSDES",
    "ml_sclc_ctifor": "ML_SCLC_CTIFOR",
    "ml_sigv0": "ML_SIGV0",
    "ml_sigw0": "ML_SIGW0",
    "ml_sion1": "ML_SION1",
    "ml_sion2": "ML_SION2",
    "ml_srpot_b0": "ML_SRPOT_B0",
    "ml_srpot_n0": "ML_SRPOT_N0",
    "ml_srpot_s0": "ML_SRPOT_S0",
    "ml_type": "ML_TYPE",
    "ml_w1": "ML_W1",
    "images": "IMAGES",
    "spring": "SPRING",
    "dimer_dist": "DIMER_DIST",
    "findiff": "FINDIFF",
    "irc_delta0": "IRC_DELTA0",
    "irc_direction": "IRC_DIRECTION",
    "irc_maxstep": "IRC_MAXSTEP",
    "irc_minstep": "IRC_MINSTEP",
    "irc_stop": "IRC_STOP",
    "irc_vnorm0": "IRC_VNORM0",
    "minrot": "MINROT",
    "step_max": "STEP_MAX",
    "step_size": "STEP_SIZE",
    "checkpoint_fd": "CHECKPOINT_FD",
    "lphon_dispersion": "LPHON_DISPERSION",
    "lphon_polar": "LPHON_POLAR",
    "lphon_read_force_constants": "LPHON_READ_FORCE_CONSTANTS",
    "phon_born_charges": "PHON_BORN_CHARGES",
    "phon_dielectric": "PHON_DIELECTRIC",
    "phon_dos": "PHON_DOS",
    "phon_g_cutoff": "PHON_G_CUTOFF",
    "phon_lbose": "PHON_LBOSE",
    "phon_lmc": "PHON_LMC",
    "phon_nedos": "PHON_NEDOS",
    "phon_nstruct": "PHON_NSTRUCT",
    "phon_nwrite": "PHON_NWRITE",
    "phon_sigma": "PHON_SIGMA",
    "phon_tlist": "PHON_TLIST",
    "lorbit": "LORBIT",
    "nedos": "NEDOS",
    "emin": "EMIN",
    "emax": "EMAX",
    "rwigs": "RWIGS",
    "bandgap": "BANDGAP",
    "efermi": "EFERMI",
    "ldmatrix": "LDMATRIX",
    "lwrt_augmented_density": "LWRT_AUGMENTED_DENSITY",
    "wrt_density": "WRT_DENSITY",
    "wrt_potential": "WRT_POTENTIAL",
    "lepsilon": "LEPSILON",
    "loptics": "LOPTICS",
    "cshift": "CSHIFT",
    "deg_threshold": "DEG_THRESHOLD",
    "efield_pead": "EFIELD_PEAD",
    "igpar": "IGPAR",
    "ipead": "IPEAD",
    "lberry": "LBERRY",
    "lcalceps": "LCALCEPS",
    "lcalcpol": "LCALCPOL",
    "lnabla": "LNABLA",
    "lpead": "LPEAD",
    "lrpa": "LRPA",
    "nppstr": "NPPSTR",
    "elph_decompose": "ELPH_DECOMPOSE",
    "elph_driver": "ELPH_DRIVER",
    "elph_ignore_imag_phonons": "ELPH_IGNORE_IMAG_PHONONS",
    "elph_ismear": "ELPH_ISMEAR",
    "elph_kpar": "ELPH_KPAR",
    "elph_kspacing": "ELPH_KSPACING",
    "elph_lr": "ELPH_LR",
    "elph_mode": "ELPH_MODE",
    "elph_nbands": "ELPH_NBANDS",
    "elph_nbands_sum": "ELPH_NBANDS_SUM",
    "elph_pot_fft_mesh": "ELPH_POT_FFT_MESH",
    "elph_pot_generate": "ELPH_POT_GENERATE",
    "elph_pot_lattice": "ELPH_POT_LATTICE",
    "elph_prepare": "ELPH_PREPARE",
    "elph_run": "ELPH_RUN",
    "elph_scattering_approx": "ELPH_SCATTERING_APPROX",
    "elph_selfen_band_start": "ELPH_SELFEN_BAND_START",
    "elph_selfen_band_start_kp": "ELPH_SELFEN_BAND_START_KP",
    "elph_selfen_band_stop": "ELPH_SELFEN_BAND_STOP",
    "elph_selfen_band_stop_kp": "ELPH_SELFEN_BAND_STOP_KP",
    "elph_selfen_broad_tol": "ELPH_SELFEN_BROAD_TOL",
    "elph_selfen_carrier_den": "ELPH_SELFEN_CARRIER_DEN",
    "elph_selfen_carrier_den_range": "ELPH_SELFEN_CARRIER_DEN_RANGE",
    "elph_selfen_carrier_per_cell": "ELPH_SELFEN_CARRIER_PER_CELL",
    "elph_selfen_delta": "ELPH_SELFEN_DELTA",
    "elph_selfen_dw": "ELPH_SELFEN_DW",
    "elph_selfen_energy_window": "ELPH_SELFEN_ENERGY_WINDOW",
    "elph_selfen_fan": "ELPH_SELFEN_FAN",
    "elph_selfen_gaps": "ELPH_SELFEN_GAPS",
    "elph_selfen_g_skip": "ELPH_SELFEN_G_SKIP",
    "elph_selfen_ikpt": "ELPH_SELFEN_IKPT",
    "elph_selfen_imag_skip": "ELPH_SELFEN_IMAG_SKIP",
    "elph_selfen_kpts": "ELPH_SELFEN_KPTS",
    "elph_selfen_mu": "ELPH_SELFEN_MU",
    "elph_selfen_mu_range": "ELPH_SELFEN_MU_RANGE",
    "elph_selfen_nw": "ELPH_SELFEN_NW",
    "elph_selfen_static": "ELPH_SELFEN_STATIC",
    "elph_selfen_temps": "ELPH_SELFEN_TEMPS",
    "elph_selfen_temps_range": "ELPH_SELFEN_TEMPS_RANGE",
    "elph_selfen_wrange": "ELPH_SELFEN_WRANGE",
    "elph_transport": "ELPH_TRANSPORT",
    "elph_transport_dfermi_tol": "ELPH_TRANSPORT_DFERMI_TOL",
    "elph_transport_driver": "ELPH_TRANSPORT_DRIVER",
    "elph_transport_emax": "ELPH_TRANSPORT_EMAX",
    "elph_transport_emax_plot": "ELPH_TRANSPORT_EMAX_PLOT",
    "elph_transport_emin": "ELPH_TRANSPORT_EMIN",
    "elph_transport_emin_plot": "ELPH_TRANSPORT_EMIN_PLOT",
    "elph_transport_nedos_plot": "ELPH_TRANSPORT_NEDOS_PLOT",
    "elph_useblas": "ELPH_USEBLAS",
    "elph_userecip": "ELPH_USERECIP",
    "elph_wf_cache_mb": "ELPH_WF_CACHE_MB",
    "elph_wf_cache_prefill": "ELPH_WF_CACHE_PREFILL",
    "elph_wf_comm_opt": "ELPH_WF_COMM_OPT",
    "elph_wf_redistribute": "ELPH_WF_REDISTRIBUTE",
    "elph_write_hdf5vel": "ELPH_WRITE_HDF5VEL",
    "elph_write_textvel": "ELPH_WRITE_TEXTVEL",
    "encutlr": "ENCUTLR",
    "ifc_asr": "IFC_ASR",
    "ifc_lr": "IFC_LR",
    "transport_nedos": "TRANSPORT_NEDOS",
    "transport_relaxation_time": "TRANSPORT_RELAXATION_TIME",
    "dq": "DQ",
    "ichibare": "ICHIBARE",
    "inmrprint": "INMRPRINT",
    "lbone": "LBONE",
    "lchimag": "LCHIMAG",
    "lefg": "LEFG",
    "lhyperfine": "LHYPERFINE",
    "llraug": "LLRAUG",
    "lnicsall": "LNICSALL",
    "lnmrcar": "LNMRCAR",
    "lnmrleg": "LNMRLEG",
    "lnmrshield": "LNMRSHIELD",
    "lposnics": "LPOSNICS",
    "lvgvappl": "LVGVAPPL",
    "lvgvcalc": "LVGVCALC",
    "ngyromag": "NGYROMAG",
    "nics": "NICS",
    "nmrcar_magres": "NMRCAR.magres",
    "nucind": "NUCIND",
    "posnics": "POSNICS",
    "quad_efg": "QUAD_EFG",
    "wrt_nmrcur": "WRT_NMRCUR",
    "ch_amplification": "CH_AMPLIFICATION",
    "ch_lspec": "CH_LSPEC",
    "ch_nedos": "CH_NEDOS",
    "ch_sigma": "CH_SIGMA",
    "cll": "CLL",
    "cln": "CLN",
    "clnt": "CLNT",
    "clz": "CLZ",
    "icorelevel": "ICORELEVEL",
    "cutoff_mu": "CUTOFF_MU",
    "cutoff_sigma": "CUTOFF_SIGMA",
    "cutoff_type": "CUTOFF_TYPE",
    "k_multiply": "K_MULTIPLY",
    "ldownsample": "LDOWNSAMPLE",
    "lscdm": "LSCDM",
    "lwannier90": "LWANNIER90",
    "lwannier90_run": "LWANNIER90_RUN",
    "lwrite_mmn_amn": "LWRITE_MMN_AMN",
    "lwrite_unk": "LWRITE_UNK",
    "lwrite_wanproj": "LWRITE_WANPROJ",
    "num_wann": "NUM_WANN",
    "wannier90_win": "WANNIER90_WIN",
    "encutgw": "ENCUTGW",
    "encutgwsoft": "ENCUTGWSOFT",
    "estop": "ESTOP",
    "evenonlygw": "EVENONLYGW",
    "iall_in_one": "IALL_IN_ONE",
    "lall_in_one": "LALL_IN_ONE",
    "ldisentangled": "LDISENTANGLED",
    "lfinite_temperature": "LFINITE_TEMPERATURE",
    "lfockstd": "LFOCKSTD",
    "lmp2lt": "LMP2LT",
    "lsck": "LSCK",
    "lscrpa": "LSCRPA",
    "lselfenergy": "LSELFENERGY",
    "lsingles": "LSINGLES",
    "lsmp2lt": "LSMP2LT",
    "lspectral": "LSPECTRAL",
    "lspectralgw": "LSPECTRALGW",
    "ltwo_centre": "LTWO_CENTRE",
    "lweighted": "LWEIGHTED",
    "maxmem": "MAXMEM",
    "msdgw_f": "MSDGW_F",
    "naturalo": "NATURALO",
    "nbandsexact": "NBANDSEXACT",
    "nbandsgw": "NBANDSGW",
    "nbands_wave": "NBANDS_WAVE",
    "ncrpa_bands": "NCRPA_BANDS",
    "nelmgw": "NELMGW",
    "nomega": "NOMEGA",
    "nomegar": "NOMEGAR",
    "nstorb": "NSTORB",
    "oddonlygw": "ODDONLYGW",
    "omegamax": "OMEGAMAX",
    "omegamin": "OMEGAMIN",
    "omegatl": "OMEGATL",
    "vcutoff": "VCUTOFF",
    "antires": "ANTIRES",
    "bseelectron": "BSEELECTRON",
    "bsehole": "BSEHOLE",
    "bseprec": "BSEPREC",
    "ibse": "IBSE",
    "iepsilon": "IEPSILON",
    "kpoint_bse": "KPOINT_BSE",
    "ladder": "LADDER",
    "lanczosthr": "LANCZOSTHR",
    "lfxc": "LFXC",
    "lhartree": "LHARTREE",
    "ltriplet": "LTRIPLET",
    "nbandso": "NBANDSO",
    "nbandsv": "NBANDSV",
    "nbseblocko": "NBSEBLOCKO",
    "nbseblockv": "NBSEBLOCKV",
    "nbseeig": "NBSEEIG",
    "nomega_dump": "NOMEGA_DUMP",
    "scissor": "SCISSOR",
    "ncore": "NCORE",
    "kpar": "KPAR",
    "npar": "NPAR",
    "nsim": "NSIM",
    "lplane": "LPLANE",
    "lasync": "LASYNC",
    "lscaaware": "LSCAAWARE",
    "lscalapack": "LSCALAPACK",
    "lscalu": "LSCALU",
    "lusenccl": "LUSENCCL",
    "nblk": "NBLK",
    "nblock_fock": "NBLOCK_FOCK",
    "ncore_in_image1": "NCORE_IN_IMAGE1",
    "nomegapar": "NOMEGAPAR",
    "ntaupar": "NTAUPAR",
    "pflat": "PFLAT",
    "plevel": "PLEVEL",
    "proutine": "PROUTINE",
    "pthreshold": "PTHRESHOLD",
    "stop_on": "STOP_ON",
    "lcharg": "LCHARG",
    "lwave": "LWAVE",
    "lvtot": "LVTOT",
    "lvhar": "LVHAR",
    "laechg": "LAECHG",
    "lelf": "LELF",
    "nwrite": "NWRITE",
    "lsynch5": "LSYNCH5",
    "lwaveh5": "LWAVEH5",
    "eint": "EINT",
    "iband": "IBAND",
    "kpuse": "KPUSE",
    "lchargh5": "LCHARGH5",
    "lh5": "LH5",
    "locproj": "LOCPROJ",
    "lpard": "LPARD",
    "lpardh5": "LPARDH5",
    "lsepb": "LSEPB",
    "lsepk": "LSEPK",
    "nbmod": "NBMOD",
    "plugins_structure": "PLUGINS/STRUCTURE",
    "plugins_force_and_stress": "PLUGINS/FORCE_AND_STRESS",
    "plugins_local_potential": "PLUGINS/LOCAL_POTENTIAL",
    "plugins_machine_learning": "PLUGINS/MACHINE_LEARNING",
    "plugins_ml_mode": "PLUGINS/ML_MODE",
    "plugins_neighbor_cutoff": "PLUGINS/NEIGHBOR_CUTOFF",
    "plugins_ml_outblock": "PLUGINS/ML_OUTBLOCK",
    "plugins_ml_output_mode": "PLUGINS/ML_OUTPUT_MODE",
    "kpoints_opt_nkbatch": "KPOINTS_OPT_NKBATCH",
    "profiling": "Profiling",
    "random_generator": "RANDOM_GENERATOR",
}
"""INCAR name of each field of Incar."""
