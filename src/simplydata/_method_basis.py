"""How simplydata chooses methods: every default with its published basis.

simplydata often chooses a method, an option value or a setting for the user: Welch's t-test for two
averages, Holm's method for many p-values, REML and Hartung-Knapp intervals for a meta-analysis. BASIS
holds, for each such choice, what simplydata chooses, what else you can ask for (and the option that
asks for it), why (the principle and the published evidence), the references, and what simplydata checks
in your data before it uses the method.

BASIS is keyed like simplydata._underneath.UNDERNEATH: the word's key in simplydata.learn
("table.compare_averages_of"), or the word and an option ("table.combine_studies test_method="). Every
underneath entry with "simplydata chooses" lines has an entry here, and a test (tests/test_method_basis.py)
fails when one is missing, when a key is not a current word or option, when a reference has neither a
DOI nor a URL, or when docs/how_simplydata_chooses.md (made by docs/make_method_basis.py) is out of date.

Every reference was looked up before it was cited: a DOI in Crossref (api.crossref.org/works/<doi>), where
authors, year, title and journal below come from; a reference without a DOI at its URL. Where we know
of no study of a setting, the entry says so: it is then the convention of the package named, or simplydata's
own choice; the option to change it is named, and where there is none the entry says so.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass

# The five principles, in the order simplydata applies them
PRINCIPLES = {
    "P1": "Follow published guidelines and consensus statements where they exist (for example the Cochrane "
          "Handbook, the ASA statement on p-values, the SAMPL guidelines, ICH E9 for clinical trials, the GUM "
          "for measurement).",
    "P2": "Where no guideline exists, follow published method comparisons (simulation studies), and prefer the "
          "method that stays valid under fewer assumptions (Welch's t-test over Student's).",
    "P3": "When the evidence is balanced, match the field's standard software default (the package is named), "
          "so results agree with what reviewers expect. Matching the reference package sometimes takes precedence "
          "over a method comparison; each such entry says which method the studies prefer and the option that "
          "gives it.",
    "P4": "Check the data where simplydata can: refuse or warn when the chosen method does not fit, and say what to "
          "use instead. Whether the rows are independent cannot be seen in the data: the learner says it "
          "(matched_by=, grouped_by=).",
    "P5": "Be open: the printout names the method; nearly every default can be changed with an option, and where it "
    "cannot, the entry says so; the manual shows the code underneath; the reliability study checks the numbers; "
    "automated review passes checked every default and its references (see 'How the defaults were reviewed' in "
    "docs/how_simplydata_chooses.md on GitHub).",
}

# The references behind the principles themselves (shown with them at the top of the document)
PRINCIPLE_REFERENCES = {
    "P1": ("wasserstein2016", "lang2015", "ich_e9", "cochrane10", "gum2008", "bland1994"),
    "P2": ("delacre2017", "veroniki2016"),
    "P3": (),
    "P4": ("zuur2010",),
    "P5": (),
}

# What kind of basis a default has
EVIDENCE = {
    "published": "published guideline or method comparison",
    "convention": "the package named does this, so that results agree with it; studies may prefer another "
                  "method, and when they do the entry says so (and names the option, if there is one)",
    "starting value": "simplydata's own choice: we know of no published rule that settles it; change it with the "
    "option named, where there is one",
}


@dataclass(frozen=True)
class Reference:
    """One published source. short: "Welch 1947"; text: the full reference; doi or url: where to find it."""

    short: str
    text: str
    doi: str = ""
    url: str = ""

    @property
    def link(self) -> str:
        return f"https://doi.org/{self.doi}" if self.doi else self.url


def _ref(short: str, text: str, doi: str = "", url: str = "") -> Reference:
    return Reference(short, text, doi, url)


@dataclass(frozen=True)
class Basis:
    """Why simplydata chooses what it chooses for one word or option.

    default:      what simplydata chooses, in plain words
    alternatives: what else you can ask for, and the option that asks for it
    why:          one to three plain sentences: the principle and the evidence
    references:   keys of REFERENCES
    principle:    the main principle followed, "P1" to "P5" (PRINCIPLES)
    checks:       what simplydata checks in the data, and when it refuses or warns
    evidence:     "published", "convention" or "starting value" (EVIDENCE)
    """

    default: str
    alternatives: str
    why: str
    references: tuple = ()
    principle: str = "P2"
    checks: str = ""
    evidence: str = "published"


# ---------------------------------------------------------------- references (checked in Crossref)
REFERENCES: dict[str, Reference] = {
    "welch1947": _ref("Welch 1947", "Welch BL (1947). The generalization of 'Student's' problem when several different population variances are involved. Biometrika 34(1-2):28-35.", doi="10.1093/biomet/34.1-2.28"),
    "delacre2017": _ref("Delacre et al. 2017", "Delacre M, Lakens D, Leys C (2017). Why Psychologists Should by Default Use Welch’s t-test Instead of Student’s t-test. International Review of Social Psychology 30(1):92-101.", doi="10.5334/irsp.82"),
    "ruxton2006": _ref("Ruxton 2006", "Ruxton GD (2006). The unequal variance t-test is an underused alternative to Student's t-test and the Mann–Whitney U test. Behavioral Ecology 17:688-690.", doi="10.1093/beheco/ark016"),
    "zimmerman2004": _ref("Zimmerman 2004", "Zimmerman DW (2004). A note on preliminary tests of equality of variances. British Journal of Mathematical and Statistical Psychology 57:173-181.", doi="10.1348/000711004849222"),
    "welch1951": _ref("Welch 1951", "Welch BL (1951). On the comparison of several mean values: an alternative approach. Biometrika 38(3-4):330-336.", doi="10.1093/biomet/38.3-4.330"),
    "delacre2019": _ref("Delacre et al. 2019", "Delacre M, Leys C, Mora YL et al. (2019). Taking Parametric Assumptions Seriously: Arguments for the Use of Welch’s F-test instead of the Classical F-test in One-Way ANOVA. International Review of Social Psychology 32(1):13.", doi="10.5334/irsp.198"),
    "benjamini1995": _ref("Benjamini & Hochberg 1995", "Benjamini Y, Hochberg Y (1995). Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. Journal of the Royal Statistical Society Series B: Statistical Methodology 57(1):289-300.", doi="10.1111/j.2517-6161.1995.tb02031.x"),
    "wilson1927": _ref("Wilson 1927", "Wilson EB (1927). Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American Statistical Association 22:209-212.", doi="10.1080/01621459.1927.10502953"),
    "agresti1998": _ref("Agresti & Coull 1998", "Agresti A, Coull BA (1998). Approximate is Better than “Exact” for Interval Estimation of Binomial Proportions. The American Statistician 52:119-126.", doi="10.1080/00031305.1998.10480550"),
    "brown2001": _ref("Brown et al. 2001", "Brown LD, Cai TT, DasGupta A (2001). Interval Estimation for a Binomial Proportion. Statistical Science 16(2):101-133.", doi="10.1214/ss/1009213286"),
    "hyndman1996": _ref("Hyndman & Fan 1996", "Hyndman RJ, Fan Y (1996). Sample Quantiles in Statistical Packages. The American Statistician 50:361-365.", doi="10.1080/00031305.1996.10473566"),
    "mcgill1978": _ref("McGill et al. 1978", "McGill R, Tukey JW, Larsen WA (1978). Variations of Box Plots. The American Statistician 32:12-16.", doi="10.1080/00031305.1978.10479236"),
    "frigge1989": _ref("Frigge et al. 1989", "Frigge M, Hoaglin DC, Iglewicz B (1989). Some Implementations of the Boxplot. The American Statistician 43:50-54.", doi="10.1080/00031305.1989.10475612"),
    "hoaglin1986": _ref("Hoaglin et al. 1986", "Hoaglin DC, Iglewicz B, Tukey JW (1986). Performance of Some Resistant Rules for Outlier Labeling. Journal of the American Statistical Association 81:991-999.", doi="10.1080/01621459.1986.10478363"),
    "cohen1960": _ref("Cohen 1960", "Cohen J (1960). A Coefficient of Agreement for Nominal Scales. Educational and Psychological Measurement 20(1):37-46.", doi="10.1177/001316446002000104"),
    "cohen1968": _ref("Cohen 1968", "Cohen J (1968). Weighted kappa: Nominal scale agreement provision for scaled disagreement or partial credit. Psychological Bulletin 70(4):213-220.", doi="10.1037/h0026256"),
    "delong1988": _ref("DeLong et al. 1988", "DeLong ER, DeLong DM, Clarke-Pearson DL (1988). Comparing the Areas under Two or More Correlated Receiver Operating Characteristic Curves: A Nonparametric Approach. Biometrics 44(3):837-845.", doi="10.2307/2531595"),
    "youden1950": _ref("Youden 1950", "Youden WJ (1950). Index for rating diagnostic tests. Cancer 3(1):32-35.", doi="10.1002/1097-0142(1950)3:1<32::AID-CNCR2820030106>3.0.CO;2-3"),
    "zou2004": _ref("Zou 2004", "Zou G (2004). A Modified Poisson Regression Approach to Prospective Studies with Binary Data. American Journal of Epidemiology 159(7):702-706.", doi="10.1093/aje/kwh090"),
    "kaplan1958": _ref("Kaplan & Meier 1958", "Kaplan EL, Meier P (1958). Nonparametric Estimation from Incomplete Observations. Journal of the American Statistical Association 53(282):457-481.", doi="10.1080/01621459.1958.10501452"),
    "cox1972": _ref("Cox 1972", "Cox DR (1972). Regression Models and Life-Tables. Journal of the Royal Statistical Society Series B: Statistical Methodology 34(2):187-202.", doi="10.1111/j.2517-6161.1972.tb00899.x"),
    "efron1977": _ref("Efron 1977", "Efron B (1977). The Efficiency of Cox's Likelihood Function for Censored Data. Journal of the American Statistical Association 72(359):557-565.", doi="10.1080/01621459.1977.10480613"),
    "hertzpicciotto1997": _ref("Hertz-Picciotto & Rockhill 1997", "Hertz-Picciotto I, Rockhill B (1997). Validity and Efficiency of Approximation Methods for Tied Survival Times in Cox Regression. Biometrics 53(3):1151-1156.", doi="10.2307/2533573"),
    "grambsch1994": _ref("Grambsch & Therneau 1994", "Grambsch PM, Therneau TM (1994). Proportional hazards tests and diagnostics based on weighted residuals. Biometrika 81(3):515-526.", doi="10.1093/biomet/81.3.515"),
    "peto1972": _ref("Peto & Peto 1972", "Peto R, Peto J (1972). Asymptotically Efficient Rank Invariant Test Procedures. Journal of the Royal Statistical Society. Series A (General) 135(2):185-207.", doi="10.2307/2344317"),
    "fine1999": _ref("Fine & Gray 1999", "Fine JP, Gray RJ (1999). A Proportional Hazards Model for the Subdistribution of a Competing Risk. Journal of the American Statistical Association 94(446):496-509.", doi="10.1080/01621459.1999.10474144"),
    "gray1988": _ref("Gray 1988", "Gray RJ (1988). A Class of K-Sample Tests for Comparing the Cumulative Incidence of a Competing Risk. The Annals of Statistics 16(3):1141-1154.", doi="10.1214/aos/1176350951"),
    "austin2016": _ref("Austin et al. 2016", "Austin PC, Lee DS, Fine JP (2016). Introduction to the Analysis of Survival Data in the Presence of Competing Risks. Circulation 133(6):601-609.", doi="10.1161/CIRCULATIONAHA.115.017719"),
    "austin2017": _ref("Austin & Fine 2017", "Austin PC, Fine JP (2017). Practical recommendations for reporting Fine-Gray model analyses for competing risk data. Statistics in Medicine 36(27):4391-4400.", doi="10.1002/sim.7501"),
    "latouche2013": _ref("Latouche et al. 2013", "Latouche A, Allignol A, Beyersmann J et al. (2013). A competing risks analysis should report results on all cause-specific hazards and cumulative incidence functions. Journal of Clinical Epidemiology 66(6):648-653.", doi="10.1016/j.jclinepi.2012.09.017"),
    "gooley1999": _ref("Gooley et al. 1999", "Gooley TA, Leisenring W, Crowley J et al. (1999). Estimation of failure probabilities in the presence of competing risks: new representations of old estimators. Statistics in Medicine 18(6):695-706.", doi="10.1002/(SICI)1097-0258(19990330)18:6<695::AID-SIM60>3.0.CO;2-O"),
    "royston2013": _ref("Royston & Parmar 2013", "Royston P, Parmar MK (2013). Restricted mean survival time: an alternative to the hazard ratio for the design and analysis of randomized trials with a time-to-event outcome. BMC Medical Research Methodology 13(1):152.", doi="10.1186/1471-2288-13-152"),
    "uno2014": _ref("Uno et al. 2014", "Uno H, Claggett B, Tian L et al. (2014). Moving Beyond the Hazard Ratio in Quantifying the Between-Group Difference in Survival Analysis. Journal of Clinical Oncology 32(22):2380-2385.", doi="10.1200/JCO.2014.55.2208"),
    "nieto1996": _ref("Nieto & Coresh 1996", "Nieto FJ, Coresh J (1996). Adjusting Survival Curves for Confounders: A Review and a New Method. American Journal of Epidemiology 143(10):1059-1068.", doi="10.1093/oxfordjournals.aje.a008670"),
    "denz2023": _ref("Denz et al. 2023", "Denz R, Klaaßen-Mielke R, Timmesfeld N (2023). A comparison of different methods to adjust survival curves for confounders. Statistics in Medicine 42(10):1461-1479.", doi="10.1002/sim.9681"),
    "cole2004": _ref("Cole & Hernán 2004", "Cole SR, Hernán MA (2004). Adjusted survival curves with inverse probability weights. Computer Methods and Programs in Biomedicine 75(1):45-49.", doi="10.1016/j.cmpb.2003.10.004"),
    "schoenfeld1983": _ref("Schoenfeld 1983", "Schoenfeld DA (1983). Sample-Size Formula for the Proportional-Hazards Regression Model. Biometrics 39(2):499-503.", doi="10.2307/2531021"),
    "freedman1982": _ref("Freedman 1982", "Freedman LS (1982). Tables of the number of patients required in clinical trials using the logrank test. Statistics in Medicine 1(2):121-129.", doi="10.1002/sim.4780010204"),
    "demidenko2007": _ref("Demidenko 2007", "Demidenko E (2007). Sample size determination for logistic regression revisited. Statistics in Medicine 26(18):3385-3397.", doi="10.1002/sim.2771"),
    "hsieh1998": _ref("Hsieh et al. 1998", "Hsieh FY, Bloch DA, Larsen MD (1998). A simple method of sample size calculation for linear and logistic regression. Statistics in Medicine 17(14):1623-1634.", doi="10.1002/(SICI)1097-0258(19980730)17:14<1623::AID-SIM871>3.0.CO;2-S"),
    "faul2009": _ref("Faul et al. 2009", "Faul F, Erdfelder E, Buchner A et al. (2009). Statistical power analyses using G*Power 3.1: Tests for correlation and regression analyses. Behavior Research Methods 41(4):1149-1160.", doi="10.3758/BRM.41.4.1149"),
    "donner1981": _ref("Donner et al. 1981", "Donner A, Birkett N, Buck C (1981). Randomization by cluster. American Journal of Epidemiology 114(6):906-914.", doi="10.1093/oxfordjournals.aje.a113261"),
    "campbell2012": _ref("Campbell et al. 2012", "Campbell MK, Piaggio G, Elbourne DR et al. (2012). Consort 2010 statement: extension to cluster randomised trials. BMJ 345:e5661.", doi="10.1136/bmj.e5661"),
    "hoenig2001": _ref("Hoenig & Heisey 2001", "Hoenig JM, Heisey DM (2001). The Abuse of Power: The Pervasive Fallacy of Power Calculations for Data Analysis. The American Statistician 55(1):19-24.", doi="10.1198/000313001300339897"),
    "arnold2011": _ref("Arnold et al. 2011", "Arnold BF, Hogan DR, Colford JM et al. (2011). Simulation methods to estimate design power: an overview for applied research. BMC Medical Research Methodology 11(1):94.", doi="10.1186/1471-2288-11-94"),
    "gpower_manual": _ref("Faul et al. 2023", "Faul F, Erdfelder E, Buchner A, Lang A-G (2023). G*Power 3.1 manual (June 1, 2023), chapter 29: logistic regression. Heinrich-Heine-Universität Düsseldorf.", url="https://www.psychologie.hhu.de/fileadmin/redaktion/Fakultaeten/Mathematisch-Naturwissenschaftliche_Fakultaet/Psychologie/AAP/gpower/GPowerManual.pdf"),
    "powersurvepi": _ref("Qiu et al. (powerSurvEpi)", "Qiu W, Chavarro J, Lazarus R, Rosner B, Ma J. powerSurvEpi: Power and Sample Size Calculation for Survival Analysis of Epidemiological Studies. R package version 0.1.5.", url="https://CRAN.R-project.org/package=powerSurvEpi"),
    "veroniki2016": _ref("Veroniki et al. 2016", "Veroniki AA, Jackson D, Viechtbauer W et al. (2016). Methods to estimate the between-study variance and its uncertainty in meta-analysis. Research Synthesis Methods 7(1):55-79.", doi="10.1002/jrsm.1164"),
    "langan2019": _ref("Langan et al. 2019", "Langan D, Higgins JPT, Jackson D et al. (2019). A comparison of heterogeneity variance estimators in simulated random-effects meta-analyses. Research Synthesis Methods 10(1):83-98.", doi="10.1002/jrsm.1316"),
    "inthout2014": _ref("IntHout et al. 2014", "IntHout J, Ioannidis JP, Borm GF (2014). The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is straightforward and considerably outperforms the standard DerSimonian-Laird method. BMC Medical Research Methodology 14(1):25.", doi="10.1186/1471-2288-14-25"),
    "hartung2001": _ref("Hartung & Knapp 2001", "Hartung J, Knapp G (2001). A refined method for the meta-analysis of controlled clinical trials with binary outcome. Statistics in Medicine 20(24):3875-3889.", doi="10.1002/sim.1009"),
    "knapp2003": _ref("Knapp & Hartung 2003", "Knapp G, Hartung J (2003). Improved tests for a random effects meta-regression with a single covariate. Statistics in Medicine 22(17):2693-2710.", doi="10.1002/sim.1482"),
    "rover2015": _ref("Röver et al. 2015", "Röver C, Knapp G, Friede T (2015). Hartung-Knapp-Sidik-Jonkman approach and its modification for random-effects meta-analysis with few studies. BMC Medical Research Methodology 15(1):99.", doi="10.1186/s12874-015-0091-1"),
    "inthout2016": _ref("IntHout et al. 2016", "IntHout J, Ioannidis JPA, Rovers MM et al. (2016). Plea for routinely presenting prediction intervals in meta-analysis. BMJ Open 6(7):e010247.", doi="10.1136/bmjopen-2015-010247"),
    "riley2011": _ref("Riley et al. 2011", "Riley RD, Higgins JPT, Deeks JJ (2011). Interpretation of random effects meta-analyses. BMJ 342:d549.", doi="10.1136/bmj.d549"),
    "higgins2009": _ref("Higgins et al. 2009", "Higgins JPT, Thompson SG, Spiegelhalter DJ (2009). A Re-Evaluation of Random-Effects Meta-Analysis. Journal of the Royal Statistical Society Series A: Statistics in Society 172(1):137-159.", doi="10.1111/j.1467-985X.2008.00552.x"),
    "rucker2008": _ref("Rücker et al. 2008", "Rücker G, Schwarzer G, Carpenter JR, Schumacher M (2008). Undue reliance on I2 in assessing heterogeneity may mislead. BMC Medical Research Methodology 8(1):79.", doi="10.1186/1471-2288-8-79"),
    "bender2018": _ref("Bender et al. 2018", "Bender R, Friede T, Koch A et al. (2018). Methods for evidence synthesis in the case of very few studies. Research Synthesis Methods 9(3):382-392.", doi="10.1002/jrsm.1297"),
    "borenstein2010": _ref("Borenstein et al. 2010", "Borenstein M, Hedges LV, Higgins JPT et al. (2010). A basic introduction to fixed-effect and random-effects models for meta-analysis. Research Synthesis Methods 1(2):97-111.", doi="10.1002/jrsm.12"),
    "sterne2011": _ref("Sterne et al. 2011", "Sterne JAC, Sutton AJ, Ioannidis JPA et al. (2011). Recommendations for examining and interpreting funnel plot asymmetry in meta-analyses of randomised controlled trials. BMJ 343:d4002.", doi="10.1136/bmj.d4002"),
    "egger1997": _ref("Egger et al. 1997", "Egger M, Smith GD, Schneider M et al. (1997). Bias in meta-analysis detected by a simple, graphical test. BMJ 315(7109):629-634.", doi="10.1136/bmj.315.7109.629"),
    "peters2006": _ref("Peters et al. 2006", "Peters JL, Sutton AJ, Jones DR et al. (2006). Comparison of Two Methods to Detect Publication Bias in Meta-analysis. JAMA 295(6):676-680.", doi="10.1001/jama.295.6.676"),
    "duval2000": _ref("Duval & Tweedie 2000", "Duval S, Tweedie R (2000). Trim and Fill: A Simple Funnel-Plot–Based Method of Testing and Adjusting for Publication Bias in Meta-Analysis. Biometrics 56(2):455-463.", doi="10.1111/j.0006-341X.2000.00455.x"),
    "dersimonian1986": _ref("DerSimonian & Laird 1986", "DerSimonian R, Laird N (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7(3):177-188.", doi="10.1016/0197-2456(86)90046-2"),
    "paule1982": _ref("Paule & Mandel 1982", "Paule RC, Mandel J (1982). Consensus Values and Weighting Factors. Journal of Research of the National Bureau of Standards 87(5):377-385.", doi="10.6028/jres.087.022"),
    "viechtbauer2010": _ref("Viechtbauer 2010", "Viechtbauer W (2010). Conducting Meta-Analyses in R with the metafor Package. Journal of Statistical Software 36(3):1-48.", doi="10.18637/jss.v036.i03"),
    "mantel1959": _ref("Mantel & Haenszel 1959", "Mantel N, Haenszel W (1959). Statistical Aspects of the Analysis of Data From Retrospective Studies of Disease. Journal of the National Cancer Institute 22(4):719-748.", doi="10.1093/jnci/22.4.719"),
    "yusuf1985": _ref("Yusuf et al. 1985", "Yusuf S, Peto R, Lewis J et al. (1985). Beta blockade during and after myocardial infarction: An overview of the randomized trials. Progress in Cardiovascular Diseases 27(5):335-371.", doi="10.1016/S0033-0620(85)80003-7"),
    "bradburn2007": _ref("Bradburn et al. 2007", "Bradburn MJ, Deeks JJ, Berlin JA et al. (2007). Much ado about nothing: a comparison of the performance of meta-analytical methods with rare events. Statistics in Medicine 26(1):53-77.", doi="10.1002/sim.2528"),
    "sweeting2004": _ref("Sweeting et al. 2004", "Sweeting MJ, Sutton AJ, Lambert PC (2004). What to add to nothing? Use and avoidance of continuity corrections in meta-analysis of sparse data. Statistics in Medicine 23(9):1351-1375.", doi="10.1002/sim.1761"),
    "hedges1981": _ref("Hedges 1981", "Hedges LV (1981). Distribution Theory for Glass's Estimator of Effect size and Related Estimators. Journal of Educational Statistics 6(2):107-128.", doi="10.3102/10769986006002107"),
    "hedges1999": _ref("Hedges et al. 1999", "Hedges LV, Gurevitch J, Curtis PS (1999). The meta-analysis of response ratios in experimental ecology. Ecology 80(4):1150-1156.", doi="10.1890/0012-9658(1999)080[1150:TMAORR]2.0.CO;2"),
    "deeks2002": _ref("Deeks 2002", "Deeks JJ (2002). Issues in the selection of a summary statistic for meta-analysis of clinical trials with binary outcomes. Statistics in Medicine 21(11):1575-1600.", doi="10.1002/sim.1188"),
    "sun2010": _ref("Sun et al. 2010", "Sun X, Briel M, Walter SD et al. (2010). Is a subgroup effect believable? Updating criteria to evaluate the credibility of subgroup analyses. BMJ 340:c117.", doi="10.1136/bmj.c117"),
    "thompson2002": _ref("Thompson & Higgins 2002", "Thompson SG, Higgins JPT (2002). How should meta-regression analyses be undertaken and interpreted? Statistics in Medicine 21(11):1559-1573.", doi="10.1002/sim.1187"),
    "burnham2002": _ref("Burnham & Anderson 2002", "Burnham KP, Anderson DR (2002). Model Selection and Multimodel Inference (2nd ed.). Springer.", doi="10.1007/b97636"),
    "hurvich1989": _ref("Hurvich & Tsai 1989", "Hurvich CM, Tsai CL (1989). Regression and time series model selection in small samples. Biometrika 76:297-307.", doi="10.1093/biomet/76.2.297"),
    "efron1987": _ref("Efron 1987", "Efron B (1987). Better Bootstrap Confidence Intervals. Journal of the American Statistical Association 82(397):171-185.", doi="10.1080/01621459.1987.10478410"),
    "diciccio1996": _ref("DiCiccio & Efron 1996", "DiCiccio TJ, Efron B (1996). Bootstrap confidence intervals. Statistical Science 11(3):189-228.", doi="10.1214/ss/1032280214"),
    "venzon1988": _ref("Venzon & Moolgavkar 1988", "Venzon DJ, Moolgavkar SH (1988). A Method for Computing Profile-Likelihood-Based Confidence Intervals. Applied Statistics 37(1):87-94.", doi="10.2307/2347496"),
    "huber1964": _ref("Huber 1964", "Huber PJ (1964). Robust Estimation of a Location Parameter. The Annals of Mathematical Statistics 35:73-101.", doi="10.1214/aoms/1177703732"),
    "koenker1978": _ref("Koenker & Bassett 1978", "Koenker R, Bassett G (1978). Regression Quantiles. Econometrica 46(1):33-50.", doi="10.2307/1913643"),
    "tibshirani1996": _ref("Tibshirani 1996", "Tibshirani R (1996). Regression Shrinkage and Selection Via the Lasso. Journal of the Royal Statistical Society Series B: Statistical Methodology 58:267-288.", doi="10.1111/j.2517-6161.1996.tb02080.x"),
    "friedman2010": _ref("Friedman et al. 2010", "Friedman J, Hastie T, Tibshirani R (2010). Regularization Paths for Generalized Linear Models via Coordinate Descent. Journal of Statistical Software 33(1):1-22.", doi="10.18637/jss.v033.i01"),
    "hastie2009": _ref("Hastie et al. 2009", "Hastie T, Tibshirani R, Friedman J (2009). The Elements of Statistical Learning. Springer Series in Statistics.", doi="10.1007/978-0-387-84858-7"),
    "davies1987": _ref("Davies 1987", "Davies RB (1987). Hypothesis testing when a nuisance parameter is present only under the alternative. Biometrika 74:33-43.", doi="10.1093/biomet/74.1.33"),
    "muggeo2003": _ref("Muggeo 2003", "Muggeo VMR (2003). Estimating regression models with unknown break-points. Statistics in Medicine 22:3055-3071.", doi="10.1002/sim.1545"),
    "warton2006": _ref("Warton et al. 2006", "Warton DI, Wright IJ, Falster DS et al. (2006). Bivariate line-fitting methods for allometry. Biological Reviews 81:259-291.", doi="10.1017/S1464793106007007"),
    "warton2012smatr": _ref("Warton et al. 2012 (smatr)", "Warton DI, Duursma RA, Falster DS et al. (2012). smatr 3– an R package for estimation and inference about allometric lines. Methods in Ecology and Evolution 3:257-259.", doi="10.1111/j.2041-210X.2011.00153.x"),
    "passing1983": _ref("Passing & Bablok 1983", "Passing H, Bablok W (1983). A New Biometrical Procedure for Testing the Equality of Measurements from Two Different Analytical Methods. Application of linear regression procedures for method comparison studies in Clinical Chemistry, Part I. Journal of Clinical Chemistry and Clinical Biochemistry 21(11):709-720.", doi="10.1515/cclm.1983.21.11.709"),
    "sen1968": _ref("Sen 1968", "Sen PK (1968). Estimates of the Regression Coefficient Based on Kendall's Tau. Journal of the American Statistical Association 63(324):1379-1389.", doi="10.1080/01621459.1968.10480934"),
    "siegel1982": _ref("Siegel 1982", "Siegel AF (1982). Robust regression using repeated medians. Biometrika 69:242-244.", doi="10.1093/biomet/69.1.242"),
    "ritz2015": _ref("Ritz et al. 2015", "Ritz C, Baty F, Streibig JC et al. (2015). Dose-Response Analysis Using R. PLoS ONE 10:e0146021.", doi="10.1371/journal.pone.0146021"),
    "oecd2006": _ref("OECD 2006", "OECD (2006). Current Approaches in the Statistical Analysis of Ecotoxicity Data. OECD Series on Testing and Assessment.", doi="10.1787/9789264085275-en"),
    "cleveland1979": _ref("Cleveland 1979", "Cleveland WS (1979). Robust Locally Weighted Regression and Smoothing Scatterplots. Journal of the American Statistical Association 74(368):829-836.", doi="10.1080/01621459.1979.10481038"),
    "cleveland1988": _ref("Cleveland & Devlin 1988", "Cleveland WS, Devlin SJ (1988). Locally Weighted Regression: An Approach to Regression Analysis by Local Fitting. Journal of the American Statistical Association 83(403):596-610.", doi="10.1080/01621459.1988.10478639"),
    "pinheiro2000": _ref("Pinheiro & Bates 2000", "Pinheiro JC, Bates DM (2000). Mixed-Effects Models in S and S-PLUS. 1st ed. Springer, New York.", doi="10.1007/b98882"),
    "bates2015": _ref("Bates et al. 2015", "Bates D, Mächler M, Bolker B, Walker S (2015). Fitting Linear Mixed-Effects Models Using lme4. Journal of Statistical Software 67(1):1-48.", doi="10.18637/jss.v067.i01"),
    # chapter 12 of the statistics book, fix round (each DOI looked up in Crossref on 2026-12-16; the ISBN of Sokal &
    # Rohlf in Open Library)
    "pepe1994": _ref("Pepe & Anderson 1994", "Pepe MS, Anderson GL (1994). A cautionary note on inference for marginal regression models with longitudinal data and general correlated response data. Communications in Statistics - Simulation and Computation 23(4):939-951.", doi="10.1080/03610919408813210"),
    "schielzeth2009": _ref("Schielzeth & Forstmeier 2009", "Schielzeth H, Forstmeier W (2009). Conclusions beyond support: overconfident estimates in mixed models. Behavioral Ecology 20(2):416-420.", doi="10.1093/beheco/arn145"),
    "belenky2003": _ref("Belenky et al. 2003", "Belenky G, Wesensten NJ, Thorne DR, Thomas ML, Sing HC, Redmond DP, Russo MB, Balkin TJ (2003). Patterns of performance degradation and restoration during sleep restriction and subsequent recovery: a sleep dose-response study. Journal of Sleep Research 12(1):1-12.", doi="10.1046/j.1365-2869.2003.00337.x"),
    "sokal1995": _ref("Sokal & Rohlf 1995", "Sokal RR, Rohlf FJ (1995). Biometry: The Principles and Practice of Statistics in Biological Research. 3rd ed. W.H. Freeman, New York.", url="https://openlibrary.org/isbn/0716724111"),
    "baayen2008": _ref("Baayen et al. 2008", "Baayen RH, Davidson DJ, Bates DM (2008). Mixed-effects modeling with crossed random effects for subjects and items. Journal of Memory and Language 59(4):390-412.", doi="10.1016/j.jml.2007.12.005"),
    "harville1977": _ref("Harville 1977", "Harville DA (1977). Maximum Likelihood Approaches to Variance Component Estimation and to Related Problems. Journal of the American Statistical Association 72:320-338.", doi="10.1080/01621459.1977.10480998"),
    "kenward1997": _ref("Kenward & Roger 1997", "Kenward MG, Roger JH (1997). Small Sample Inference for Fixed Effects from Restricted Maximum Likelihood. Biometrics 53(3):983-997.", doi="10.2307/2533558"),
    "halekoh2014": _ref("Halekoh & Højsgaard 2014", "Halekoh U, Højsgaard S (2014). A Kenward-Roger Approximation and Parametric Bootstrap Methods for Tests in Linear Mixed Models - The R Package pbkrtest. Journal of Statistical Software 59(9):1-32.", doi="10.18637/jss.v059.i09"),
    "dunnett1955": _ref("Dunnett 1955", "Dunnett CW (1955). A Multiple Comparison Procedure for Comparing Several Treatments with a Control. Journal of the American Statistical Association 50(272):1096-1121.", doi="10.1080/01621459.1955.10501294"),
    "olson1974": _ref("Olson 1974", "Olson CL (1974). Comparative Robustness of Six Tests in Multivariate Analysis of Variance. Journal of the American Statistical Association 69(348):894-908.", doi="10.1080/01621459.1974.10480224"),
    "olson1976": _ref("Olson 1976", "Olson CL (1976). On choosing a test statistic in multivariate analysis of variance. Psychological Bulletin 83(4):579-586.", doi="10.1037/0033-2909.83.4.579"),
    "mcnutt2003": _ref("McNutt et al. 2003", "McNutt LA, Wu C, Xue X, Hafner JP (2003). Estimating the Relative Risk in Cohort Studies and Clinical Trials of Common Outcomes. American Journal of Epidemiology 157(10):940-943.", doi="10.1093/aje/kwg074"),
    "gail1981": _ref("Gail et al. 1981", "Gail MH, Lubin JH, Rubinstein LV (1981). Likelihood calculations for matched case-control studies and survival studies with tied death times. Biometrika 68(3):703-707.", doi="10.1093/biomet/68.3.703"),
    "mccullagh1989": _ref("McCullagh & Nelder 1989", "McCullagh P, Nelder JA (1989). Generalized Linear Models (2nd ed.). Chapman and Hall, London.", doi="10.1007/978-1-4899-3242-6"),
    "wedderburn1974": _ref("Wedderburn 1974", "Wedderburn RWM (1974). Quasi-likelihood functions, generalized linear models, and the Gauss—Newton method. Biometrika 61(3):439-447.", doi="10.1093/biomet/61.3.439"),
    "mullahy1986": _ref("Mullahy 1986", "Mullahy J (1986). Specification and testing of some modified count data models. Journal of Econometrics 33(3):341-365.", doi="10.1016/0304-4076(86)90002-3"),
    "zeileis2008": _ref("Zeileis et al. 2008", "Zeileis A, Kleiber C, Jackman S (2008). Regression Models for Count Data in R. Journal of Statistical Software 27(8):1-25.", doi="10.18637/jss.v027.i08"),
    "lambert1992": _ref("Lambert 1992", "Lambert D (1992). Zero-Inflated Poisson Regression, with an Application to Defects in Manufacturing. Technometrics 34(1):1-14.", doi="10.2307/1269547"),
    "perperoglou2019": _ref("Perperoglou et al. 2019", "Perperoglou A, Sauerbrei W, Abrahamowicz M et al. (2019). A review of spline function procedures in R. BMC Medical Research Methodology 19:46.", doi="10.1186/s12874-019-0666-3"),
    "harrell2015": _ref("Harrell 2015", "Harrell FE (2015). Regression Modeling Strategies (2nd ed.). Springer Series in Statistics. Springer, Cham.", doi="10.1007/978-3-319-19425-7"),
    "greenland1986": _ref("Greenland et al. 1986", "Greenland S, Schlesselman JJ, Criqui MH (1986). The fallacy of employing standardized regression coefficients and correlations as measures of effect. American Journal of Epidemiology 123:203-208.", doi="10.1093/oxfordjournals.aje.a114229"),
    "gelman2008": _ref("Gelman 2008", "Gelman A (2008). Scaling regression inputs by dividing by two standard deviations. Statistics in Medicine 27:2865-2873.", doi="10.1002/sim.3107"),
    "box1964": _ref("Box & Cox 1964", "Box GEP, Cox DR (1964). An Analysis of Transformations. Journal of the Royal Statistical Society Series B: Statistical Methodology 26:211-243.", doi="10.1111/j.2517-6161.1964.tb00553.x"),
    "bernal2017": _ref("Lopez Bernal et al. 2017", "Lopez Bernal J, Cummins S, Gasparrini A (2017). Interrupted time series regression for the evaluation of public health interventions: a tutorial. International Journal of Epidemiology 46(1):348-355.", doi="10.1093/ije/dyw098"),
    "white1980": _ref("White 1980", "White H (1980). A Heteroskedasticity-Consistent Covariance Matrix Estimator and a Direct Test for Heteroskedasticity. Econometrica 48(4):817-838.", doi="10.2307/1912934"),
    "long2000": _ref("Long & Ervin 2000", "Long JS, Ervin LH (2000). Using Heteroscedasticity Consistent Standard Errors in the Linear Regression Model. The American Statistician 54:217-224.", doi="10.1080/00031305.2000.10474549"),
    "breusch1979": _ref("Breusch & Pagan 1979", "Breusch TS, Pagan AR (1979). A Simple Test for Heteroscedasticity and Random Coefficient Variation. Econometrica 47(5):1287-1294.", doi="10.2307/1911963"),
    "koenker1981": _ref("Koenker 1981", "Koenker R (1981). A note on studentizing a test for heteroscedasticity. Journal of Econometrics 17:107-112.", doi="10.1016/0304-4076(81)90062-2"),
    "langsrud2003": _ref("Langsrud 2003", "Langsrud Ø (2003). ANOVA for unbalanced data: Use Type II instead of Type III sums of squares. Statistics and Computing 13:163-167.", doi="10.1023/A:1023260610025"),
    "cook1977": _ref("Cook 1977", "Cook RD (1977). Detection of Influential Observation in Linear Regression. Technometrics 19:15-18.", doi="10.2307/1268249"),
    "shapiro1965": _ref("Shapiro & Wilk 1965", "Shapiro SS, Wilk MB (1965). An analysis of variance test for normality (complete samples). Biometrika 52:591-611.", doi="10.1093/biomet/52.3-4.591"),
    "brown1974": _ref("Brown & Forsythe 1974", "Brown MB, Forsythe AB (1974). Robust Tests for the Equality of Variances. Journal of the American Statistical Association 69(346):364-367.", doi="10.1080/01621459.1974.10482955"),
    "conover1981": _ref("Conover et al. 1981", "Conover WJ, Johnson ME, Johnson MM (1981). A Comparative Study of Tests for Homogeneity of Variances, with Applications to the Outer Continental Shelf Bidding Data. Technometrics 23(4):351-361.", doi="10.1080/00401706.1981.10487680"),
    "cochran1954": _ref("Cochran 1954", "Cochran WG (1954). Some Methods for Strengthening the Common χ² Tests. Biometrics 10(4):417-451.", doi="10.2307/3001616"),
    "campbell2007": _ref("Campbell 2007", "Campbell I (2007). Chi-squared and Fisher–Irwin tests of two-by-two tables with small sample recommendations. Statistics in Medicine 26(19):3661-3675.", doi="10.1002/sim.2832"),
    "haviland1990": _ref("Haviland 1990", "Haviland MG (1990). Yates's correction for continuity and the analysis of 2 × 2 contingency tables. Statistics in Medicine 9(4):363-367.", doi="10.1002/sim.4780090403"),
    "thompson1936": _ref("Thompson 1936", "Thompson WR (1936). On Confidence Ranges for the Median and Other Expectation Distributions for Populations of Unknown Distribution Form. The Annals of Mathematical Statistics 7:122-128.", doi="10.1214/aoms/1177732502"),
    "best1975": _ref("Best & Roberts 1975", "Best DJ, Roberts DE (1975). Algorithm AS 89: The Upper Tail Probabilities of Spearman's Rho. Applied Statistics 24:377-379.", doi="10.2307/2347111"),
    "mann1947": _ref("Mann & Whitney 1947", "Mann HB, Whitney DR (1947). On a Test of Whether one of Two Random Variables is Stochastically Larger than the Other. The Annals of Mathematical Statistics 18(1):50-60.", doi="10.1214/aoms/1177730491"),
    "wilcoxon1945": _ref("Wilcoxon 1945", "Wilcoxon F (1945). Individual Comparisons by Ranking Methods. Biometrics Bulletin 1(6):80-83.", doi="10.2307/3001968"),
    "kruskal1952": _ref("Kruskal & Wallis 1952", "Kruskal WH, Wallis WA (1952). Use of Ranks in One-Criterion Variance Analysis. Journal of the American Statistical Association 47(260):583-621.", doi="10.1080/01621459.1952.10483441"),
    "kramer1956": _ref("Kramer 1956", "Kramer CY (1956). Extension of Multiple Range Tests to Group Means with Unequal Numbers of Replications. Biometrics 12(3):307-310.", doi="10.2307/3001469"),
    "games1976": _ref("Games & Howell 1976", "Games PA, Howell JF (1976). Pairwise Multiple Comparison Procedures with Unequal N’s and/or Variances: A Monte Carlo Study. Journal of Educational Statistics 1(2):113-125.", doi="10.3102/10769986001002113"),
    "dunn1964": _ref("Dunn 1964", "Dunn OJ (1964). Multiple Comparisons Using Rank Sums. Technometrics 6(3):241-252.", doi="10.1080/00401706.1964.10490181"),
    "fisher1915": _ref("Fisher 1915", "Fisher RA (1915). Frequency Distribution of the Values of the Correlation Coefficient in Samples from an Indefinitely Large Population. Biometrika 10(4):507-521.", doi="10.2307/2331838"),
    "bonett2000": _ref("Bonett & Wright 2000", "Bonett DG, Wright TA (2000). Sample Size Requirements for Estimating Pearson, Kendall and Spearman Correlations. Psychometrika 65:23-28.", doi="10.1007/BF02294183"),
    "mcnemar1947": _ref("McNemar 1947", "McNemar Q (1947). Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages. Psychometrika 12(2):153-157.", doi="10.1007/BF02295996"),
    "fagerland2013": _ref("Fagerland et al. 2013", "Fagerland MW, Lydersen S, Laake P (2013). The McNemar test for binary matched-pairs data: mid-p and asymptotic are better than exact conditional. BMC Medical Research Methodology 13:91.", doi="10.1186/1471-2288-13-91"),
    "clopper1934": _ref("Clopper & Pearson 1934", "Clopper CJ, Pearson ES (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. Biometrika 26(4):404-413.", doi="10.1093/biomet/26.4.404"),
    "garwood1936": _ref("Garwood 1936", "Garwood F (1936). (i) Fiducial Limits for the Poisson Distribution. Biometrika 28(3-4):437-442.", doi="10.1093/biomet/28.3-4.437"),
    "katz1978": _ref("Katz et al. 1978", "Katz D, Baptista J, Azen SP et al. (1978). Obtaining Confidence Intervals for the Risk Ratio in Cohort Studies. Biometrics 34(3):469-474.", doi="10.2307/2530610"),
    "woolf1955": _ref("Woolf 1955", "Woolf B (1955). On estimating the relation between blood group and disease. Annals of Human Genetics 19(4):251-253.", doi="10.1111/j.1469-1809.1955.tb01348.x"),
    "newcombe1998": _ref("Newcombe 1998", "Newcombe RG (1998). Interval estimation for the difference between independent proportions: comparison of eleven methods. Statistics in Medicine 17(8):873-890.", doi="10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I"),
    "wald1940": _ref("Wald & Wolfowitz 1940", "Wald A, Wolfowitz J (1940). On a Test Whether Two Samples are from the Same Population. The Annals of Mathematical Statistics 11(2):147-162.", doi="10.1214/aoms/1177731909"),
    "mann1945": _ref("Mann 1945", "Mann HB (1945). Nonparametric Tests Against Trend. Econometrica 13(3):245-259.", doi="10.2307/1907187"),
    "hamed1998": _ref("Hamed & Ramachandra Rao 1998", "Hamed KH, Ramachandra Rao A (1998). A modified Mann-Kendall trend test for autocorrelated data. Journal of Hydrology 204(1-4):182-196.", doi="10.1016/S0022-1694(97)00125-X"),
    "dickey1979": _ref("Dickey & Fuller 1979", "Dickey DA, Fuller WA (1979). Distribution of the Estimators for Autoregressive Time Series with a Unit Root. Journal of the American Statistical Association 74(366):427-431.", doi="10.1080/01621459.1979.10482531"),
    "mackinnon1994": _ref("MacKinnon 1994", "MacKinnon JG (1994). Approximate asymptotic distribution functions for unit-root and cointegration tests. Journal of Business & Economic Statistics 12(2):167-176.", doi="10.1080/07350015.1994.10510005"),
    "said1984": _ref("Said & Dickey 1984", "Said SE, Dickey DA (1984). Testing for unit roots in autoregressive-moving average models of unknown order. Biometrika 71(3):599-607.", doi="10.1093/biomet/71.3.599"),
    "murray1994": _ref("Murray 1994", "Murray MP (1994). A Drunk and Her Dog: An Illustration of Cointegration and Error Correction. The American Statistician 48(1):37-39.", doi="10.1080/00031305.1994.10476017"),
    "li2004": _ref("Li & Racine 2004", "Li Q, Racine J (2004). Cross-validated local linear nonparametric regression. Statistica Sinica 14(2):485-512.", url="https://www3.stat.sinica.edu.tw/statistica/j14n2/j14n29/j14n29.html"),
    "tukey1977": _ref("Tukey 1977", "Tukey JW (1977). Exploratory Data Analysis. Addison-Wesley, Reading, MA.", url="https://openlibrary.org/isbn/0201076160"),
    "mackinnon1996": _ref("MacKinnon 1996", "MacKinnon JG (1996). Numerical distribution functions for unit root and cointegration tests. Journal of Applied Econometrics 11(6):601-618.", doi="10.1002/(SICI)1099-1255(199611)11:6<601::AID-JAE417>3.0.CO;2-T"),
    "kwiatkowski1992": _ref("Kwiatkowski et al. 1992", "Kwiatkowski D, Phillips PCB, Schmidt P, Shin Y (1992). Testing the null hypothesis of stationarity against the alternative of a unit root. Journal of Econometrics 54(1-3):159-178.", doi="10.1016/0304-4076(92)90104-Y"),
    "killick2012": _ref("Killick et al. 2012", "Killick R, Fearnhead P, Eckley IA (2012). Optimal Detection of Changepoints With a Linear Computational Cost. Journal of the American Statistical Association 107(500):1590-1598.", doi="10.1080/01621459.2012.737745"),
    "welch1967": _ref("Welch 1967", "Welch P (1967). The use of fast Fourier transform for the estimation of power spectra: A method based on time averaging over short, modified periodograms. IEEE Transactions on Audio and Electroacoustics 15(2):70-73.", doi="10.1109/TAU.1967.1161901"),
    "gustafsson1996": _ref("Gustafsson 1996", "Gustafsson F (1996). Determining the initial states in forward-backward filtering. IEEE Transactions on Signal Processing 44:988-992.", doi="10.1109/78.492552"),
    "savitzky1964": _ref("Savitzky & Golay 1964", "Savitzky A, Golay MJE (1964). Smoothing and Differentiation of Data by Simplified Least Squares Procedures. Analytical Chemistry 36(8):1627-1639.", doi="10.1021/ac60214a047"),
    "hyndman2006": _ref("Hyndman & Koehler 2006", "Hyndman RJ, Koehler AB (2006). Another look at measures of forecast accuracy. International Journal of Forecasting 22(4):679-688.", doi="10.1016/j.ijforecast.2006.03.001"),
    "ljung1978": _ref("Ljung & Box 1978", "Ljung GM, Box GEP (1978). On a measure of lack of fit in time series models. Biometrika 65(2):297-303.", doi="10.1093/biomet/65.2.297"),
    "bartlett1946": _ref("Bartlett 1946", "Bartlett MS (1946). On the Theoretical Specification and Sampling Properties of Autocorrelated Time-Series. Journal of the Royal Statistical Society Series B: Statistical Methodology 8(1):27-41.", doi="10.2307/2983611"),
    "crameri2020": _ref("Crameri et al. 2020", "Crameri F, Shephard GE, Heron PJ (2020). The misuse of colour in science communication. Nature Communications 11:5444.", doi="10.1038/s41467-020-19160-7"),
    "nunez2018": _ref("Nuñez et al. 2018", "Nuñez JR, Anderton CR, Renslow RS (2018). Optimizing colormaps with consideration for color vision deficiency to enable accurate interpretation of scientific data. PLoS ONE 13:e0199239.", doi="10.1371/journal.pone.0199239"),
    "cumming2007": _ref("Cumming et al. 2007", "Cumming G, Fidler F, Vaux DL (2007). Error bars in experimental biology. The Journal of Cell Biology 177:7-11.", doi="10.1083/jcb.200611141"),
    "scott1979": _ref("Scott 1979", "Scott DW (1979). On optimal and data-based histograms. Biometrika 66:605-610.", doi="10.1093/biomet/66.3.605"),
    "sturges1926": _ref("Sturges 1926", "Sturges HA (1926). The Choice of a Class Interval. Journal of the American Statistical Association 21:65-66.", doi="10.1080/01621459.1926.10502161"),
    "freedman1981": _ref("Freedman & Diaconis 1981", "Freedman D, Diaconis P (1981). On the histogram as a density estimator: L2 theory. Zeitschrift für Wahrscheinlichkeitstheorie und Verwandte Gebiete 57:453-476.", doi="10.1007/BF01025868"),
    "silverman1986": _ref("Silverman 1986", "Silverman BW (1986; reprinted 2018). Density Estimation for Statistics and Data Analysis. Chapman and Hall.", doi="10.1201/9781315140919"),
    "wilk1968": _ref("Wilk & Gnanadesikan 1968", "Wilk MB, Gnanadesikan R (1968). Probability plotting methods for the analysis of data. Biometrika 55:1-17.", doi="10.1093/biomet/55.1.1"),
    "jolliffe2016": _ref("Jolliffe & Cadima 2016", "Jolliffe IT, Cadima J (2016). Principal component analysis: a review and recent developments. Philosophical Transactions of the Royal Society A: Mathematical, Physical and Engineering Sciences 374(2065):20150202.", doi="10.1098/rsta.2015.0202"),
    "bray1957": _ref("Bray & Curtis 1957", "Bray JR, Curtis JT (1957). An Ordination of the Upland Forest Communities of Southern Wisconsin. Ecological Monographs 27:325-349.", doi="10.2307/1942268"),
    "anderson2001": _ref("Anderson 2001", "Anderson MJ (2001). A new method for non-parametric multivariate analysis of variance. Austral Ecology 26(1):32-46.", doi="10.1111/j.1442-9993.2001.01070.pp.x"),
    "kruskal1964": _ref("Kruskal 1964", "Kruskal JB (1964). Multidimensional Scaling by Optimizing Goodness of Fit to a Nonmetric Hypothesis. Psychometrika 29(1):1-27.", doi="10.1007/BF02289565"),
    "clarke1993": _ref("Clarke 1993", "Clarke KR (1993). Non-parametric multivariate analyses of changes in community structure. Australian Journal of Ecology 18(1):117-143.", doi="10.1111/j.1442-9993.1993.tb00438.x"),
    "ward1963": _ref("Ward 1963", "Ward JH (1963). Hierarchical Grouping to Optimize an Objective Function. Journal of the American Statistical Association 58:236-244.", doi="10.1080/01621459.1963.10500845"),
    "rousseeuw1987": _ref("Rousseeuw 1987", "Rousseeuw PJ (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. Journal of Computational and Applied Mathematics 20:53-65.", doi="10.1016/0377-0427(87)90125-7"),
    "harrell1996": _ref("Harrell et al. 1996", "Harrell FE, Lee KL, Mark DB (1996). Multivariable prognostic models: issues in developing models, evaluating assumptions and adequacy, and measuring and reducing errors. Statistics in Medicine 15(4):361-387.", doi="10.1002/(SICI)1097-0258(19960229)15:4<361::AID-SIM168>3.0.CO;2-4"),
    "therneau2000": _ref("Therneau & Grambsch 2000", "Therneau TM, Grambsch PM (2000). Modeling Survival Data: Extending the Cox Model. Statistics for Biology and Health. Springer, New York.", doi="10.1007/978-1-4757-3294-8"),
    "hosmer1997": _ref("Hosmer et al. 1997", "Hosmer DW, Hosmer T, Le Cessie S et al. (1997). A comparison of goodness-of-fit tests for the logistic regression model. Statistics in Medicine 16:965-980.", doi="10.1002/(SICI)1097-0258(19970515)16:9<965::AID-SIM509>3.0.CO;2-O"),
    "cox1958": _ref("Cox 1958", "Cox DR (1958). Two further applications of a model for binary regression. Biometrika 45(3/4):562-565.", doi="10.1093/biomet/45.3-4.562"),
    "vergouwe2005": _ref("Vergouwe et al. 2005", "Vergouwe Y, Steyerberg EW, Eijkemans MJC, Habbema JDF (2005). Substantial effective sample sizes were required for external validation studies of predictive logistic regression models. Journal of Clinical Epidemiology 58(5):475-483.", doi="10.1016/j.jclinepi.2004.06.017"),
    "vancalster2019": _ref("Van Calster et al. 2019", "Van Calster B, McLernon DJ, van Smeden M et al. (2019). Calibration: the Achilles heel of predictive analytics. BMC Medicine 17(1):230.", doi="10.1186/s12916-019-1466-7"),
    "nagelkerke1991": _ref("Nagelkerke 1991", "Nagelkerke NJD (1991). A note on a general definition of the coefficient of determination. Biometrika 78:691-692.", doi="10.1093/biomet/78.3.691"),
    "tjur2009": _ref("Tjur 2009", "Tjur T (2009). Coefficients of Determination in Logistic Regression Models—A New Proposal: The Coefficient of Discrimination. The American Statistician 63:366-372.", doi="10.1198/tast.2009.08210"),
    "zuur2010": _ref("Zuur et al. 2010", "Zuur AF, Ieno EN, Elphick CS (2010). A protocol for data exploration to avoid common statistical problems. Methods in Ecology and Evolution 1:3-14.", doi="10.1111/j.2041-210X.2009.00001.x"),
    "bolker2009": _ref("Bolker et al. 2009", "Bolker BM, Brooks ME, Clark CJ et al. (2009). Generalized linear mixed models: a practical guide for ecology and evolution. Trends in Ecology & Evolution 24(3):127-135.", doi="10.1016/j.tree.2008.10.008"),
    "ohara2010": _ref("O'Hara & Kotze 2010", "O'Hara RB, Kotze DJ (2010). Do not log-transform count data. Methods in Ecology and Evolution 1(2):118-122.", doi="10.1111/j.2041-210X.2010.00021.x"),
    "harrison2018": _ref("Harrison et al. 2018", "Harrison XA, Donaldson L, Correa-Cano ME et al. (2018). A brief introduction to mixed effects modelling and multi-model inference in ecology. PeerJ 6:e4794.", doi="10.7717/peerj.4794"),
    "liang1986": _ref("Liang & Zeger 1986", "Liang KY, Zeger SL (1986). Longitudinal data analysis using generalized linear models. Biometrika 73(1):13-22.", doi="10.1093/biomet/73.1.13"),
    "luke2017": _ref("Luke 2017", "Luke SG (2017). Evaluating significance in linear mixed-effects models in R. Behavior Research Methods 49(4):1494-1502.", doi="10.3758/s13428-016-0809-y"),
    "wood2011": _ref("Wood 2011", "Wood SN (2011). Fast Stable Restricted Maximum Likelihood and Marginal Likelihood Estimation of Semiparametric Generalized Linear Models. Journal of the Royal Statistical Society Series B: Statistical Methodology 73:3-36.", doi="10.1111/j.1467-9868.2010.00749.x"),
    "bollen1990": _ref("Bollen & Jackman 1990", "Bollen KA, Jackman RW (1990). Regression diagnostics: an expository treatment of outliers and influential cases. In Fox J, Long JS (eds.), Modern Methods of Data Analysis, pp. 257-291. Sage, Newbury Park, CA (ISBN 0-8039-3366-5).", url="https://ci.nii.ac.jp/ncid/BA10580603"),
    "bollen1985": _ref("Bollen & Jackman 1985", "Bollen KA, Jackman RW (1985). Regression Diagnostics. Sociological Methods & Research 13:510-542.", doi="10.1177/0049124185013004004"),
    "hartigan1979": _ref("Hartigan & Wong 1979", "Hartigan JA, Wong MA (1979). Algorithm AS 136: A K-Means Clustering Algorithm. Applied Statistics 28(1):100-108.", doi="10.2307/2346830"),
    "moritz2000": _ref("Moritz 2000", "Moritz H (2000). Geodetic Reference System 1980. Journal of Geodesy 74(1):128-133.", doi="10.1007/s001900050278"),
    "jain2010": _ref("Jain 2010", "Jain AK (2010). Data clustering: 50 years beyond K-means. Pattern Recognition Letters 31(8):651-666.", doi="10.1016/j.patrec.2009.09.011"),
    "huttenlocher1993": _ref("Huttenlocher et al. 1993", "Huttenlocher DP, Klanderman GA, Rucklidge WJ (1993). Comparing images using the Hausdorff distance. IEEE Transactions on Pattern Analysis and Machine Intelligence 15(9):850-863.", doi="10.1109/34.232073"),
    "faith1987": _ref("Faith et al. 1987", "Faith DP, Minchin PR, Belbin L (1987). Compositional dissimilarity as a robust measure of ecological distance. Vegetatio 69(1-3):57-68.", doi="10.1007/BF00038687"),
    "anderson2006": _ref("Anderson 2006", "Anderson MJ (2006). Distance-Based Tests for Homogeneity of Multivariate Dispersions. Biometrics 62(1):245-253.", doi="10.1111/j.1541-0420.2005.00440.x"),
    "warton2012": _ref("Warton, Wright & Wang 2012", "Warton DI, Wright ST, Wang Y (2012). Distance-based multivariate analyses confound location and dispersion effects. Methods in Ecology and Evolution 3(1):89-101.", doi="10.1111/j.2041-210X.2011.00127.x"),
    "feldt1965": _ref("Feldt 1965", "Feldt LS (1965). The Approximate Sampling Distribution of Kuder-Richardson Reliability Coefficient Twenty. Psychometrika 30(3):357-370.", doi="10.1007/BF02289499"),
    "feldt1987": _ref("Feldt et al. 1987", "Feldt LS, Woodruff DJ, Salih FA (1987). Statistical inference for coefficient alpha. Applied Psychological Measurement 11(1):93-103.", doi="10.1177/014662168701100107"),
    "cronbach1951": _ref("Cronbach 1951", "Cronbach LJ (1951). Coefficient Alpha and the Internal Structure of Tests. Psychometrika 16(3):297-334.", doi="10.1007/BF02310555"),
    "fleiss1971": _ref("Fleiss 1971", "Fleiss JL (1971). Measuring nominal scale agreement among many raters. Psychological Bulletin 76(5):378-382.", doi="10.1037/h0031619"),
    "sison1995": _ref("Sison & Glaz 1995", "Sison CP, Glaz J (1995). Simultaneous Confidence Intervals and Sample Size Determination for Multinomial Proportions. Journal of the American Statistical Association 90(429):366-369.", doi="10.1080/01621459.1995.10476521"),
    "zou2007": _ref("Zou 2007", "Zou GY (2007). Toward using confidence intervals to compare correlations. Psychological Methods 12:399-413.", doi="10.1037/1082-989X.12.4.399"),
    "steiger1980": _ref("Steiger 1980", "Steiger JH (1980). Tests for comparing elements of a correlation matrix. Psychological Bulletin 87:245-251.", doi="10.1037/0033-2909.87.2.245"),
    "lin1989": _ref("Lin 1989", "Lin LIK (1989). A Concordance Correlation Coefficient to Evaluate Reproducibility. Biometrics 45(1):255-268.", doi="10.2307/2532051"),
    "friedman1937": _ref("Friedman 1937", "Friedman M (1937). The Use of Ranks to Avoid the Assumption of Normality Implicit in the Analysis of Variance. Journal of the American Statistical Association 32(200):675-701.", doi="10.1080/01621459.1937.10503522"),
    "cochran1950": _ref("Cochran 1950", "Cochran WG (1950). The comparison of percentages in matched samples. Biometrika 37(3-4):256-266.", doi="10.1093/biomet/37.3-4.256"),
    "bowker1948": _ref("Bowker 1948", "Bowker AH (1948). A Test for Symmetry in Contingency Tables. Journal of the American Statistical Association 43(244):572-574.", doi="10.1080/01621459.1948.10483284"),
    "scholz1987": _ref("Scholz & Stephens 1987", "Scholz FW, Stephens MA (1987). K-Sample Anderson–Darling Tests. Journal of the American Statistical Association 82(399):918-924.", doi="10.1080/01621459.1987.10478517"),
    "massey1951": _ref("Massey 1951", "Massey FJ (1951). The Kolmogorov-Smirnov Test for Goodness of Fit. Journal of the American Statistical Association 46:68-78.", doi="10.1080/01621459.1951.10500769"),
    "hodges1963": _ref("Hodges & Lehmann 1963", "Hodges JL, Lehmann EL (1963). Estimates of Location Based on Rank Tests. The Annals of Mathematical Statistics 34(2):598-611.", doi="10.1214/aoms/1177704172"),
    "fagerland2009": _ref("Fagerland & Sandvik 2009", "Fagerland MW, Sandvik L (2009). The Wilcoxon–Mann–Whitney test under scrutiny. Statistics in Medicine 28:1487-1497.", doi="10.1002/sim.3561"),
    "fay2010": _ref("Fay & Proschan 2010", "Fay MP, Proschan MA (2010). Wilcoxon-Mann-Whitney or t-test? On assumptions for hypothesis tests and multiple interpretations of decision rules. Statistics Surveys 4:1-39.", doi="10.1214/09-SS051"),
    "eldridge2006": _ref("Eldridge et al. 2006", "Eldridge SM, Ashby D, Kerry S (2006). Sample size for cluster randomized trials: effect of coefficient of variation of cluster size and analysis method. International Journal of Epidemiology 35(5):1292-1300.", doi="10.1093/ije/dyl129"),
    "hsieh2000": _ref("Hsieh & Lavori 2000", "Hsieh FY, Lavori PW (2000). Sample-Size Calculations for the Cox Proportional Hazards Regression Model with Nonbinary Covariates. Controlled Clinical Trials 21(6):552-560.", doi="10.1016/S0197-2456(00)00104-5"),
    "rubin1987": _ref("Rubin 1987", "Rubin DB (1987). Multiple Imputation for Nonresponse in Surveys. Wiley Series in Probability and Statistics.", doi="10.1002/9780470316696"),
    "barnard1999": _ref("Barnard & Rubin 1999", "Barnard J, Rubin DB (1999). Small-sample degrees of freedom with multiple imputation. Biometrika 86:948-955.", doi="10.1093/biomet/86.4.948"),
    "vanbuuren2011": _ref("van Buuren & Groothuis-Oudshoorn 2011", "van Buuren S, Groothuis-Oudshoorn K (2011). mice: Multivariate Imputation by Chained Equations in R. Journal of Statistical Software 45(3):1-67.", doi="10.18637/jss.v045.i03"),
    "white2011": _ref("White et al. 2011", "White IR, Royston P, Wood AM (2011). Multiple imputation using chained equations: Issues and guidance for practice. Statistics in Medicine 30:377-399.", doi="10.1002/sim.4067"),
    "ferrari2004": _ref("Ferrari & Cribari-Neto 2004", "Ferrari S, Cribari-Neto F (2004). Beta Regression for Modelling Rates and Proportions. Journal of Applied Statistics 31(7):799-815.", doi="10.1080/0266476042000214501"),
    "mccullagh1980": _ref("McCullagh 1980", "McCullagh P (1980). Regression Models for Ordinal Data. Journal of the Royal Statistical Society Series B: Statistical Methodology 42(2):109-127.", doi="10.1111/j.2517-6161.1980.tb01109.x"),
    "verhoef2007": _ref("Ver Hoef & Boveng 2007", "Ver Hoef JM, Boveng PL (2007). Quasi-poisson vs. negative binomial regression: how should we model overdispersed count data? Ecology 88(11):2766-2772.", doi="10.1890/07-0043.1"),
    "satterthwaite1946": _ref("Satterthwaite 1946", "Satterthwaite FE (1946). An Approximate Distribution of Estimates of Variance Components. Biometrics Bulletin 2(6):110-114.", doi="10.2307/3002019"),
    "arelbundock2024": _ref("Arel-Bundock et al. 2024", "Arel-Bundock V, Greifer N, Heiss A (2024). How to Interpret Statistical Models Using marginaleffects for R and Python. Journal of Statistical Software 111(9):1-32.", doi="10.18637/jss.v111.i09"),
    "searle1980": _ref("Searle et al. 1980", "Searle SR, Speed FM, Milliken GA (1980). Population Marginal Means in the Linear Model: An Alternative to Least Squares Means. The American Statistician 34(4):216-221.", doi="10.1080/00031305.1980.10483031"),
    "mancl2001": _ref("Mancl & DeRouen 2001", "Mancl LA, DeRouen TA (2001). A Covariance Estimator for GEE with Improved Small-Sample Properties. Biometrics 57(1):126-134.", doi="10.1111/j.0006-341X.2001.00126.x"),
    "hubbard2010": _ref("Hubbard et al. 2010", "Hubbard AE, Ahern J, Fleischer NL et al. (2010). To GEE or Not to GEE. Epidemiology 21(4):467-474.", doi="10.1097/EDE.0b013e3181caeb90"),
    "mackinnon1985": _ref("MacKinnon & White 1985", "MacKinnon JG, White H (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. Journal of Econometrics 29:305-325.", doi="10.1016/0304-4076(85)90158-7"),
    "peduzzi1996": _ref("Peduzzi et al. 1996", "Peduzzi P, Concato J, Kemper E et al. (1996). A simulation study of the number of events per variable in logistic regression analysis. Journal of Clinical Epidemiology 49(12):1373-1379.", doi="10.1016/S0895-4356(96)00236-3"),
    "vittinghoff2007": _ref("Vittinghoff & McCulloch 2007", "Vittinghoff E, McCulloch CE (2007). Relaxing the Rule of Ten Events per Variable in Logistic and Cox Regression. American Journal of Epidemiology 165:710-718.", doi="10.1093/aje/kwk052"),
    "albert1984": _ref("Albert & Anderson 1984", "Albert A, Anderson JA (1984). On the existence of maximum likelihood estimates in logistic regression models. Biometrika 71(1):1-10.", doi="10.1093/biomet/71.1.1"),
    "godfrey1988": _ref("Godfrey 1988", "Godfrey LG (1988). Misspecification Tests in Econometrics: The Lagrange Multiplier Principle and Other Approaches. Cambridge University Press.", doi="10.1017/CCOL0521266165"),
    "mcfadden1974": _ref("McFadden 1974", "McFadden D (1974). Conditional logit analysis of qualitative choice behavior. In Zarembka P (ed.), Frontiers in Econometrics, pp. 105-142. Academic Press, New York.", url="https://eml.berkeley.edu/reprints/mcfadden/zarembka.pdf"),
    "obrien2007": _ref("O'Brien 2007", "O'Brien RM (2007). A Caution Regarding Rules of Thumb for Variance Inflation Factors. Quality & Quantity 41:673-690.", doi="10.1007/s11135-006-9018-6"),
    "davison1997": _ref("Davison & Hinkley 1997", "Davison AC, Hinkley DV (1997). Bootstrap Methods and their Application. 1st ed. (Cambridge Series in Statistical and Probabilistic Mathematics 1). Cambridge University Press, Cambridge.", doi="10.1017/CBO9780511802843"),
    "breiman1992": _ref("Breiman & Spector 1992", "Breiman L, Spector P (1992). Submodel Selection and Evaluation in Regression. The X-Random Case. International Statistical Review / Revue Internationale de Statistique 60(3):291-319.", doi="10.2307/1403680"),
    "winters1960": _ref("Winters 1960", "Winters PR (1960). Forecasting Sales by Exponentially Weighted Moving Averages. Management Science 6(3):324-342.", doi="10.1287/mnsc.6.3.324"),
    "hyndman2008": _ref("Hyndman et al. 2008", "Hyndman RJ, Koehler AB, Ord JK, Snyder RD (2008). Forecasting with Exponential Smoothing: The State Space Approach. Springer Series in Statistics. Springer, Berlin, Heidelberg.", doi="10.1007/978-3-540-71918-2"),
    "hirsch1982": _ref("Hirsch et al. 1982", "Hirsch RM, Slack JR, Smith RA (1982). Techniques of trend analysis for monthly water quality data. Water Resources Research 18(1):107-121.", doi="10.1029/WR018i001p00107"),
    "yue2002": _ref("Yue et al. 2002", "Yue S, Pilon P, Phinney B et al. (2002). The influence of autocorrelation on the ability to detect trend in hydrological series. Hydrological Processes 16:1807-1829.", doi="10.1002/hyp.1095"),
    "zhang2007": _ref("Zhang & Siegmund 2007", "Zhang NR, Siegmund DO (2007). A Modified Bayes Information Criterion with Applications to the Analysis of Comparative Genomic Hybridization Data. Biometrics 63(1):22-32.", doi="10.1111/j.1541-0420.2006.00662.x"),
    "fox2019": _ref("Fox & Weisberg 2019", "Fox J, Weisberg S (2019). An R Companion to Applied Regression (3rd ed.). Sage, Thousand Oaks, CA.", url="https://www.john-fox.ca/Companion/"),
    "larsen1972": _ref("Larsen & McCleary 1972", "Larsen WA, McCleary SJ (1972). The Use of Partial Residual Plots in Regression Analysis. Technometrics 14(3):781-790.", doi="10.1080/00401706.1972.10488966"),
    "velleman1981": _ref("Velleman & Welsch 1981", "Velleman PF, Welsch RE (1981). Efficient Computing of Regression Diagnostics. The American Statistician 35(4):234-242.", doi="10.1080/00031305.1981.10479362"),
    "pettitt1979": _ref("Pettitt 1979", "Pettitt AN (1979). A Non-Parametric Approach to the Change-Point Problem. Journal of the Royal Statistical Society Series C: Applied Statistics 28(2):126-135.", doi="10.2307/2346729"),
    "cobb1978": _ref("Cobb 1978", "Cobb GW (1978). The problem of the Nile: Conditional solution to a changepoint problem. Biometrika 65(2):243-251.", doi="10.1093/biomet/65.2.243"),
    "killick2014": _ref("Killick & Eckley 2014", "Killick R, Eckley IA (2014). changepoint: An R Package for Changepoint Analysis. Journal of Statistical Software 58(3):1-19.", doi="10.18637/jss.v058.i03"),
    "wong2011": _ref("Wong 2011", "Wong B (2011). Points of view: Color blindness. Nature Methods 8:441-441.", doi="10.1038/nmeth.1618"),
    "liu2018": _ref("Liu & Heer 2018", "Liu Y, Heer J (2018). Somewhere Over the Rainbow. Proceedings of the 2018 CHI Conference on Human Factors in Computing Systems:1-12.", doi="10.1145/3173574.3174172"),
    "harrower2003": _ref("Harrower & Brewer 2003", "Harrower M, Brewer CA (2003). ColorBrewer.org: An Online Tool for Selecting Colour Schemes for Maps. The Cartographic Journal 40:27-37.", doi="10.1179/000870403235002042"),
    "scott1992": _ref("Scott 1992", "Scott DW (1992). Multivariate Density Estimation. Wiley Series in Probability and Statistics.", doi="10.1002/9780470316849"),
    "hintze1998": _ref("Hintze & Nelson 1998", "Hintze JL, Nelson RD (1998). Violin Plots: A Box Plot-Density Trace Synergism. The American Statistician 52:181-184.", doi="10.1080/00031305.1998.10480559"),
    "filliben1975": _ref("Filliben 1975", "Filliben JJ (1975). The Probability Plot Correlation Coefficient Test for Normality. Technometrics 17:111-117.", doi="10.1080/00401706.1975.10489279"),
    "newman2012": _ref("Newman & Scholl 2012", "Newman GE, Scholl BJ (2012). Bar graphs depicting averages are perceptually misinterpreted: The within-the-bar bias. Psychonomic Bulletin & Review 19:601-607.", doi="10.3758/s13423-012-0247-5"),
    "lewis2001": _ref("Lewis & Clarke 2001", "Lewis S, Clarke M (2001). Forest plots: trying to see the wood and the trees. BMJ 322(7300):1479-1480.", doi="10.1136/bmj.322.7300.1479"),
    "sterne2001": _ref("Sterne & Egger 2001", "Sterne JAC, Egger M (2001). Funnel plots for detecting bias in meta-analysis. Journal of Clinical Epidemiology 54(10):1046-1055.", doi="10.1016/S0895-4356(01)00377-8"),
    "klein2003": _ref("Klein & Moeschberger 2003", "Klein JP, Moeschberger ML (2003). Survival Analysis: Techniques for Censored and Truncated Data (2nd ed.). Statistics for Biology and Health. Springer, New York.", doi="10.1007/b97377"),
    "cutler1958": _ref("Cutler & Ederer 1958", "Cutler SJ, Ederer F (1958). Maximum utilization of the life table method in analyzing survival. Journal of Chronic Diseases 8(6):699-712.", doi="10.1016/0021-9681(58)90126-7"),
    "partlett2017": _ref("Partlett & Riley 2017", "Partlett C, Riley RD (2017). Random effects meta-analysis: Coverage performance of 95 % confidence and prediction intervals following REML estimation. Statistics in Medicine 36(2):301-317.", doi="10.1002/sim.7140"),
    "borenstein2013": _ref("Borenstein & Higgins 2013", "Borenstein M, Higgins JPT (2013). Meta-Analysis and Subgroups. Prevention Science 14(2):134-143.", doi="10.1007/s11121-013-0377-7"),
    "cohen1988": _ref("Cohen 1988", "Cohen J (1988; reprinted 2013). Statistical Power Analysis for the Behavioral Sciences. 2nd ed. Hillsdale, NJ: Lawrence Erlbaum Associates; reprinted New York: Routledge.", doi="10.4324/9780203771587"),
    "haynes2021": _ref("Haynes et al. 2021", "Haynes A, Lenz A, Stalder O et al. (2021). presize: An R-package for precision-based sample size calculation in clinical research. Journal of Open Source Software 6(60):3118.", doi="10.21105/joss.03118"),
    "noether1987": _ref("Noether 1987", "Noether GE (1987). Sample Size Determination for Some Common Nonparametric Tests. Journal of the American Statistical Association 82(398):645-647.", doi="10.1080/01621459.1987.10478478"),
    "aickin1996": _ref("Aickin & Gensler 1996", "Aickin M, Gensler H (1996). Adjusting for multiple testing when reporting research results: the Bonferroni vs Holm methods. American Journal of Public Health 86(5):726-728.", doi="10.2105/AJPH.86.5.726"),
    "linnet1993": _ref("Linnet 1993", "Linnet K (1993). Evaluation of regression procedures for methods comparison studies. Clinical Chemistry 39:424-432.", doi="10.1093/clinchem/39.3.424"),
    "nist_strd_lls": _ref("NIST StRD linear", "National Institute of Standards and Technology. Statistical Reference Datasets: Linear Least Squares Regression (11 problems with certified values, among them the polynomials Pontius, Filip and Wampler 1-5).", url="https://www.itl.nist.gov/div898/strd/lls/lls.shtml"),
    "evans1996": _ref("Evans 1996", "Evans JD (1996). Straightforward Statistics for the Behavioral Sciences. Pacific Grove, CA: Brooks/Cole. ISBN 0-534-23100-4.", url="https://openlibrary.org/isbn/0534231004"),
    "nist_strd": _ref("NIST StRD", "National Institute of Standards and Technology. Statistical Reference Datasets: Nonlinear Regression (27 problems with certified values and two starting points each).", url="https://www.itl.nist.gov/div898/strd/nls/nls_main.shtml"),
    "bates1988": _ref("Bates & Watts 1988", "Bates DM, Watts DG (1988). Nonlinear Regression Analysis and Its Applications. Wiley Series in Probability and Statistics.", doi="10.1002/9780470316757"),
    "koenker2005": _ref("Koenker 2005", "Koenker R (2005). Quantile Regression. Cambridge University Press.", doi="10.1017/CBO9780511754098"),
    "hendricks1992": _ref("Hendricks & Koenker 1992", "Hendricks W, Koenker R (1992). Hierarchical Spline Models for Conditional Quantiles and the Demand for Electricity. Journal of the American Statistical Association 87:58-68.", doi="10.1080/01621459.1992.10475175"),
    "houslay2017": _ref("Houslay & Wilson 2017", "Houslay TM, Wilson AJ (2017). Avoiding the misuse of BLUP in behavioural ecology. Behavioral Ecology 28(4):948-952.", doi="10.1093/beheco/arx023"),
    "venables2002": _ref("Venables & Ripley 2002", "Venables WN, Ripley BD (2002). Modern Applied Statistics with S (4th ed.). Statistics and Computing. Springer, New York.", doi="10.1007/978-0-387-21706-2"),
    "legendre2001": _ref("Legendre & Gallagher 2001", "Legendre P, Gallagher ED (2001). Ecologically meaningful transformations for ordination of species data. Oecologia 129(2):271-280.", doi="10.1007/s004420100716"),
    "delignette2015": _ref("Delignette-Muller & Dutang 2015", "Delignette-Muller ML, Dutang C (2015). fitdistrplus : An R Package for Fitting Distributions. Journal of Statistical Software 64(4):1-34.", doi="10.18637/jss.v064.i04"),
    "stephens1974": _ref("Stephens 1974", "Stephens MA (1974). EDF Statistics for Goodness of Fit and Some Comparisons. Journal of the American Statistical Association 69:730-737.", doi="10.1080/01621459.1974.10480196"),
    "nelder1965": _ref("Nelder & Mead 1965", "Nelder JA, Mead R (1965). A Simplex Method for Function Minimization. The Computer Journal 7:308-313.", doi="10.1093/comjnl/7.4.308"),
    "hall1990": _ref("Hall et al. 1990", "Hall P, Kay JW, Titterington DM (1990). Asymptotically optimal difference-based estimation of variance in nonparametric regression. Biometrika 77:521-528.", doi="10.1093/biomet/77.3.521"),
    "hyndman2002": _ref("Hyndman et al. 2002", "Hyndman RJ, Koehler AB, Snyder RD, Grose S (2002). A state space framework for automatic forecasting using exponential smoothing methods. International Journal of Forecasting 18(3):439-454.", doi="10.1016/S0169-2070(01)00110-8"),
    "perkins2006": _ref("Perkins & Schisterman 2006", "Perkins NJ, Schisterman EF (2006). The Inconsistency of “Optimal” Cutpoints Obtained using Two Criteria based on the Receiver Operating Characteristic Curve. American Journal of Epidemiology 163(7):670-675.", doi="10.1093/aje/kwj063"),
    "pocock2002": _ref("Pocock et al. 2002", "Pocock SJ, Clayton TC, Altman DG (2002). Survival plots of time-to-event outcomes in clinical trials: good practice and pitfalls. The Lancet 359(9318):1686-1689.", doi="10.1016/S0140-6736(02)08594-X"),
    "morris2019": _ref("Morris et al. 2019", "Morris TP, Jarvis CI, Cragg W et al. (2019). Proposals on Kaplan–Meier plots in medical research and a survey of stakeholder views: KMunicate. BMJ Open 9(9):e030215.", doi="10.1136/bmjopen-2019-030215"),
    "schober2018": _ref("Schober et al. 2018", "Schober P, Boer C, Schwarte LA (2018). Correlation Coefficients: Appropriate Use and Interpretation. Anesthesia & Analgesia 126:1763-1768.", doi="10.1213/ANE.0000000000002864"),
    "diedenhofen2015": _ref("Diedenhofen & Musch 2015", "Diedenhofen B, Musch J (2015). cocor: A Comprehensive Solution for the Statistical Comparison of Correlations. PLoS ONE 10:e0121945.", doi="10.1371/journal.pone.0121945"),
    "hayes2007": _ref("Hayes & Krippendorff 2007", "Hayes AF, Krippendorff K (2007). Answering the Call for a Standard Reliability Measure for Coding Data. Communication Methods and Measures 1(1):77-89.", doi="10.1080/19312450709336664"),
    "student1908": _ref("Student 1908", "Student (1908). The Probable Error of a Mean. Biometrika 6(1):1-25.", doi="10.1093/biomet/6.1.1"),
    "campbell1988": _ref("Campbell & Gardner 1988", "Campbell MJ, Gardner MJ (1988). Statistics in Medicine: Calculating confidence intervals for some non-parametric analyses. BMJ 296:1454-1456.", doi="10.1136/bmj.296.6634.1454"),
    "joanes1998": _ref("Joanes & Gill 1998", "Joanes DN, Gill CA (1998). Comparing measures of sample skewness and kurtosis. Journal of the Royal Statistical Society: Series D (The Statistician) 47:183-189.", doi="10.1111/1467-9884.00122"),
    "rousseeuw1993": _ref("Rousseeuw & Croux 1993", "Rousseeuw PJ, Croux C (1993). Alternatives to the Median Absolute Deviation. Journal of the American Statistical Association 88:1273-1283.", doi="10.1080/01621459.1993.10476408"),
    "okada2013": _ref("Okada 2013", "Okada K (2013). Is Omega Squared Less Biased? a Comparison of Three Major Effect Size Indices in One-Way Anova. Behaviormetrika 40(2):129-147.", doi="10.2333/bhmk.40.129"),
    "ernst2004": _ref("Ernst 2004", "Ernst MD (2004). Permutation Methods: A Basis for Exact Inference. Statistical Science 19(4):676-685.", doi="10.1214/088342304000000396"),
    "greenhouse1959": _ref("Greenhouse & Geisser 1959", "Greenhouse SW, Geisser S (1959). On Methods in the Analysis of Profile Data. Psychometrika 24(2):95-112.", doi="10.1007/BF02289823"),
    "haverkamp2017": _ref("Haverkamp & Beauducel 2017", "Haverkamp N, Beauducel A (2017). Violation of the Sphericity Assumption and Its Effect on Type-I Error Rates in Repeated Measures ANOVA and Multi-Level Linear Models (MLM). Frontiers in Psychology 8:1841.", doi="10.3389/fpsyg.2017.01841"),
    "girden1992": _ref("Girden 1992", "Girden ER (1992). ANOVA: Repeated Measures. Sage University Paper Series on Quantitative Applications in the Social Sciences 07-084. Sage, Newbury Park, CA.", doi="10.4135/9781412983419"),
    "dalgaard2007": _ref("Dalgaard 2007", "Dalgaard P (2007). New Functions for Multivariate Analysis. R News 7(2):2-7.", url="https://cran.r-project.org/doc/Rnews/Rnews_2007-2.pdf"),
    "hurlbert1984": _ref("Hurlbert 1984", "Hurlbert SH (1984). Pseudoreplication and the Design of Ecological Field Experiments. Ecological Monographs 54(2):187-211.", doi="10.2307/1942661"),
    "zhang1998": _ref("Zhang & Yu 1998", "Zhang J, Yu KF (1998). What's the Relative Risk? JAMA 280(19):1690-1691.", doi="10.1001/jama.280.19.1690"),
    "wasserstein2016": _ref("Wasserstein & Lazar 2016", "Wasserstein RL, Lazar NA (2016). The ASA Statement on p -Values: Context, Process, and Purpose. The American Statistician 70:129-133.", doi="10.1080/00031305.2016.1154108"),
    "bland1994": _ref("Bland & Altman 1994", "Bland JM, Altman DG (1994). Statistics Notes: One and two sided tests of significance. BMJ 309:248.", doi="10.1136/bmj.309.6949.248"),
    "lang2015": _ref("Lang & Altman 2015", "Lang TA, Altman DG (2015). Basic statistical reporting for articles published in Biomedical Journals: The “Statistical Analyses and Methods in the Published Literature” or the SAMPL Guidelines. International Journal of Nursing Studies 52:5-9.", doi="10.1016/j.ijnurstu.2014.09.006"),
    "weissgerber2015": _ref("Weissgerber et al. 2015", "Weissgerber TL, Milic NM, Winham SJ et al. (2015). Beyond Bar and Line Graphs: Time for a New Data Presentation Paradigm. PLOS Biology 13:e1002128.", doi="10.1371/journal.pbio.1002128"),
    "belia2005": _ref("Belia et al. 2005", "Belia S, Fidler F, Williams J et al. (2005). Researchers Misunderstand Confidence Intervals and Standard Error Bars. Psychological Methods 10:389-396.", doi="10.1037/1082-989X.10.4.389"),
    "bland1986": _ref("Bland & Altman 1986", "Bland JM, Altman DG (1986). Statistical methods for assessing agreement between two methods of clinical measurement. The Lancet 327(8476):307-310.", doi="10.1016/S0140-6736(86)90837-8"),
    "bland1995": _ref("Bland & Altman 1995", "Bland JM, Altman DG (1995). Comparing methods of measurement: why plotting difference against standard method is misleading. The Lancet 346(8982):1085-1087.", doi="10.1016/S0140-6736(95)91748-9"),
    "bland1999": _ref("Bland & Altman 1999", "Bland JM, Altman DG (1999). Measuring agreement in method comparison studies. Statistical Methods in Medical Research 8(2):135-160.", doi="10.1177/096228029900800204"),
    "koo2016": _ref("Koo & Li 2016", "Koo TK, Li MY (2016). A Guideline of Selecting and Reporting Intraclass Correlation Coefficients for Reliability Research. Journal of Chiropractic Medicine 15(2):155-163.", doi="10.1016/j.jcm.2016.02.012"),
    "shrout1979": _ref("Shrout & Fleiss 1979", "Shrout PE, Fleiss JL (1979). Intraclass correlations: Uses in assessing rater reliability. Psychological Bulletin 86(2):420-428.", doi="10.1037/0033-2909.86.2.420"),
    "mcgraw1996": _ref("McGraw & Wong 1996", "McGraw KO, Wong SP (1996). Forming inferences about some intraclass correlation coefficients. Psychological Methods 1(1):30-46.", doi="10.1037/1082-989X.1.1.30"),
    "sijtsma2009": _ref("Sijtsma 2009", "Sijtsma K (2009). On the Use, the Misuse, and the Very Limited Usefulness of Cronbach’s Alpha. Psychometrika 74(1):107-120.", doi="10.1007/s11336-008-9101-0"),
    "bender2001": _ref("Bender & Lange 2001", "Bender R, Lange S (2001). Adjusting for multiple testing—when and how? Journal of Clinical Epidemiology 54(4):343-349.", doi="10.1016/S0895-4356(00)00314-0"),
    "hesterberg2015": _ref("Hesterberg 2015", "Hesterberg TC (2015). What Teachers Should Know About the Bootstrap: Resampling in the Undergraduate Statistics Curriculum. The American Statistician 69(4):371-386.", doi="10.1080/00031305.2015.1089789"),
    "gelman2006": _ref("Gelman & Stern 2006", "Gelman A, Stern H (2006). The Difference Between “Significant” and “Not Significant” is not Itself Statistically Significant. The American Statistician 60:328-331.", doi="10.1198/000313006X152649"),
    "schuirmann1987": _ref("Schuirmann 1987", "Schuirmann DJ (1987). A comparison of the Two One-Sided Tests Procedure and the Power Approach for assessing the equivalence of average bioavailability. Journal of Pharmacokinetics and Biopharmaceutics 15(6):657-680.", doi="10.1007/BF01068419"),
    "lakens2017": _ref("Lakens 2017", "Lakens D (2017). Equivalence Tests. Social Psychological and Personality Science 8(4):355-362.", doi="10.1177/1948550617697177"),
    "altman1998": _ref("Altman 1998", "Altman DG (1998). Confidence intervals for the number needed to treat. BMJ 317(7168):1309-1312.", doi="10.1136/bmj.317.7168.1309"),
    "davies1998": _ref("Davies et al. 1998", "Davies HTO, Crombie IK, Tavakoli M (1998). When can odds ratios mislead? BMJ 316:989-991.", doi="10.1136/bmj.316.7136.989"),
    "lakens2013": _ref("Lakens 2013", "Lakens D (2013). Calculating and reporting effect sizes to facilitate cumulative science: a practical primer for t-tests and ANOVAs. Frontiers in Psychology 4:863.", doi="10.3389/fpsyg.2013.00863"),
    "bossuyt2015": _ref("Bossuyt et al. 2015", "Bossuyt PM, Reitsma JB, Bruns DE et al. (2015). STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies. BMJ 351:h5527.", doi="10.1136/bmj.h5527"),
    "gigerenzer1995": _ref("Gigerenzer & Hoffrage 1995", "Gigerenzer G, Hoffrage U (1995). How to improve Bayesian reasoning without instruction: Frequency formats. Psychological Review 102(4):684-704.", doi="10.1037/0033-295X.102.4.684"),
    "holm1979": _ref("Holm 1979", "Holm S (1979). A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics 6(2):65-70.", url="https://www.jstor.org/stable/4615733"),
    "mantel1966": _ref("Mantel 1966", "Mantel N (1966). Evaluation of survival data and two new rank order statistics arising in its consideration. Cancer Chemotherapy Reports 50(3):163-170.", url="https://pubmed.ncbi.nlm.nih.gov/5910392/"),
    "cochrane10": _ref("Deeks et al. (Cochrane Handbook, ch. 10)", "Deeks JJ, Higgins JPT, Altman DG et al. Chapter 10: Analysing data and undertaking meta-analyses. In: Higgins JPT, Thomas J, Chandler J, Cumpston M, Li T, Page MJ, Welch VA (eds). Cochrane Handbook for Systematic Reviews of Interventions, version 6.5.1. Cochrane, 2026.", url="https://www.cochrane.org/handbook/current/chapter-10"),
    "okabe2008": _ref("Okabe & Ito 2008", "Okabe M, Ito K (2008). Color Universal Design (CUD): how to make figures and presentations that are friendly to colorblind people.", url="https://jfly.uni-koeln.de/color/"),
    "cleveland1990": _ref("Cleveland et al. 1990", "Cleveland RB, Cleveland WS, McRae JE, Terpenning I (1990). STL: a seasonal-trend decomposition procedure based on loess. Journal of Official Statistics 6(1):3-73.", url="https://www.scb.se/contentassets/ca21efb41fee47d293bbee5bf7be7fb3/stl-a-seasonal-trend-decomposition-procedure-based-on-loess.pdf"),
    "ich_e9": _ref("ICH E9 1998", "International Council for Harmonisation (1998). E9: Statistical principles for clinical trials.", url="https://database.ich.org/sites/default/files/E9_Guideline.pdf"),
    "gum2008": _ref("JCGM 100:2008 (GUM)", "Joint Committee for Guides in Metrology (2008). JCGM 100:2008. Evaluation of measurement data: guide to the expression of uncertainty in measurement.", url="https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf"),
    "limpert2001": _ref("Limpert et al. 2001", "Limpert E, Stahel WA, Abbt M (2001). Log-normal distributions across the sciences: keys and clues. BioScience 51:341-352.", doi="10.1641/0006-3568(2001)051[0341:LNDATS]2.0.CO;2"),
    "virtanen2020": _ref("Virtanen et al. 2020", "Virtanen P, Gommers R, Oliphant TE et al. (2020). SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17:261-272.", doi="10.1038/s41592-019-0686-2"),
    "harris2020": _ref("Harris et al. 2020", "Harris CR, Millman KJ, van der Walt SJ et al. (2020). Array programming with NumPy. Nature 585:357-362.", doi="10.1038/s41586-020-2649-2"),
    "metropolis1949": _ref("Metropolis & Ulam 1949", "Metropolis N, Ulam S (1949). The Monte Carlo Method. Journal of the American Statistical Association 44:335-341.", doi="10.1080/01621459.1949.10483310"),
    "forbes2010": _ref("Forbes et al. 2010", "Forbes C, Evans M, Hastings N, Peacock B (2010). Statistical Distributions (4th ed.). Wiley.", doi="10.1002/9780470627242"),
    "wishart1928": _ref("Wishart 1928", "Wishart J (1928). The generalised product moment distribution in samples from a normal multivariate population. Biometrika 20A:32-52.", doi="10.1093/biomet/20A.1-2.32"),
    "jarque1987": _ref("Jarque & Bera 1987", "Jarque CM, Bera AK (1987). A Test for Normality of Observations and Regression Residuals. International Statistical Review 55:163-172.", doi="10.2307/1403192"),
    "lilliefors1967": _ref("Lilliefors 1967", "Lilliefors HW (1967). On the Kolmogorov-Smirnov Test for Normality with Mean and Variance Unknown. Journal of the American Statistical Association 62:399-402.", doi="10.1080/01621459.1967.10482916"),
    "dagostino1973": _ref("D'Agostino & Pearson 1973", "D'Agostino R, Pearson ES (1973). Tests for Departure from Normality. Empirical Results for the Distributions of b2 and sqrt(b1). Biometrika 60:613-622.", doi="10.1093/biomet/60.3.613"),
    "anderson1954": _ref("Anderson & Darling 1954", "Anderson TW, Darling DA (1954). A Test of Goodness of Fit. Journal of the American Statistical Association 49:765-769.", doi="10.1080/01621459.1954.10501232"),
    "altman1994": _ref("Altman & Bland 1994", "Altman DG, Bland JM (1994). Diagnostic tests 2: predictive values. BMJ 309(6947):102.", doi="10.1136/bmj.309.6947.102"),
    "deeks2004": _ref("Deeks & Altman 2004", "Deeks JJ, Altman DG (2004). Diagnostic tests 4: likelihood ratios. BMJ 329(7458):168-169.", doi="10.1136/bmj.329.7458.168"),
    "glas2003": _ref("Glas et al. 2003", "Glas AS, Lijmer JG, Prins MH et al. (2003). The diagnostic odds ratio: a single indicator of test performance. Journal of Clinical Epidemiology 56(11):1129-1135.", doi="10.1016/S0895-4356(03)00177-X"),
    "hanley1982": _ref("Hanley & McNeil 1982", "Hanley JA, McNeil BJ (1982). The meaning and use of the area under a receiver operating characteristic (ROC) curve. Radiology 143(1):29-36.", doi="10.1148/radiology.143.1.7063747"),
    "altman2005": _ref("Altman & Bland 2005", "Altman DG, Bland JM (2005). Standard deviations and standard errors. BMJ 331:903.", doi="10.1136/bmj.331.7521.903"),
    "ruxton2010": _ref("Ruxton & Neuhäuser 2010", "Ruxton GD, Neuhäuser M (2010). When should we use one-tailed hypothesis testing? Methods in Ecology and Evolution 1(2):114-117.", doi="10.1111/j.2041-210X.2010.00014.x"),
    "brunner2000": _ref("Brunner & Munzel 2000", "Brunner E, Munzel U (2000). The Nonparametric Behrens-Fisher Problem: Asymptotic Theory and a Small-Sample Approximation. Biometrical Journal 42(1):17-25.", doi="10.1002/(SICI)1521-4036(200001)42:1<17::AID-BIMJ17>3.0.CO;2-U"),
    "yuen1974": _ref("Yuen 1974", "Yuen KK (1974). The two-sample trimmed t for unequal population variances. Biometrika 61(1):165-170.", doi="10.1093/biomet/61.1.165"),
    "dixon1946": _ref("Dixon & Mood 1946", "Dixon WJ, Mood AM (1946). The Statistical Sign Test. Journal of the American Statistical Association 41(236):557-566.", doi="10.1080/01621459.1946.10501898"),
    "hollander2015": _ref("Hollander et al. 2015", "Hollander M, Wolfe DA, Chicken E (2015). Nonparametric Statistical Methods (3rd ed.). Wiley Series in Probability and Statistics. Wiley.", doi="10.1002/9781119196037"),
    "smirnov1948": _ref("Smirnov 1948", "Smirnov N (1948). Table for Estimating the Goodness of Fit of Empirical Distributions. The Annals of Mathematical Statistics 19(2):279-281.", doi="10.1214/aoms/1177730256"),
    "alexander1994": _ref("Alexander & Govern 1994", "Alexander RA, Govern DM (1994). A New and Simpler Approximation for ANOVA under Variance Heterogeneity. Journal of Educational Statistics 19(2):91-101.", doi="10.3102/10769986019002091"),
    "freidlin2000": _ref("Freidlin & Gastwirth 2000", "Freidlin B, Gastwirth JL (2000). Should the Median Test be Retired from General Use? The American Statistician 54(3):161-164.", doi="10.1080/00031305.2000.10474539"),
    "jonckheere1954": _ref("Jonckheere 1954", "Jonckheere AR (1954). A Distribution-Free k-Sample Test Against Ordered Alternatives. Biometrika 41(1-2):133-145.", doi="10.1093/biomet/41.1-2.133"),
    "terpstra1952": _ref("Terpstra 1952", "Terpstra TJ (1952). The Asymptotic Normality and Consistency of Kendall's Test Against Trend, When Ties Are Present in One Ranking. Indagationes Mathematicae (Proceedings) 55:327-333.", doi="10.1016/S1385-7258(52)50043-X"),
    "huberty1989": _ref("Huberty & Morris 1989", "Huberty CJ, Morris JD (1989). Multivariate Analysis Versus Multiple Univariate Analyses. Psychological Bulletin 105(2):302-308.", doi="10.1037/0033-2909.105.2.302"),
    "hayter1984": _ref("Hayter 1984", "Hayter AJ (1984). A Proof of the Conjecture that the Tukey-Kramer Multiple Comparisons Procedure is Conservative. The Annals of Statistics 12(1):61-75.", doi="10.1214/aos/1176346392"),
    "scheffe1953": _ref("Scheffé 1953", "Scheffé H (1953). A Method for Judging All Contrasts in the Analysis of Variance. Biometrika 40(1-2):87-110.", doi="10.1093/biomet/40.1-2.87"),
    "hayter1986": _ref("Hayter 1986", "Hayter AJ (1986). The Maximum Familywise Error Rate of Fisher's Least Significant Difference Test. Journal of the American Statistical Association 81(396):1000-1004.", doi="10.1080/01621459.1986.10478364"),
    "piepho2004": _ref("Piepho 2004", "Piepho HP (2004). An Algorithm for a Letter-Based Representation of All-Pairwise Comparisons. Journal of Computational and Graphical Statistics 13(2):456-466.", doi="10.1198/1061860043515"),
    "bartlett1937": _ref("Bartlett 1937", "Bartlett MS (1937). Properties of Sufficiency and Statistical Tests. Proceedings of the Royal Society of London. Series A 160(901):268-282.", doi="10.1098/rspa.1937.0109"),
    "fligner1976": _ref("Fligner & Killeen 1976", "Fligner MA, Killeen TJ (1976). Distribution-Free Two-Sample Tests for Scale. Journal of the American Statistical Association 71(353):210-213.", doi="10.1080/01621459.1976.10481517"),
    "box1953": _ref("Box 1953", "Box GEP (1953). Non-Normality and Tests on Variances. Biometrika 40(3-4):318-335.", doi="10.1093/biomet/40.3-4.318"),
    "ansari1960": _ref("Ansari & Bradley 1960", "Ansari AR, Bradley RA (1960). Rank-Sum Tests for Dispersions. The Annals of Mathematical Statistics 31(4):1174-1189.", doi="10.1214/aoms/1177705688"),
    "mood1954": _ref("Mood 1954", "Mood AM (1954). On the Asymptotic Efficiency of Certain Nonparametric Two-Sample Tests. The Annals of Mathematical Statistics 25(3):514-522.", doi="10.1214/aoms/1177728719"),
    "pearson1900": _ref("Pearson 1900", "Pearson K (1900). On the criterion that a given system of deviations from the probable in the case of a correlated system of variables is such that it can be reasonably supposed to have arisen from random sampling. The London, Edinburgh, and Dublin Philosophical Magazine and Journal of Science 50:157-175.", doi="10.1080/14786440009463897"),
    "mclachlan2000": _ref("McLachlan & Peel 2000", "McLachlan G, Peel D (2000). Finite Mixture Models. Wiley Series in Probability and Statistics. Wiley.", doi="10.1002/0471721182"),
    "david2003": _ref("David & Nagaraja 2003", "David HA, Nagaraja HN (2003). Order Statistics (3rd ed.). Wiley Series in Probability and Statistics. Wiley.", doi="10.1002/0471722162"),
    "ramdas2017": _ref("Ramdas et al. 2017", "Ramdas A, Garcia Trillos N, Cuturi M (2017). On Wasserstein two-sample testing and related families of nonparametric tests. Entropy 19:47.", doi="10.3390/e19020047"),
    "helsel2005": _ref("Helsel 2005", "Helsel DR (2005). Nondetects and Data Analysis: Statistics for Censored Environmental Data. Wiley (Statistics in Practice). ISBN 978-0-471-67173-2.", url="https://openlibrary.org/isbn/9780471671732"),
    "helsel1988": _ref("Helsel & Cohn 1988", "Helsel DR, Cohn TA (1988). Estimation of descriptive statistics for multiply censored water quality data. Water Resources Research 24(12):1997-2004.", doi="10.1029/wr024i012p01997"),
    "lee2005": _ref("Lee & Helsel 2005", "Lee L, Helsel D (2005). Statistical analysis of water-quality data containing multiple detection limits: S-language software for regression on order statistics. Computers & Geosciences 31:1241-1248.", doi="10.1016/j.cageo.2005.03.012"),
    "ferger1931": _ref("Ferger 1931", "Ferger WF (1931). The nature and use of the harmonic mean. Journal of the American Statistical Association 26:36-40.", doi="10.1080/01621459.1931.10503148"),
    "fpp3": _ref("Hyndman & Athanasopoulos 2021", "Hyndman RJ, Athanasopoulos G (2021). Forecasting: Principles and Practice (3rd ed.). OTexts, Melbourne.", url="https://otexts.com/fpp3/"),
    "shumway2017": _ref("Shumway & Stoffer 2017", "Shumway RH, Stoffer DS (2017). Time Series Analysis and Its Applications: With R Examples (4th ed.). Springer Texts in Statistics. Springer, Cham.", doi="10.1007/978-3-319-52452-8"),
    "lomb1976": _ref("Lomb 1976", "Lomb NR (1976). Least-squares frequency analysis of unequally spaced data. Astrophysics and Space Science 39(2):447-462.", doi="10.1007/BF00648343"),
    "scargle1982": _ref("Scargle 1982", "Scargle JD (1982). Studies in astronomical time series analysis. II. Statistical aspects of spectral analysis of unevenly spaced data. The Astrophysical Journal 263:835-853.", doi="10.1086/160554"),
    "chatfield1993": _ref("Chatfield 1993", "Chatfield C (1993). Calculating Interval Forecasts. Journal of Business & Economic Statistics 11(2):121-135.", doi="10.1080/07350015.1993.10509938"),
    "emmeans": _ref("Lenth (emmeans)", "Lenth RV, Piaskowski J (2026). emmeans: Estimated Marginal Means, aka Least-Squares Means. R package version 2.0.5.", url="https://CRAN.R-project.org/package=emmeans"),
    "humphreys1969": _ref("Humphreys & Ilgen 1969", "Humphreys LG, Ilgen DR (1969). Note On a Criterion for the Number of Common Factors. Educational and Psychological Measurement 29:571-578.", doi="10.1177/001316446902900303"),
    "crawford2010": _ref("Crawford et al. 2010", "Crawford AV, Green SB, Levy R et al. (2010). Evaluation of Parallel Analysis Methods for Determining the Number of Factors. Educational and Psychological Measurement 70:885-901.", doi="10.1177/0013164410379332"),
    "lim2019": _ref("Lim & Jahng 2019", "Lim S, Jahng S (2019). Determining the number of factors using parallel analysis and its recent variants. Psychological Methods 24:452-467.", doi="10.1037/met0000230"),
    "briggs2003": _ref("Briggs & MacCallum 2003", "Briggs NE, MacCallum RC (2003). Recovery of Weak Common Factors by Maximum Likelihood and Ordinary Least Squares Estimation. Multivariate Behavioral Research 38:25-56.", doi="10.1207/S15327906MBR3801_2"),
    "dewinter2012": _ref("de Winter & Dodou 2012", "de Winter JCF, Dodou D (2012). Factor recovery by principal axis factoring and maximum likelihood factor analysis as a function of factor pattern and sample size. Journal of Applied Statistics 39:695-710.", doi="10.1080/02664763.2011.610445"),
    "sass2010": _ref("Sass & Schmitt 2010", "Sass DA, Schmitt TA (2010). A Comparative Investigation of Rotation Criteria Within Exploratory Factor Analysis. Multivariate Behavioral Research 45:73-103.", doi="10.1080/00273170903504810"),
    "schafer2002": _ref("Schafer & Graham 2002", "Schafer JL, Graham JW (2002). Missing data: Our view of the state of the art. Psychological Methods 7:147-177.", doi="10.1037/1082-989X.7.2.147"),
    "hu1999": _ref("Hu & Bentler 1999", "Hu L, Bentler PM (1999). Cutoff criteria for fit indexes in covariance structure analysis: Conventional criteria versus new alternatives. Structural Equation Modeling: A Multidisciplinary Journal 6(1):1-55.", doi="10.1080/10705519909540118"),
    "marsh2004": _ref("Marsh et al. 2004", "Marsh HW, Hau KT, Wen Z (2004). In Search of Golden Rules: Comment on Hypothesis-Testing Approaches to Setting Cutoff Values for Fit Indexes and Dangers in Overgeneralizing Hu and Bentler's (1999) Findings. Structural Equation Modeling: A Multidisciplinary Journal 11(3):320-341.", doi="10.1207/s15328007sem1103_2"),
    "maccallum1999": _ref("MacCallum et al. 1999", "MacCallum RC, Widaman KF, Zhang S et al. (1999). Sample size in factor analysis. Psychological Methods 4(1):84-99.", doi="10.1037/1082-989X.4.1.84"),
    "horn1965": _ref("Horn 1965", "Horn JL (1965). A Rationale and Test for the Number of Factors in Factor Analysis. Psychometrika 30(2):179-185.", doi="10.1007/BF02289447"),
    "zwick1986": _ref("Zwick & Velicer 1986", "Zwick WR, Velicer WF (1986). Comparison of five rules for determining the number of components to retain. Psychological Bulletin 99:432-442.", doi="10.1037/0033-2909.99.3.432"),
    "fabrigar1999": _ref("Fabrigar et al. 1999", "Fabrigar LR, Wegener DT, MacCallum RC et al. (1999). Evaluating the use of exploratory factor analysis in psychological research. Psychological Methods 4(3):272-299.", doi="10.1037/1082-989X.4.3.272"),
    "rosseel2012": _ref("Rosseel 2012", "Rosseel Y (2012). lavaan: An R Package for Structural Equation Modeling. Journal of Statistical Software 48(2):1-36.", doi="10.18637/jss.v048.i02"),
    "enders2001": _ref("Enders & Bandalos 2001", "Enders C, Bandalos D (2001). The Relative Performance of Full Information Maximum Likelihood Estimation for Missing Data in Structural Equation Models. Structural Equation Modeling: A Multidisciplinary Journal 8:430-457.", doi="10.1207/S15328007SEM0803_5"),
    "harman1966": _ref("Harman & Jones 1966", "Harman HH, Jones WH (1966). Factor Analysis by Minimizing Residuals (Minres). Psychometrika 31:351-368.", doi="10.1007/BF02289468"),
    "bernaards2005": _ref("Bernaards & Jennrich 2005", "Bernaards CA, Jennrich RI (2005). Gradient Projection Algorithms and Software for Arbitrary Rotation Criteria in Factor Analysis. Educational and Psychological Measurement 65:676-696.", doi="10.1177/0013164404272507"),
    "kaiserrice1974": _ref("Kaiser & Rice 1974", "Kaiser HF, Rice J (1974). Little Jiffy, Mark IV. Educational and Psychological Measurement 34(1):111-117.", doi="10.1177/001316447403400115"),
    "kaiser1958": _ref("Kaiser 1958", "Kaiser HF (1958). The Varimax Criterion for Analytic Rotation in Factor Analysis. Psychometrika 23:187-200.", doi="10.1007/BF02289233"),
    "mcardle2001": _ref("McArdle & Anderson 2001", "McArdle BH, Anderson MJ (2001). Fitting multivariate models to community data: a comment on distance-based redundancy analysis. Ecology 82:290-297.", doi="10.1890/0012-9658(2001)082[0290:FMMTCD]2.0.CO;2"),
    "kaufman1990": _ref("Kaufman & Rousseeuw 1990", "Kaufman L, Rousseeuw PJ (1990). Finding Groups in Data: An Introduction to Cluster Analysis. Wiley Series in Probability and Statistics. John Wiley & Sons, New York.", doi="10.1002/9780470316801"),
    "milligan1985": _ref("Milligan & Cooper 1985", "Milligan GW, Cooper MC (1985). An Examination of Procedures for Determining the Number of Clusters in a Data Set. Psychometrika 50:159-179.", doi="10.1007/BF02294245"),
    "borcard2018": _ref("Borcard et al. 2018", "Borcard D, Gillet F, Legendre P (2018). Numerical Ecology with R (2nd ed.). Use R!. Springer, Cham.", doi="10.1007/978-3-319-71404-2"),
    "murtagh2014": _ref("Murtagh & Legendre 2014", "Murtagh F, Legendre P (2014). Ward's Hierarchical Agglomerative Clustering Method: Which Algorithms Implement Ward's Criterion? Journal of Classification 31(3):274-295.", doi="10.1007/s00357-014-9161-z"),
    "chao2005": _ref("Chao 2005", "Chao A (2005). Species Estimation and Applications. Encyclopedia of Statistical Sciences.", doi="10.1002/0471667196.ess5051"),
    "lubbe2021": _ref("Lubbe et al. 2021", "Lubbe S, Filzmoser P, Templ M (2021). Comparison of zero replacement strategies for compositional data with large numbers of zeros. Chemometrics and Intelligent Laboratory Systems 210:104248.", doi="10.1016/j.chemolab.2021.104248"),
    "terbraak1985": _ref("ter Braak 1985", "ter Braak CJF (1985). Correspondence Analysis of Incidence and Abundance Data: Properties in Terms of a Unimodal Response Model. Biometrics 41(4):859-873.", doi="10.2307/2530959"),
    "hurlbert1971": _ref("Hurlbert 1971", "Hurlbert SH (1971). The Nonconcept of Species Diversity: A Critique and Alternative Parameters. Ecology 52(4):577-586.", doi="10.2307/1934145"),
    "chao1987": _ref("Chao 1987", "Chao A (1987). Estimating the Population Size for Capture-Recapture Data with Unequal Catchability. Biometrics 43(4):783-791.", doi="10.2307/2531532"),
    "jost2006": _ref("Jost 2006", "Jost L (2006). Entropy and diversity. Oikos 113(2):363-375.", doi="10.1111/j.2006.0030-1299.14714.x"),
    "hill1973": _ref("Hill 1973a", "Hill MO (1973). Diversity and Evenness: A Unifying Notation and Its Consequences. Ecology 54(2):427-432.", doi="10.2307/1934352"),
    "shannon1948": _ref("Shannon 1948", "Shannon CE (1948). A Mathematical Theory of Communication. Bell System Technical Journal 27(3):379-423.", doi="10.1002/j.1538-7305.1948.tb01338.x"),
    "simpson1949": _ref("Simpson 1949", "Simpson EH (1949). Measurement of Diversity. Nature 163(4148):688.", doi="10.1038/163688a0"),
    "palarea2015": _ref("Palarea-Albaladejo & Martín-Fernández 2015", "Palarea-Albaladejo J, Martín-Fernández JA (2015). zCompositions — R package for multivariate imputation of left-censored data under a compositional approach. Chemometrics and Intelligent Laboratory Systems 143:85-96.", doi="10.1016/j.chemolab.2015.02.019"),
    "martinfernandez2015": _ref("Martín-Fernández et al. 2015", "Martín-Fernández JA, Hron K, Templ M et al. (2015). Bayesian-multiplicative treatment of count zeros in compositional data sets. Statistical Modelling 15(2):134-158.", doi="10.1177/1471082X14535524"),
    "aitchison1982": _ref("Aitchison 1982", "Aitchison J (1982). The Statistical Analysis of Compositional Data. Journal of the Royal Statistical Society Series B: Statistical Methodology 44(2):139-160.", doi="10.1111/j.2517-6161.1982.tb01195.x"),
    "egozcue2003": _ref("Egozcue et al. 2003", "Egozcue JJ, Pawlowsky-Glahn V, Mateu-Figueras G et al. (2003). Isometric Logratio Transformations for Compositional Data Analysis. Mathematical Geology 35(3):279-300.", doi="10.1023/A:1023818214614"),
    "gloor2017": _ref("Gloor et al. 2017", "Gloor GB, Macklaim JM, Pawlowsky-Glahn V et al. (2017). Microbiome Datasets Are Compositional: And This Is Not Optional. Frontiers in Microbiology 8:2224.", doi="10.3389/fmicb.2017.02224"),
    "gower1966": _ref("Gower 1966", "Gower JC (1966). Some distance properties of latent root and vector methods used in multivariate analysis. Biometrika 53(3-4):325-338.", doi="10.1093/biomet/53.3-4.325"),
    "legendre1999": _ref("Legendre & Anderson 1999", "Legendre P, Anderson MJ (1999). Distance-based redundancy analysis: testing multispecies responses in multifactorial ecological experiments. Ecological Monographs 69(1):1-24.", doi="10.1890/0012-9615(1999)069[0001:DBRATM]2.0.CO;2"),
    "peresneto2006": _ref("Peres-Neto et al. 2006", "Peres-Neto PR, Legendre P, Dray S et al. (2006). Variation partitioning of species data matrices: estimation and comparison of fractions. Ecology 87(10):2614-2625.", doi="10.1890/0012-9658(2006)87[2614:VPOSDM]2.0.CO;2"),
    "terbraak1986": _ref("ter Braak 1986", "ter Braak CJF (1986). Canonical Correspondence Analysis: A New Eigenvector Technique for Multivariate Direct Gradient Analysis. Ecology 67(5):1167-1179.", doi="10.2307/1938672"),
    "legendre2015": _ref("Legendre et al. 2015", "Legendre P, Fortin M-J, Borcard D (2015). Should the Mantel test be used in spatial analysis? Methods in Ecology and Evolution 6(11):1239-1247.", doi="10.1111/2041-210X.12425"),
    "peresneto2001": _ref("Peres-Neto & Jackson 2001", "Peres-Neto PR, Jackson DA (2001). How well do multivariate data sets match? The advantages of a Procrustean superimposition approach over the Mantel test. Oecologia 129(2):169-178.", doi="10.1007/s004420100720"),
    "fisher1936": _ref("Fisher 1936", "Fisher RA (1936). The use of multiple measurements in taxonomic problems. Annals of Eugenics 7(2):179-188.", doi="10.1111/j.1469-1809.1936.tb02137.x"),
    "hill1973b": _ref("Hill 1973b", "Hill MO (1973). Reciprocal Averaging: An Eigenvector Method of Ordination. The Journal of Ecology 61(1):237-249.", doi="10.2307/2258931"),
    "chao2012": _ref("Chao & Jost 2012", "Chao A, Jost L (2012). Coverage-based rarefaction and extrapolation: standardizing samples by completeness rather than size. Ecology 93:2533-2547.", doi="10.1890/11-1952.1"),
    "chao2014": _ref("Chao et al. 2014", "Chao A, Gotelli NJ, Hsieh TC et al. (2014). Rarefaction and extrapolation with Hill numbers: a framework for sampling and estimation in species diversity studies. Ecological Monographs 84(1):45-67.", doi="10.1890/13-0133.1"),
    "mcmurdie2014": _ref("McMurdie & Holmes 2014", "McMurdie PJ, Holmes S (2014). Waste Not, Want Not: Why Rarefying Microbiome Data Is Inadmissible. PLoS Computational Biology 10(4):e1003531.", doi="10.1371/journal.pcbi.1003531"),
    "anderson2013": _ref("Anderson & Walsh 2013", "Anderson MJ, Walsh DCI (2013). PERMANOVA, ANOSIM, and the Mantel test in the face of heterogeneous dispersions: What null hypothesis are you testing? Ecological Monographs 83(4):557-574.", doi="10.1890/12-2010.1"),
    "cain2011": _ref("Cain et al. 2011", "Cain KC, Harlow SD, Little RJ et al. (2011). Bias Due to Left Truncation and Left Censoring in Longitudinal Studies of Developmental and Disease Processes. American Journal of Epidemiology 173(9):1078-1084.", doi="10.1093/aje/kwq481"),
    "kocherginsky2005": _ref("Kocherginsky et al. 2005", "Kocherginsky M, He X, Mu Y (2005). Practical Confidence Intervals for Regression Quantiles. Journal of Computational and Graphical Statistics 14:41-55.", doi="10.1198/106186005X27563"),
    "gardner1985": _ref("Gardner & McKenzie 1985", "Gardner ES, McKenzie E (1985). Forecasting Trends in Time Series. Management Science 31(10):1237-1246.", doi="10.1287/mnsc.31.10.1237"),
    "lenth2001": _ref("Lenth 2001", "Lenth RV (2001). Some Practical Guidelines for Effective Sample Size Determination. The American Statistician 55(3):187-193.", doi="10.1198/000313001317098149"),
    "austin2015": _ref("Austin & Steyerberg 2015", "Austin PC, Steyerberg EW (2015). The number of subjects per variable required in linear regression analyses. Journal of Clinical Epidemiology 68:627-636.", doi="10.1016/j.jclinepi.2014.12.014"),
    "peters2007": _ref("Peters et al. 2007", "Peters JL, Sutton AJ, Jones DR et al. (2007). Performance of the trim and fill method in the presence of publication bias and between-study heterogeneity. Statistics in Medicine 26(25):4544-4562.", doi="10.1002/sim.2889"),
    "lecoutre1991": _ref("Lecoutre 1991", "Lecoutre B (1991). A Correction for the Epsilon-Tilde Approximate Test in Repeated Measures Designs With Two or More Independent Groups. Journal of Educational Statistics (now Journal of Educational and Behavioral Statistics) 16(4):371-372.", doi="10.3102/10769986016004371"),
    "huynh1976": _ref("Huynh & Feldt 1976", "Huynh H, Feldt LS (1976). Estimation of the Box Correction for Degrees of Freedom from Sample Data in Randomized Block and Split-Plot Designs. Journal of Educational Statistics 1(1):69-82.", doi="10.3102/10769986001001069"),
    "rochon2012": _ref("Rochon et al. 2012", "Rochon J, Gondan M, Kieser M (2012). To test or not to test: Preliminary assessment of normality when comparing two independent samples. BMC Medical Research Methodology 12:81.", doi="10.1186/1471-2288-12-81"),
    "albers2018": _ref("Albers & Lakens 2018", "Albers C, Lakens D (2018). When power analyses based on pilot data are biased: Inaccurate effect size estimators and follow-up bias. Journal of Experimental Social Psychology 74:187-195.", doi="10.1016/j.jesp.2017.09.004"),
    "leeflang2008": _ref("Leeflang et al. 2008", "Leeflang MMG, Moons KGM, Reitsma JB et al. (2008). Bias in Sensitivity and Specificity Caused by Data-Driven Selection of Optimal Cutoff Values: Mechanisms, Magnitude, and Solutions. Clinical Chemistry 54(4):729-737.", doi="10.1373/clinchem.2007.096032"),
    "ewald2006": _ref("Ewald 2006", "Ewald B (2006). Post hoc choice of cut points introduced bias to diagnostic research. Journal of Clinical Epidemiology 59(8):798-801.", doi="10.1016/j.jclinepi.2005.11.025"),
    "hoaglin1987": _ref("Hoaglin & Iglewicz 1987", "Hoaglin DC, Iglewicz B (1987). Fine-Tuning Some Resistant Rules for Outlier Labeling. Journal of the American Statistical Association 82:1147-1149.", doi="10.1080/01621459.1987.10478551"),
    "yap2011": _ref("Yap & Sim 2011", "Yap BW, Sim CH (2011). Comparisons of various types of normality tests. Journal of Statistical Computation and Simulation 81:2141-2155.", doi="10.1080/00949655.2010.520163"),
    "stute1993": _ref("Stute et al. 1993", "Stute W, González Manteiga W, Presedo Quindimil M (1993). Bootstrap based goodness-of-fit-tests. Metrika 40:243-256.", doi="10.1007/BF02613687"),
    "wilcox2003": _ref("Wilcox & Keselman 2003", "Wilcox RR, Keselman HJ (2003). Modern Robust Data Analysis Methods: Measures of Central Tendency. Psychological Methods 8(3):254-274.", doi="10.1037/1082-989X.8.3.254"),
    "przyborowski1940": _ref("Przyborowski & Wilenski 1940", "Przyborowski J, Wilenski H (1940). Homogeneity of results in testing samples from poisson series. Biometrika 31(3-4):313-323.", doi="10.1093/biomet/31.3-4.313"),
    "fay2010b": _ref("Fay 2010", "Fay M (2010). Two-sided Exact Tests and Matching Confidence Intervals for Discrete Data. The R Journal 2(1):53-58.", doi="10.32614/RJ-2010-008"),
    "greenland1985": _ref("Greenland & Robins 1985", "Greenland S, Robins JM (1985). Estimation of a Common Effect Parameter from Sparse Follow-Up Data. Biometrics 41(1):55-68.", doi="10.2307/2530643"),
    "tarone1985": _ref("Tarone 1985", "Tarone RE (1985). On heterogeneity tests based on efficient scores. Biometrika 72(1):91-95.", doi="10.1093/biomet/72.1.91"),
    "mckinnon1998": _ref("McKinnon 1998", "McKinnon KIM (1998). Convergence of the Nelder--Mead Simplex Method to a Nonstationary Point. SIAM Journal on Optimization 9:148-158.", doi="10.1137/S1052623496303482"),
    "carkeet2015": _ref("Carkeet 2015", "Carkeet A (2015). Exact Parametric Confidence Intervals for Bland-Altman Limits of Agreement. Optometry and Vision Science 92(3):e71-e80.", doi="10.1097/OPX.0000000000000513"),
    "bonett2006": _ref("Bonett 2006", "Bonett DG (2006). Approximate confidence interval for standard deviation of nonnormal distributions. Computational Statistics & Data Analysis 50:775-782.", doi="10.1016/j.csda.2004.10.003"),
    "may2000": _ref("May & Johnson 2000", "May WL, Johnson WD (2000). Constructing Two-Sided Simultaneous Confidence Intervals for Multinomial Proportions for Small Counts in a Large Number of Cells. Journal of Statistical Software 5(6):1-24.", doi="10.18637/jss.v005.i06"),
    "swed1943": _ref("Swed & Eisenhart 1943", "Swed FS, Eisenhart C (1943). Tables for Testing Randomness of Grouping in a Sequence of Alternatives. The Annals of Mathematical Statistics 14:66-87.", doi="10.1214/aoms/1177731494"),
    "mcneish2018": _ref("McNeish 2018", "McNeish D (2018). Thanks coefficient alpha, we’ll take it from here. Psychological Methods 23(3):412-433.", doi="10.1037/met0000144"),
    "leys2013": _ref("Leys et al. 2013", "Leys C, Ley C, Klein O et al. (2013). Detecting outliers: Do not use standard deviation around the mean, use absolute deviation around the median. Journal of Experimental Social Psychology 49:764-766.", doi="10.1016/j.jesp.2013.03.013"),
    "akaike1974": _ref("Akaike 1974", "Akaike H (1974). A new look at the statistical model identification. IEEE Transactions on Automatic Control 19(6):716-723.", doi="10.1109/TAC.1974.1100705"),
    "hosmer2013": _ref("Hosmer et al. 2013", "Hosmer DW, Lemeshow S, Sturdivant RX (2013). Applied Logistic Regression (3rd ed.). Wiley Series in Probability and Statistics. Wiley, Hoboken, NJ.", doi="10.1002/9781118548387"),
    "kalbfleisch2002": _ref("Kalbfleisch & Prentice 2002", "Kalbfleisch JD, Prentice RL (2002). The Statistical Analysis of Failure Time Data (2nd ed.). Wiley Series in Probability and Statistics. Wiley, Hoboken.", doi="10.1002/9781118032985"),
    "feinstein1990": _ref("Feinstein & Cicchetti 1990", "Feinstein AR, Cicchetti DV (1990). High agreement but low Kappa: I. the problems of two paradoxes. Journal of Clinical Epidemiology 43(6):543-549.", doi="10.1016/0895-4356(90)90158-L"),
    "suissa2008": _ref("Suissa 2008", "Suissa S (2008). Immortal Time Bias in Pharmacoepidemiology. American Journal of Epidemiology 167(4):492-499.", doi="10.1093/aje/kwm324"),
    "berk2013": _ref("Berk et al. 2013", "Berk R, Brown L, Buja A et al. (2013). Valid post-selection inference. The Annals of Statistics 41:802-837.", doi="10.1214/12-AOS1077"),
    "whittingham2006": _ref("Whittingham et al. 2006", "Whittingham MJ, Stephens PA, Bradbury RB et al. (2006). Why do we still use stepwise modelling in ecology and behaviour? Journal of Animal Ecology 75(5):1182-1189.", doi="10.1111/j.1365-2656.2006.01141.x"),
    # S3c-3: directions, places and extremes (each DOI looked up in Crossref on 2026-11-21)
    "fisher1993": _ref("Fisher 1993", "Fisher NI (1993). Statistical Analysis of Circular Data. 1st ed. Cambridge University Press, Cambridge.", doi="10.1017/CBO9780511564345"),
    "mardia1999": _ref("Mardia & Jupp 1999", "Mardia KV, Jupp PE (1999). Directional Statistics. 1st ed. (Wiley Series in Probability and Statistics). Wiley, Chichester.", doi="10.1002/9780470316979"),
    "moran1950": _ref("Moran 1950", "Moran PAP (1950). Notes on continuous stochastic phenomena. Biometrika 37(1-2):17-23.", doi="10.1093/biomet/37.1-2.17"),
    "bivand2018": _ref("Bivand & Wong 2018", "Bivand RS, Wong DWS (2018). Comparing implementations of global and local indicators of spatial association. TEST 27(3):716-748.", doi="10.1007/s11749-018-0599-x"),
    "cressie1985": _ref("Cressie 1985", "Cressie N (1985). Fitting variogram models by weighted least squares. Journal of the International Association for Mathematical Geology 17(5):563-586.", doi="10.1007/BF01032109"),
    "pebesma2004": _ref("Pebesma 2004", "Pebesma EJ (2004). Multivariable geostatistics in S: the gstat package. Computers & Geosciences 30(7):683-691.", doi="10.1016/j.cageo.2004.03.012"),
    "coles2001": _ref("Coles 2001", "Coles S (2001). An Introduction to Statistical Modeling of Extreme Values. 1st ed. (Springer Series in Statistics). Springer, London.", doi="10.1007/978-1-4471-3675-0"),
    "gilleland2016": _ref("Gilleland & Katz 2016", "Gilleland E, Katz RW (2016). extRemes 2.0: An Extreme Value Analysis Package in R. Journal of Statistical Software 72(8):1-39.", doi="10.18637/jss.v072.i08"),
    "davison1990": _ref("Davison & Smith 1990", "Davison AC, Smith RL (1990). Models for Exceedances Over High Thresholds. Journal of the Royal Statistical Society Series B 52(3):393-425.", doi="10.1111/j.2517-6161.1990.tb01796.x"),
    "legendre1993": _ref("Legendre 1993", "Legendre P (1993). Spatial Autocorrelation: Trouble or New Paradigm? Ecology 74(6):1659-1673.", doi="10.2307/1939924"),
    "banerjee2005": _ref("Banerjee 2005", "Banerjee S (2005). On Geodetic Distance Computations in Spatial Modeling. Biometrics 61(2):617-625.", doi="10.1111/j.1541-0420.2005.00320.x"),
    "journel1978": _ref("Journel & Huijbregts 1978", "Journel AG, Huijbregts CJ (1978). Mining Geostatistics. 1st ed. Academic Press, London.", url="https://archive.org/details/mininggeostatist0000jour"),
    "okabe2000": _ref("Okabe et al. 2000", "Okabe A, Boots B, Sugihara K, Chiu SN (2000). Spatial Tessellations: Concepts and Applications of Voronoi Diagrams. 2nd ed. (Wiley Series in Probability and Statistics). Wiley, Chichester.", doi="10.1002/9780470317013"),
    "bentley1975": _ref("Bentley 1975", "Bentley JL (1975). Multidimensional binary search trees used for associative searching. Communications of the ACM 18(9):509-517.", doi="10.1145/361002.361007"),
    "ferro2003": _ref("Ferro & Segers 2003", "Ferro CAT, Segers J (2003). Inference for Clusters of Extreme Values. Journal of the Royal Statistical Society Series B 65(2):545-556.", doi="10.1111/1467-9868.00401"),
    # S3d-2: epidemiology and cause and effect (each DOI looked up in Crossref on 2026-11-21; the EMA guideline and
    # van Buuren's book at their URL)
    "rosenbaum1983": _ref("Rosenbaum & Rubin 1983", "Rosenbaum PR, Rubin DB (1983). The central role of the propensity score in observational studies for causal effects. Biometrika 70(1):41-55.", doi="10.1093/biomet/70.1.41"),
    "austin2009": _ref("Austin 2009", "Austin PC (2009). Balance diagnostics for comparing the distribution of baseline covariates between treatment groups in propensity-score matched samples. Statistics in Medicine 28(25):3083-3107.", doi="10.1002/sim.3697"),
    "austin2011": _ref("Austin 2011", "Austin PC (2011). Optimal caliper widths for propensity-score matching when estimating differences in means and differences in proportions in observational studies. Pharmaceutical Statistics 10(2):150-161.", doi="10.1002/pst.433"),
    "austin2015iptw": _ref("Austin & Stuart 2015", "Austin PC, Stuart EA (2015). Moving towards best practice when using inverse probability of treatment weighting (IPTW) using the propensity score to estimate causal treatment effects in observational studies. Statistics in Medicine 34(28):3661-3679.", doi="10.1002/sim.6607"),
    "lunceford2004": _ref("Lunceford & Davidian 2004", "Lunceford JK, Davidian M (2004). Stratification and weighting via the propensity score in estimation of causal treatment effects: a comparative study. Statistics in Medicine 23(19):2937-2960.", doi="10.1002/sim.1903"),
    "stuart2010": _ref("Stuart 2010", "Stuart EA (2010). Matching Methods for Causal Inference: A Review and a Look Forward. Statistical Science 25(1):1-21.", doi="10.1214/09-STS313"),
    "iacus2012": _ref("Iacus et al. 2012", "Iacus SM, King G, Porro G (2012). Causal Inference without Balance Checking: Coarsened Exact Matching. Political Analysis 20(1):1-24.", doi="10.1093/pan/mpr013"),
    "ho2011": _ref("Ho et al. 2011", "Ho DE, Imai K, King G, Stuart EA (2011). MatchIt: Nonparametric Preprocessing for Parametric Causal Inference. Journal of Statistical Software 42(8):1-28.", doi="10.18637/jss.v042.i08"),
    "greifer2026": _ref("Greifer (MatchIt guide)", "Greifer N (2026). Estimating Effects After Matching. Vignette of the R package MatchIt, version 4.8.2.", url="https://cran.r-project.org/web/packages/MatchIt/vignettes/estimating-effects.html"),
    "imai2010": _ref("Imai et al. 2010", "Imai K, Keele L, Tingley D (2010). A general approach to causal mediation analysis. Psychological Methods 15(4):309-334.", doi="10.1037/a0020761"),
    "tingley2014": _ref("Tingley et al. 2014", "Tingley D, Yamamoto T, Hirose K, Keele L, Imai K (2014). mediation: R Package for Causal Mediation Analysis. Journal of Statistical Software 59(5):1-38.", doi="10.18637/jss.v059.i05"),
    "abadie2022": _ref("Abadie & Spiess 2022", "Abadie A, Spiess J (2022). Robust Post-Matching Inference. Journal of the American Statistical Association 117(538):983-995.", doi="10.1080/01621459.2020.1840383"),
    "cole2008": _ref("Cole & Hernán 2008", "Cole SR, Hernán MA (2008). Constructing inverse probability weights for marginal structural models. American Journal of Epidemiology 168(6):656-664.", doi="10.1093/aje/kwn164"),
    "schisterman2009": _ref("Schisterman et al. 2009", "Schisterman EF, Cole SR, Platt RW (2009). Overadjustment bias and unnecessary adjustment in epidemiologic studies. Epidemiology 20(4):488-495.", doi="10.1097/EDE.0b013e3181a819a1"),
    "cole2010": _ref("Cole et al. 2010", "Cole SR, Platt RW, Schisterman EF, Chu H, Westreich D, Richardson D, Poole C (2010). Illustrating bias due to conditioning on a collider. International Journal of Epidemiology 39(2):417-420.", doi="10.1093/ije/dyp334"),
    # looked up on 2026-12-30: the book in the NLM Catalog, the working paper at IDEAS/RePEc (neither has a DOI)
    "rothman2008": _ref("Rothman et al. 2008", "Rothman KJ, Greenland S, Lash TL (2008). Modern Epidemiology. 3rd ed. Wolters Kluwer Health/Lippincott Williams & Wilkins, Philadelphia.", url="https://search.worldcat.org/oclc/169455558"),
    "mackinnon2010": _ref("MacKinnon 2010", "MacKinnon JG (2010). Critical Values for Cointegration Tests. Queen's Economics Department Working Paper No. 1227.", url="https://ideas.repec.org/p/qed/wpaper/1227.html"),
    "rockhill1998": _ref("Rockhill et al. 1998", "Rockhill B, Newman B, Weinberg C (1998). Use and misuse of population attributable fractions. American Journal of Public Health 88(1):15-19.", doi="10.2105/AJPH.88.1.15"),
    "fay1997": _ref("Fay & Feuer 1997", "Fay MP, Feuer EJ (1997). Confidence intervals for directly standardized rates: a method based on the gamma distribution. Statistics in Medicine 16(7):791-801.", doi="10.1002/(SICI)1097-0258(19970415)16:7<791::AID-SIM500>3.0.CO;2-#"),
    "ulm1990": _ref("Ulm 1990", "Ulm K (1990). Simple method to calculate the confidence interval of a standardized mortality ratio (SMR). American Journal of Epidemiology 131(2):373-375.", doi="10.1093/oxfordjournals.aje.a115507"),
    "ema2010": _ref("EMA 2010", "European Medicines Agency, Committee for Medicinal Products for Human Use (2010). Guideline on the Investigation of Bioequivalence. CPMP/EWP/QWP/1401/98 Rev. 1/Corr**.", url="https://www.ema.europa.eu/en/documents/scientific-guideline/guideline-investigation-bioequivalence-rev1_en.pdf"),
    "freeman1989": _ref("Freeman 1989", "Freeman PR (1989). The performance of the two-stage analysis of two-treatment, two-period crossover trials. Statistics in Medicine 8(12):1421-1432.", doi="10.1002/sim.4780081202"),
    "schutz2014": _ref("Schütz et al. 2014", "Schütz H, Labes D, Fuglsang A (2014). Reference Datasets for 2-Treatment, 2-Sequence, 2-Period Bioequivalence Studies. The AAPS Journal 16:1292-1297.", doi="10.1208/s12248-014-9661-0"),
    "white2009": _ref("White & Royston 2009", "White IR, Royston P (2009). Imputing missing covariate values for the Cox model. Statistics in Medicine 28:1982-1998.", doi="10.1002/sim.3618"),
    "vanbuuren2018": _ref("van Buuren 2018", "van Buuren S (2018). Flexible Imputation of Missing Data, 2nd ed. Chapman & Hall/CRC (section 5.2.3, pooling correlations on Fisher's z).", url="https://stefvanbuuren.name/fimd/"),
    # S3c-4: small additions (each DOI looked up in Crossref on 2026-11-21; the JMLR papers at their URL; the OSTI
    # report on 2026-12-30, as was the web copy of Abramowitz & Stegun's tables, which have no DOI)
    "storey2003": _ref("Storey & Tibshirani 2003", "Storey JD, Tibshirani R (2003). Statistical significance for genomewide studies. Proceedings of the National Academy of Sciences 100(16):9440-9445.", doi="10.1073/pnas.1530509100"),
    "storey2002": _ref("Storey 2002", "Storey JD (2002). A Direct Approach to False Discovery Rates. Journal of the Royal Statistical Society Series B: Statistical Methodology 64(3):479-498.", doi="10.1111/1467-9868.00346"),
    "efron2001": _ref("Efron et al. 2001", "Efron B, Tibshirani R, Storey JD, Tusher V (2001). Empirical Bayes Analysis of a Microarray Experiment. Journal of the American Statistical Association 96(456):1151-1160.", doi="10.1198/016214501753382129"),
    "hyndman2008auto": _ref("Hyndman & Khandakar 2008", "Hyndman RJ, Khandakar Y (2008). Automatic Time Series Forecasting: The forecast Package for R. Journal of Statistical Software 27(3):1-22.", doi="10.18637/jss.v027.i03"),
    "lumley2004": _ref("Lumley 2004", "Lumley T (2004). Analysis of Complex Survey Samples. Journal of Statistical Software 9(8):1-19.", doi="10.18637/jss.v009.i08"),
    "yates1934": _ref("Yates 1934a", "Yates F (1934). Contingency Tables Involving Small Numbers and the χ2 Test. Supplement to the Journal of the Royal Statistical Society 1(2):217-235.", doi="10.2307/2983604"),
    "demsar2006": _ref("Demšar 2006", "Demšar J (2006). Statistical Comparisons of Classifiers over Multiple Data Sets. Journal of Machine Learning Research 7:1-30.", url="https://jmlr.org/papers/v7/demsar06a.html"),
    "benavoli2016": _ref("Benavoli et al. 2016", "Benavoli A, Corani G, Mangili F (2016). Should We Really Use Post-Hoc Tests Based on Mean-Ranks? Journal of Machine Learning Research 17(5):1-10.", url="https://jmlr.org/papers/v17/benavoli16a.html"),
    "abramowitz1964": _ref("Abramowitz & Stegun 1964", "Abramowitz M, Stegun IA (eds) (1964). Handbook of Mathematical Functions with Formulas, Graphs, and Mathematical Tables. National Bureau of Standards, Applied Mathematics Series 55, Washington, DC.", url="https://personal.math.ubc.ca/~cbm/aands/"),
    "conover1979": _ref("Conover & Iman 1979", "Conover WJ, Iman RL (1979). On multiple-comparisons procedures. Technical Report LA-7677-MS, Los Alamos Scientific Laboratory.", doi="10.2172/6057803"),
    # S3d-1: planning and surveys (each DOI looked up in Crossref on 2026-11-21)
    "schulz2002gen": _ref("Schulz & Grimes 2002a", "Schulz KF, Grimes DA (2002). Generation of allocation sequences in randomised trials: chance, not choice. The Lancet 359(9305):515-519.", doi="10.1016/S0140-6736(02)07683-3"),
    "schulz2002conceal": _ref("Schulz & Grimes 2002b", "Schulz KF, Grimes DA (2002). Allocation concealment in randomised trials: defending against deciphering. The Lancet 359(9306):614-618.", doi="10.1016/S0140-6736(02)07750-4"),
    "efird2011": _ref("Efird 2011", "Efird J (2011). Blocked Randomization with Randomly Selected Block Sizes. International Journal of Environmental Research and Public Health 8(1):15-20.", doi="10.3390/ijerph8010015"),
    "casler2015": _ref("Casler 2015", "Casler MD (2015). Fundamentals of Experimental Design: Guidelines for Designing Successful Experiments. Agronomy Journal 107(2):692-705.", doi="10.2134/agronj2013.0114"),
    "lumley2010": _ref("Lumley 2010", "Lumley T (2010). Complex Surveys: A Guide to Analysis Using R. Wiley Series in Survey Methodology. Hoboken, NJ: Wiley.", doi="10.1002/9780470580066"),
    "korn1999": _ref("Korn & Graubard 1999", "Korn EL, Graubard BI (1999). Analysis of Health Surveys. Wiley Series in Probability and Statistics. New York: Wiley.", doi="10.1002/9781118032619"),
    "woodruff1952": _ref("Woodruff 1952", "Woodruff RS (1952). Confidence Intervals for Medians and Other Position Measures. Journal of the American Statistical Association 47(260):635-646.", doi="10.1080/01621459.1952.10483443"),
    "rao1984": _ref("Rao & Scott 1984", "Rao JNK, Scott AJ (1984). On Chi-Squared Tests for Multiway Contingency Tables with Cell Proportions Estimated from Survey Data. The Annals of Statistics 12(1):46-60.", doi="10.1214/aos/1176346391"),
    "jamieson2004": _ref("Jamieson 2004", "Jamieson S (2004). Likert scales: how to (ab)use them. Medical Education 38:1217-1218.", doi="10.1111/j.1365-2929.2004.02012.x"),
    "norman2010": _ref("Norman 2010", "Norman G (2010). Likert scales, levels of measurement and the 'laws' of statistics. Advances in Health Sciences Education 15:625-632.", doi="10.1007/s10459-010-9222-y"),
    "heiberger2014": _ref("Heiberger & Robbins 2014", "Heiberger RM, Robbins NB (2014). Design of Diverging Stacked Bar Charts for Likert Scales and Other Applications. Journal of Statistical Software 57(5):1-32.", doi="10.18637/jss.v057.i05"),
    # S3d-3: Bayesian methods (each DOI looked up in Crossref on 2026-11-21)
    "rouder2009": _ref("Rouder et al. 2009", "Rouder JN, Speckman PL, Sun D, Morey RD, Iverson G (2009). Bayesian t tests for accepting and rejecting the null hypothesis. Psychonomic Bulletin & Review 16(2):225-237.", doi="10.3758/PBR.16.2.225"),
    "wagenmakers2018": _ref("Wagenmakers et al. 2018", "Wagenmakers EJ, Marsman M, Jamil T, Ly A, Verhagen J, Love J, Selker R, Gronau QF, Smira M, Epskamp S, Matzke D, Rouder JN, Morey RD (2018). Bayesian inference for psychology. Part I: Theoretical advantages and practical ramifications. Psychonomic Bulletin & Review 25(1):35-57.", doi="10.3758/s13423-017-1343-3"),
    "ly2016": _ref("Ly, Verhagen & Wagenmakers 2016", "Ly A, Verhagen J, Wagenmakers EJ (2016). Harold Jeffreys's default Bayes factor hypothesis tests: Explanation, extension, and application in psychology. Journal of Mathematical Psychology 72:19-32.", doi="10.1016/j.jmp.2015.06.004"),
    "gunel1974": _ref("Gunel & Dickey 1974", "Gunel E, Dickey J (1974). Bayes factors for independence in contingency tables. Biometrika 61(3):545-557.", doi="10.1093/biomet/61.3.545"),
    "jamil2017": _ref("Jamil et al. 2017", "Jamil T, Ly A, Morey RD, Love J, Marsman M, Wagenmakers EJ (2017). Default 'Gunel and Dickey' Bayes factors for contingency tables. Behavior Research Methods 49(2):638-652.", doi="10.3758/s13428-016-0739-8"),
    "vehtari2021": _ref("Vehtari et al. 2021", "Vehtari A, Gelman A, Simpson D, Carpenter B, Buerkner PC (2021). Rank-Normalization, Folding, and Localization: An Improved R-hat for Assessing Convergence of MCMC (with Discussion). Bayesian Analysis 16(2):667-718.", doi="10.1214/20-BA1221"),
    "gabry2019": _ref("Gabry et al. 2019", "Gabry J, Simpson D, Vehtari A, Betancourt M, Gelman A (2019). Visualization in Bayesian Workflow. Journal of the Royal Statistical Society Series A 182(2):389-402.", doi="10.1111/rssa.12378"),
    "gelman2008prior": _ref("Gelman et al. 2008", "Gelman A, Jakulin A, Pittau MG, Su YS (2008). A weakly informative default prior distribution for logistic and other regression models. The Annals of Applied Statistics 2(4):1360-1383.", doi="10.1214/08-AOAS191"),
    "kruschke2021": _ref("Kruschke 2021", "Kruschke JK (2021). Bayesian Analysis Reporting Guidelines. Nature Human Behaviour 5(10):1282-1291.", doi="10.1038/s41562-021-01177-7"),
    # Chapter 21 of the statistics book (each DOI looked up in Crossref on 2026-12-18)
    "kass1995": _ref("Kass & Raftery 1995", "Kass RE, Raftery AE (1995). Bayes Factors. Journal of the American Statistical Association 90(430):773-795.", doi="10.1080/01621459.1995.10476572"),
    "lee2013": _ref("Lee & Wagenmakers 2013", "Lee MD, Wagenmakers EJ (2013). Bayesian Cognitive Modeling: A Practical Course. 1st edition. Cambridge: Cambridge University Press.", doi="10.1017/CBO9781139087759"),
    "morey2016": _ref("Morey et al. 2016", "Morey RD, Hoekstra R, Rouder JN, Lee MD, Wagenmakers EJ (2016). The fallacy of placing confidence in confidence intervals. Psychonomic Bulletin & Review 23(1):103-123.", doi="10.3758/s13423-015-0947-8"),
    "gelman2013": _ref("Gelman et al. 2013", "Gelman A, Carlin JB, Stern HS, Dunson DB, Vehtari A, Rubin DB (2013). Bayesian Data Analysis. 3rd edition. Boca Raton: Chapman and Hall/CRC.", doi="10.1201/b16018"),
    # the statistics book, chapter 6: counts and tables, risks and rates (each DOI looked up in Crossref on 2026-12-14)
    "fisher1922": _ref("Fisher 1922", "Fisher RA (1922). On the Interpretation of χ2 from Contingency Tables, and the Calculation of P. Journal of the Royal Statistical Society 85(1):87-94.", doi="10.2307/2340521"),
    "fisher1935": _ref("Fisher 1935", "Fisher RA (1935). The Logic of Inductive Inference. Journal of the Royal Statistical Society 98(1):39-82.", doi="10.2307/2342435"),
    "breslow1980": _ref("Breslow & Day 1980", "Breslow NE, Day NE (1980). Statistical Methods in Cancer Research, Volume I: The Analysis of Case-Control Studies. IARC Scientific Publications No. 32. Lyon: International Agency for Research on Cancer.", url="https://publications.iarc.who.int/Book-And-Report-Series/Iarc-Scientific-Publications/Statistical-Methods-In-Cancer-Research-Volume-I-The-Analysis-Of-Case-Control-Studies-1980"),
    "breslow1987": _ref("Breslow & Day 1987", "Breslow NE, Day NE (1987). Statistical Methods in Cancer Research, Volume II: The Design and Analysis of Cohort Studies. IARC Scientific Publications No. 82. Lyon: International Agency for Research on Cancer.", url="https://publications.iarc.who.int/Book-And-Report-Series/Iarc-Scientific-Publications/Statistical-Methods-In-Cancer-Research-Volume-II-The-Design-And-Analysis-Of-Cohort-Studies-1986"),
    "agresti1992": _ref("Agresti 1992", "Agresti A (1992). A Survey of Exact Inference for Contingency Tables. Statistical Science 7(1):131-153.", doi="10.1214/ss/1177011454"),
    "barnard1945": _ref("Barnard 1945", "Barnard GA (1945). A New Test for 2 × 2 Tables. Nature 156(3954):177.", doi="10.1038/156177a0"),
    "boschloo1970": _ref("Boschloo 1970", "Boschloo RD (1970). Raised conditional level of significance for the 2 × 2-table when testing the equality of two probabilities. Statistica Neerlandica 24(1):1-9.", doi="10.1111/j.1467-9574.1970.tb00104.x"),
    "lydersen2009": _ref("Lydersen et al. 2009", "Lydersen S, Fagerland MW, Laake P (2009). Recommended tests for association in 2×2 tables. Statistics in Medicine 28(7):1159-1175.", doi="10.1002/sim.3531"),
    "woolf1957": _ref("Woolf 1957", "Woolf B (1957). The log likelihood ratio test (the G-test). Annals of Human Genetics 21(4):397-409.", doi="10.1111/j.1469-1809.1972.tb00293.x"),
    "hope1968": _ref("Hope 1968", "Hope ACA (1968). A Simplified Monte Carlo Significance Test Procedure. Journal of the Royal Statistical Society Series B 30(3):582-598.", doi="10.1111/j.2517-6161.1968.tb00759.x"),
    "patefield1981": _ref("Patefield 1981", "Patefield WM (1981). Algorithm AS 159: An Efficient Method of Generating Random R × C Tables with Given Row and Column Totals. Applied Statistics 30(1):91-97.", doi="10.2307/2346669"),
    "haberman1973": _ref("Haberman 1973", "Haberman SJ (1973). The Analysis of Residuals in Cross-Classified Tables. Biometrics 29(1):205-220.", doi="10.2307/2529686"),
    "armitage1955": _ref("Armitage 1955", "Armitage P (1955). Tests for Linear Trends in Proportions and Frequencies. Biometrics 11(3):375-386.", doi="10.2307/3001775"),
    "cramer1946": _ref("Cramér 1946", "Cramér H (1946). Mathematical Methods of Statistics. Princeton University Press (Princeton Mathematical Series 9).", doi="10.1515/9781400883868"),
}


# ---------------------------------------------------------------- the defaults, one entry per word or option
def _b(default, alternatives, why, refs=(), principle="P2", checks="", evidence="published") -> Basis:
    return Basis(default, alternatives, why, tuple(refs), principle, checks, evidence)


BASIS: dict[str, Basis] = {}

# Memory batch 3: the limit of the R words that work on all pairs of rows (the 2 GB of one word, at R's own working
# memory per pair, measured; community_r.R_BYTES_PER_PAIR)
_R_MEMORY = ("R's working memory is checked before R starts ({what}, {per_pair} bytes a pair of rows): above about "
             "{rows} rows (2 GB for one word, or less when under 4 GB is free; simplydata's own limit) it is "
             "refused with a sentence that names the size and suggests table.keep_random_rows(...).")

# ---- Charts
BASIS["draw_bars"] = _b(
    "Bars of the average with no error bars, unless error= asks for them.",
    "error=\"standard deviation\", \"standard error\" or \"confidence interval\"; show= for another summary; "
    "draw_all_dots() to show every value.",
    "A bar of averages hides the spread and is often misread (Weissgerber et al. 2015; Newman & Scholl 2012), and "
    "readers confuse the kinds of error bar (Belia et al. 2005; Cumming et al. 2007). So simplydata draws no "
    "interval it was not asked for (seaborn's own default is a bootstrap interval that changes from run to run), "
    "and names in a printed line the error bars it does draw. Leaving them out until asked is simplydata's own "
    "choice.",
    ("weissgerber2015", "newman2012", "belia2005", "cumming2007"), "P5",
    "error= works only with show=\"average\"; a printed line says which error bars were drawn.", "starting value")
BASIS["show="] = _b(
    "The average of each group (show=\"average\").",
    "show=\"median\", \"total\", \"count\" (bars only), \"smallest\", \"biggest\", \"standard deviation\".",
    "The average is what seaborn and most papers draw; the other summaries are one word away. A bar of averages "
    "alone hides the data (Weissgerber et al. 2015), so the manual pairs it with draw_all_dots().",
    ("weissgerber2015",), "P3",
    "draw_lines refuses show=\"count\"; draw_bars without y= needs show=\"count\".", "convention")
BASIS["error="] = _b(
    "No error bars or band unless you ask; when you ask for the confidence interval, it is the 95 % t interval "
    "of the average (as R t.test()), not seaborn's bootstrap.",
    "error=\"standard deviation\" (the spread of the values), \"standard error\", \"confidence interval\".",
    "Many researchers misjudge what error bars show and mix up the kinds (Belia et al. 2005), and every figure "
    "should say "
    "which bars it shows (Cumming et al. 2007). simplydata prints the kind for the caption, and its t interval "
    "does not change from run to run. Having no default kind is simplydata's own choice: you must name one.",
    ("belia2005", "cumming2007"), "P5",
    "Refused with a summary other than the average, on stacked bars, and on lines that are not joined straight.",
    "starting value")
BASIS["draw_histogram"] = _b(
    "10 bins of equal width, counts on the y axis.",
    "with_bins= (a number or the edges), bin_width=, show=\"percent\" or \"density\".",
    "Ten bins is a fixed, predictable starting value, so the same data always give the same picture. The "
    "published rules choose the number of bins from the data instead (Sturges 1926; Scott 1979; Freedman & "
    "Diaconis 1981), as seaborn's own default does.",
    ("sturges1926", "scott1979", "freedman1981"), "P5",
    "with_bins= and bin_width= together are refused; more than 1000 bars are refused.", "starting value")
BASIS["draw_boxes"] = _b(
    "Tukey's box plot (seaborn boxplot): the box from the first to the third quartile, whiskers to the last value "
    "within 1.5 x IQR of the box, dots beyond.",
    "whiskers_reach= (another number of box heights, two percents such as [5, 95], or \"all values\"); draw_violins() "
    "or draw_all_dots().",
    "The 1.5 x IQR whisker is Tukey's own rule (Tukey 1977), the one R boxplot(), seaborn and most software draw; "
    "McGill, Tukey & Larsen 1978 and Frigge, Hoaglin & Iglewicz 1989 describe the variants in use.",
    ("mcgill1978", "frigge1989", "tukey1977"), "P3", "", "convention")
BASIS["draw_violins"] = _b(
    "A Gaussian density with Scott's bandwidth (seaborn's default), cut at the smallest and largest value, with a "
    "small box inside.",
    "smoothness= (a number of times Scott's bandwidth); draw_boxes() or draw_all_dots().",
    "The violin plot is a box plot with a density trace (Hintze & Nelson 1998); Scott's rule is the default "
    "bandwidth of seaborn and SciPy (Scott 1992). Cutting at the data keeps the violin from showing impossible "
    "values, such as marks below 0; this cut is simplydata's own choice, as seaborn lets the shape run a little past "
    "the data.",
    ("hintze1998", "scott1992"), "P3", "", "convention")
BASIS["draw_density"] = _b(
    "A Gaussian kernel density with Scott's bandwidth (seaborn's default); each group's curve has area 1.",
    "smoothness= (a number of times Scott's bandwidth); draw_histogram(show=\"density\").",
    "Scott's rule is the default of seaborn and SciPy (Scott 1992); R uses Silverman's. Both are rules of thumb "
    "made for bell-shaped data (Silverman 1986). The curve runs a little past the data (seaborn's cut=3), unlike "
    "draw_violins().",
    ("scott1992", "silverman1986"), "P3", "x must hold numbers.", "convention")
BASIS["draw_all_dots"] = _b(
    "Every value as a dot: a swarm (no overlap) when the biggest group has 100 values or fewer, else dots spread "
    "at random (fixed seed) and half transparent.",
    "Put draw_boxes() or draw_violins() underneath; the dots then turn dark grey.",
    "Showing every value is the recommendation of Weissgerber et al. 2015 for small samples; above 100 values a "
    "swarm no longer fits. The fixed seed keeps the picture the same each time.",
    ("weissgerber2015",), "P2", "")
BASIS["draw_error_bars"] = _b(
    "Bars of the standard deviation (of_kind=\"standard deviation\") around the average at each x, groups moved "
    "a little apart.",
    "of_kind=\"standard error\" or \"confidence interval\" (95 % t interval); column= for your own sizes; "
    "dodge=False.",
    "The standard deviation describes the spread of the values; the kind is always printed, so the caption can say "
    "it (Cumming et al. 2007); readers often take one kind for another (Belia et al. 2005). error= on draw_bars has "
    "no default, while this word draws the standard deviation unless told otherwise.",
    ("cumming2007", "belia2005"), "P5",
    "Needs dots or lines first, at least 2 values per x (else column=), and no negative sizes.", "starting value")
BASIS["fit_line"] = _b(
    "A least-squares straight line over the range of the data; no band unless with_confidence_band=True (then "
    "the 95 % band of the average y, as R predict(lm, interval = \"confidence\")).",
    "with_confidence_band=True, show_equation=True; table.fit_line(test_method=...) for other lines.",
    "Least squares answers 'predict y from x', the usual question, and the band is the one R draws. Lines that "
    "treat x and y alike (Warton et al. 2006) are in table.fit_line(test_method=).",
    ("warton2006",), "P3", "Only after dots; x and y must be numbers with at least 2 different x.", "convention")
BASIS["fit_curve"] = _b(
    "A polynomial of degree 2 by least squares (as R lm(y ~ poly(x, 2, raw = TRUE))).",
    "of_degree= 1 to 10; fit_formula() for any formula.",
    "Degree 2 is the smallest curve that bends once. We know of no study that settles the degree: it is a starting "
    "value, and table.fit_curve warns from degree 4, where polynomials wiggle at the ends.",
    (), "P5", "Needs at least degree + 1 different x.", "starting value")
# fit_formula's default (Manish, 2026-12-01): the NIST StRD comparison, reproducible (review 2026-12-02)
_TRUST_REGION_NIST = ("On the 27 NIST StRD nonlinear problems from both NIST starts (54 fits), trust region gave at "
    "least 6 correct digits (LRE >= 6) in all 54 for the estimates and in 52 for the estimates, standard errors and "
    "residual SD together; Levenberg-Marquardt in 45 and 36 (simplydata's own comparison), so trust region is the "
    "default.")
BASIS["fit_formula"] = _b(
    "Nonlinear least squares by trust region reflective (SciPy least_squares method \"trf\"), with Wald t "
    "intervals for each value, as summary(nls).",
    "start=, between=. For another search method use table.fit_formula(), which has test_method=\"levenberg-marquardt\" "
    "or \"dogbox\" and search=\"whole range\".",
    "Least squares is what R nls() fits. " + _TRUST_REGION_NIST + " The Wald "
    "intervals rest on a straight-line approximation; for strongly curved models Bates & Watts 1988 prefer "
    "profile-likelihood intervals, which R confint() gives and simplydata does not yet offer.",
    ("nist_strd", "bates1988"), "P2", "The left side must be the y of the dots, and only x may appear on the right.",
    "published")
BASIS["fit_distribution"] = _b(
    "The normal distribution fitted by maximum likelihood (as R MASS::fitdistr()), scaled to the histogram.",
    "distribution= any name of sdata.distribution.",
    "Maximum likelihood is the standard way to fit a distribution (Venables & Ripley 2002; Delignette-Muller & "
    "Dutang 2015); a note says how the curve was scaled to counts.",
    ("venables2002", "delignette2015"), "P3", "Only after a histogram or density; at least 2 values.",
    "convention")
BASIS["draw_smooth_line"] = _b(
    "LOWESS as R lowess() with its defaults: the nearest 2/3 of the dots, 3 robustness steps, delta = 1 % of the x "
    "range.",
    "test_method=\"loess\" (R loess, with a confidence band), \"spline\" (R smooth.spline), or a moving average and the "
    "other window methods.",
    "LOWESS is Cleveland's robust local regression (Cleveland 1979) and R's lowess() default; its robustness "
    "steps keep a single outlier from pulling the line.",
    ("cleveland1979",), "P3",
    "A number for smoothness= with LOWESS is refused; with_confidence_band= needs test_method=\"loess\"; window methods "
    "need evenly spaced x.", "convention")
BASIS["draw_qq_dots"] = _b(
    "Against the normal distribution (SciPy probplot): dots at Filliben's positions, and the line by least "
    "squares through the dots.",
    "distribution= any name (fitted by maximum likelihood first); for_each_group_in=.",
    "The Q-Q plot is Wilk & Gnanadesikan's way to compare data with a distribution; Filliben's positions are "
    "SciPy's (Filliben 1975). R's qqnorm() uses slightly different positions and qqline() a line through the "
    "quartiles, which the help says.",
    ("wilk1968", "filliben1975"), "P3", "Fewer than 3 values are refused (a group is left out, with a note).",
    "convention")
BASIS["draw_side_histograms"] = _b(
    "Bins from NumPy's 'auto' rule (the larger of Sturges' and Freedman-Diaconis' numbers), at most 50, the same "
    "edges for every group.",
    "There is no option for the bins here.",
    "The 'auto' rule chooses the number of bins from the data (Sturges 1926; Freedman & Diaconis 1981).",
    ("sturges1926", "freedman1981"), "P3", "", "convention")
BASIS["sdata.draw_all_pairs"] = _b(
    "Dots for each pair of columns; on the diagonal a histogram with seaborn's own bins, or with colour= a "
    "density with Scott's bandwidth.",
    "columns= chooses up to 10 columns.",
    "seaborn pairplot's own choices (Scott 1992 for the bandwidth).",
    ("scott1992",), "P3", "Fewer than 2 or more than 10 number columns are refused.", "convention")
BASIS["draw_heatmap"] = _b(
    "viridis colours; when the values lie on both sides of 0, a blue-to-red scale centred at 0. Repeated cells are "
    "averaged; cluster=True uses average linkage on Euclidean distances.",
    "use_colour_scale() for another scale; cluster=True.",
    "viridis shows equal steps in the data as equal steps in lightness and reads in grey and with colour "
    "blindness (Nuñez et al. 2018; Crameri et al. 2020); a diverging scale centred on a meaningful middle is the "
    "ColorBrewer advice (Harrower & Brewer 2003). The clustering is seaborn clustermap's own choice.",
    ("nunez2018", "crameri2020", "harrower2003"), "P2",
    "cluster=True with empty cells, or with fewer than 2 rows or columns, is refused.")
BASIS["use_colours"] = _b(
    "The Okabe-Ito colours for groups (blue, orange, green, vermilion, reddish purple, sky blue, yellow, black).",
    "use_colours(\"a\", \"b\", ...) for your own; use_colour() for one colour.",
    "Readers with colour blindness can tell the Okabe-Ito colours apart, and they stay distinct in print (Okabe & "
    "Ito 2008; Wong 2011).",
    ("okabe2008", "wong2011"), "P1", "With more groups than colours the colours repeat, and a note says so (once).")
BASIS["use_colour_scale"] = _b(
    "viridis for numbers; with middle=, a blue-to-red scale (RdBu) with the same change of colour per unit on "
    "both sides.",
    "Any named scale (cividis, magma, blues ...), your own colours, log_scale=True, steps=, between=.",
    "Rainbow scales distort the data and fail with colour blindness; perceptually uniform scales such as viridis "
    "and cividis do not (Liu & Heer 2018; Nuñez et al. 2018; Crameri et al. 2020). Diverging scales belong to data "
    "with a meaningful middle (Harrower & Brewer 2003).",
    ("liu2018", "nunez2018", "crameri2020", "harrower2003"), "P2",
    "log_scale=True with values at or below 0 is refused; middle= with log_scale= or steps= is refused; an unknown name is "
    "refused with a list of colour-blind-safe scales; a rainbow scale (jet, rainbow, hsv ...) gets a note (once).")
BASIS["draw_interaction_lines"] = _b(
    "The average of each group joined by lines, with 95 % t intervals (as R t.test()), groups moved a little "
    "apart.",
    "table.explain(using=[..., ...]) and table.find_model_averages_of(within_each_group_in=) for the test.",
    "seaborn's own default is a bootstrap interval that changes from run to run; the t interval is the one R and "
    "most textbooks give. The picture is printed with the reminder to test the interaction, not read it by eye: a "
    "clear difference in one group and none in the other is not yet a difference between the groups (Gelman & Stern "
    "2006).",
    ("gelman2006",), "P3",
    "y must hold numbers; x and colour need 2 to 12 groups each (more: add_group_column or fit_line).", "convention")

# ---- Tables: rows, empty cells, columns
BASIS["table.keep_rows_where"] = _b(
    "is_above= means strictly above (>); rows with an empty cell in the column are left out, as pandas and Polars "
    "do.",
    "is_at_least= for >=; the other conditions (is_below=, is_between= ...).",
    "The words say exactly which comparison is made; leaving out empty cells is what pandas, Polars and R's "
    "subset() do.",
    (), "P3", "", "convention")
BASIS["table.show_rows_with_outliers"] = _b(
    "Tukey's rule: values more than 1.5 x IQR below the first or above the third quartile (quartiles as R "
    "quantile(type = 7)), within each group when asked.",
    "test_method=\"3 IQR\" (any k IQR), \"3 standard deviations\" (any k), or a test: \"grubbs\", \"dixon\", "
    "\"rosner\" (run in R).",
    "Tukey's fences are the box-plot rule and are not pulled by the outliers themselves, unlike a rule of k "
    "standard deviations. They flag about 0.7 % of clean bell-shaped values, so in a sample of 100 one value is "
    "often flagged (Hoaglin, Iglewicz & Tukey 1986); Hoaglin & Iglewicz 1987 suggest k = 2.2 for labelling, and "
    "Leys et al. 2013 the median plus or minus 2.5 MAD. The rule shows rows to look at, not rows to remove.",
    ("hoaglin1986", "hoaglin1987", "leys2013"), "P3",
    "Refused for non-number columns. A k-SD rule that no value could reach with n values is flagged; the tests "
    "warn that they assume bell-shaped data and skip groups with fewer than 3 values.", "convention")
BASIS["table.remove_rows_with_outliers"] = _b(
    "The same rule as show_rows_with_outliers: Tukey's 1.5 x IQR fences.",
    "test_method= as show_rows_with_outliers.",
    "As show_rows_with_outliers. ICH E9 asks that outlier handling be decided in advance and that results be "
    "reported with and without the values; simplydata names every row it removes, so that both analyses can be "
    "run. With 1.5 x IQR, clean values are removed too in larger samples (Hoaglin & Iglewicz 1987).",
    ("hoaglin1986", "hoaglin1987", "ich_e9"), "P3", "As show_rows_with_outliers; the removed rows are printed.",
    "convention")
BASIS["table.add_z_score_column"] = _b(
    "(value - average) / standard deviation with n - 1, as R scale(); within each group when asked.",
    "There is no other kind of standard deviation here.",
    "The n - 1 standard deviation is the sample standard deviation that R, pandas and the GUM use.",
    ("gum2008",), "P3", "A group with fewer than 2 values gets empty z-scores.", "convention")

# ---- Summaries
BASIS["table.find_average_of"] = _b(
    "One row for each group, the groups sorted (an empty group cell is a group of its own, last); empty cells are "
    "skipped, as pandas and Polars do. interval= gives the t interval, as R t.test().",
    "interval= for the interval; weights= for a weighted average; every= for dates by week, month or year.",
    "Skipping empty cells and saying how many were skipped is what pandas, Polars and R's mean(na.rm = TRUE) do; "
    "NumPy would give nan. The t interval of the average is Student's (Student 1908), the interval of R t.test().",
    ("student1908",), "P3", "A note gives how many empty cells were skipped; one value gives no interval.",
    "convention")
BASIS["table.find_median_of"] = _b(
    "The middle value; interval= gives the exact interval from the order statistics (as R "
    "DescTools::MedianCI(method = \"exact\")).",
    "interval= sets the level.",
    "The order-statistic interval of the median needs no assumption about the shape of the data (Campbell & "
    "Gardner 1988).",
    ("campbell1988",), "P2", "With few values one end of the interval can be empty, which is said.")
BASIS["nums.find_median"] = _b(
    "The middle value, empty values skipped (np.nanmedian); NumPy's np.median would give nan.",
    "remove_empty_numbers() first if you want them gone for later steps too.",
    "Skipping empty values and saying so is what pandas and R's median(na.rm = TRUE) do.",
    (), "P3", "", "convention")
BASIS["table.find_standard_deviation_of"] = _b(
    "The sample standard deviation, dividing by n - 1, as pandas and R sd(); interval= gives the chi-square "
    "interval (R DescTools::VarCI).",
    "weights= with weight_kind=\"frequency\" (default) or \"analytic\".",
    "The n - 1 form is the experimental standard deviation of the GUM and the default of R and pandas; NumPy's "
    "default divides by n. The chi-square interval follows DescTools and holds only for bell-shaped values, which "
    "the help says; Bonett 2006 gives an interval that does not need a bell shape.",
    ("gum2008", "bonett2006"), "P1",
    "Negative weights are refused; a group with total weight of 1 or less gets an empty value.")
BASIS["table.find_percentile_of"] = _b(
    "Linear interpolation between the values (test_method=\"linear\", R quantile(type = 7)), the default of R, NumPy "
    "and pandas; interval= gives the exact order-statistic interval (SciPy quantile_test, Thompson 1936).",
    "test_method= 1 to 9 (Hyndman & Fan's types) or a NumPy method name; weights= with weight_kind=.",
    "Type 7 is the shared default of R, NumPy and pandas, so results match theirs. Hyndman & Fan 1996, who "
    "compared the nine definitions, recommend type 8; SPSS and Minitab use type 6. The help names both. The "
    "interval is Thompson's, splitting the chance of missing evenly between the ends; R DescTools::QuantileCI("
    "method = \"exact\") picks, for percents other than 50, the nearby pair of order statistics whose coverage is "
    "closest above the level, so the ends can differ; both are exact.",
    ("hyndman1996", "thompson1936"), "P3", "percent= outside 0 to 100 is refused; interval= works with test_method=\"linear\" only.",
    "convention")
BASIS["table.find_summary_of"] = _b(
    "Count, average, standard deviation (n - 1), smallest, median, biggest. When asked: skewness G1 and excess "
    "kurtosis G2 (the adjusted forms of SAS, SPSS and R e1071 type 2), the MAD scaled by 1.4826 (as R mad()), a 10 % "
    "trimmed average, a 20 % winsorised average (the lowest and highest fifth of the values moved to the nearest "
    "value kept).",
    "show= chooses the measures (and the trimmed and winsorised shares).",
    "Joanes & Gill 1998 compare the skewness and kurtosis formulas in use; the 1.4826 factor makes the MAD estimate "
    "the standard deviation of bell-shaped data (Rousseeuw & Croux 1993). The 10 % trimmed share is simplydata's "
    "starting value (R's mean() trims nothing unless asked); Wilcox & Keselman 2003 recommend 20 % for both "
    "trimmed and winsorised averages. The harmonic mean is the average for rates over equal amounts (Ferger 1931). "
    "The standard error is the standard deviation divided by the square root of the count: how much the average "
    "would vary from sample to sample, not how much the values vary (Altman & Bland 2005).",
    ("joanes1998", "rousseeuw1993", "wilcox2003", "ferger1931", "altman2005"), "P3",
    "Skewness needs 3 values and kurtosis 4; a trimmed share of 50 % or more is refused.", "convention")
BASIS["table.find_percent_of_rows_where"] = _b(
    "The exact (Clopper-Pearson) 95 % interval, as R binom.test(); rows with an empty cell are left out of the "
    "count, with a note.",
    "interval_by=\"wilson\" or \"agresti-coull\".",
    "The exact interval never covers less than 95 % and is the one R binom.test() prints. Method comparisons find "
    "it wider than needed and prefer Wilson's or Agresti-Coull's interval (Agresti & Coull 1998; Brown, Cai & "
    "DasGupta 2001), which interval_by= gives.",
    ("clopper1934", "wilson1927", "agresti1998", "brown2001"), "P3", "Empty cells are counted and left out, with "
    "a note.", "convention")
BASIS["table.count_each"] = _b(
    "The count of each value only (pandas value_counts()); in_percent=True adds the percents (within each group "
    "with for_each_group_in=). With in_percent=True and interval=: Sison and Glaz's simultaneous intervals for all "
    "the shares at once (as R DescTools::MultinomCI).",
    "interval= sets the level; in_percent=True adds the percents.",
    "Separate intervals for each share would together cover less than 95 %; Sison & Glaz 1995 give intervals that "
    "cover all the shares together. May & Johnson 2000 found them good with many groups and small counts, and "
    "Goodman's intervals better with few groups and large counts.",
    ("sison1995", "may2000"), "P2", "Fewer than 2 values are refused.")
BASIS["table.find_interval_of"] = _b(
    "A BCa bootstrap interval (bias-corrected and accelerated) from 9999 resamples, seed 1, as R "
    "boot::boot.ci(type = \"bca\").",
    "test_method=\"percentile bootstrap\" or \"reverse percentile bootstrap\"; resamples=, with_seed=.",
    "BCa intervals come close to their stated level faster as the rows grow (they are second-order accurate) and "
    "correct for bias and skew, where the simple percentile interval is not (Efron 1987; DiCiccio & Efron 1996). The "
    "seed makes the answer repeat.",
    ("efron1987", "diciccio1996", "hesterberg2015"), "P2",
    "Fewer than 2 values per group, a seed that is not a whole number and fewer than 99 resamples are refused; below "
    "20 values a note says the interval is often too narrow (Hesterberg 2015); when BCa cannot be worked out the "
    "note names the percentile bootstrap; above 50,000 values a note says that BCa's jackknife (the statistic worked "
    "out again with each row left out in turn) works the summary out once per value, so its time grows with the "
    "square of the values. The resamples go to SciPy in batches of about 256 MB (the same draws, so the same "
    "interval), so the memory grows with the values only.")
BASIS["table.find_correlation_between"] = _b(
    "Pearson's r with its 95 % interval (Fisher's z, SciPy) and a two-sided p-value; the strength in words "
    "(below 0.2 very weak ... 0.8 and above very strong).",
    "test_method=\"spearman\" (Fisher-z interval, DescTools::SpearmanRho), \"kendall\" (tau-b, asymptotic "
    "interval), \"somers\", \"gamma\"; allowing_for= (partial correlation); p_value_by=\"shuffling\"; "
    "interval_by=\"bootstrap\".",
    "Pearson's r is the usual measure of a straight-line link (Pearson 1896) and its Fisher-z interval the usual "
    "interval (Fisher 1915 for the distribution of r). Bonett & Wright 2000 propose a better standard error for Spearman's rho "
    "than the plain Fisher-z one used here. Spearman's p-value for fewer than 1290 rows without ties is R "
    "cor.test()'s default, algorithm AS 89 (Best & Roberts 1975), run in R. The strength words follow Evans' "
    "(1996) textbook scale, chosen by simplydata; scales differ between fields (Schober et al. 2018), so the number "
    "is always printed with the words.",
    ("pearson1896", "fisher1915", "bonett2000", "schober2018", "best1975", "evans1996"), "P3",
    "Fewer than 3 complete rows and constant columns are refused; with 3 or more columns the p-values are not "
    "adjusted, and a note points to add_adjusted_p_value_column.", "convention")

# the statistics book, chapter 7: correlation, lines and curves (the options of find_correlation_between and
# draw_smooth_line that had no tested example; each DOI looked up in Crossref on 2026-12-15)
REFERENCES.update({
    "pearson1896": _ref("Pearson 1896", "Pearson K (1896). Mathematical contributions to the theory of evolution. "
                        "III. Regression, heredity, and panmixia. Philosophical Transactions of the Royal Society of "
                        "London, Series A 187:253-318.", doi="10.1098/rsta.1896.0007"),
    "spearman1904": _ref("Spearman 1904", "Spearman C (1904). The Proof and Measurement of Association between Two "
                         "Things. The American Journal of Psychology 15(1):72-101.", doi="10.2307/1412159"),
    "kendall1938": _ref("Kendall 1938", "Kendall MG (1938). A New Measure of Rank Correlation. Biometrika "
                        "30(1-2):81-93.", doi="10.1093/biomet/30.1-2.81"),
    "somers1962": _ref("Somers 1962", "Somers RH (1962). A New Asymmetric Measure of Association for Ordinal "
                       "Variables. American Sociological Review 27(6):799-811.", doi="10.2307/2090408"),
    "goodman1954": _ref("Goodman & Kruskal 1954", "Goodman LA, Kruskal WH (1954). Measures of Association for Cross "
                        "Classifications. Journal of the American Statistical Association 49(268):732-764.",
                        doi="10.1080/01621459.1954.10501231"),
    "anscombe1973": _ref("Anscombe 1973", "Anscombe FJ (1973). Graphs in Statistical Analysis. The American "
                         "Statistician 27(1):17-21.", doi="10.1080/00031305.1973.10478966"),
    "kim2015": _ref("Kim 2015", "Kim S (2015). ppcor: An R Package for a Fast Calculation to Semi-partial "
                    "Correlation Coefficients. Communications for Statistical Applications and Methods 22(6):665-674.",
                    doi="10.5351/CSAM.2015.22.6.665"),
    "craven1978": _ref("Craven & Wahba 1978", "Craven P, Wahba G (1978). Smoothing noisy data with spline functions. "
                       "Numerische Mathematik 31(4):377-403.", doi="10.1007/BF01404567"),
})
BASIS['table.find_correlation_between test_method="spearman"'] = _b(
    "Spearman's rho, Pearson's r of the ranks (SciPy spearmanr); its p-value from R cor.test() (algorithm AS 89) for "
    "fewer than 1290 rows without tied values, SciPy's t approximation otherwise; its 95 % interval from R "
    "DescTools::SpearmanRho().",
    "Pearson's r (the default); test_method=\"kendall\".",
    "Spearman 1904 measured a link by the ranks, so any link that keeps going one way counts, and a few far-out "
    "values pull it little. AS 89 (Best & Roberts 1975) is R's p-value for small samples without ties.",
    ("spearman1904", "best1975"), "P3", "", "convention")
BASIS['table.find_correlation_between test_method="kendall"'] = _b(
    "Kendall's tau-b (SciPy kendalltau, as R cor.test(method = \"kendall\")), its p-value from SciPy; its 95 % "
    "interval from R DescTools::KendallTauB().",
    "Pearson's r (the default); test_method=\"spearman\"; test_method=\"somers\" or \"gamma\" for ordered groups.",
    "Kendall 1938 defined tau from the pairs of rows that agree and disagree in order; tau-b is the form that "
    "allows for tied values, the default of SciPy and R.",
    ("kendall1938",), "P3", "", "convention")
BASIS['table.find_correlation_between test_method="somers"'] = _b(
    "Somers' d of the second column given the first, with its 95 % interval, from R "
    "DescTools::SomersDelta(direction = \"column\").",
    "test_method=\"gamma\"; test_method=\"kendall\" (the same pairs, but symmetric).",
    "Somers 1962 made an asymmetric measure for ordered groups: it asks how well the first column predicts the "
    "order of the second. SciPy somersd gives the same d but no interval, so the numbers come from R.",
    ("somers1962",), "P3", "Needs R (DescTools).", "convention")
BASIS['table.find_correlation_between test_method="gamma"'] = _b(
    "Goodman and Kruskal's gamma with its 95 % interval, from R DescTools::GoodmanKruskalGamma().",
    "test_method=\"somers\"; test_method=\"kendall\".",
    "Goodman & Kruskal 1954 defined gamma from the pairs in the same and in the opposite order, leaving tied pairs "
    "out, so with many ties it is often further from 0 than tau. Python has no gamma, so it comes from R.",
    ("goodman1954",), "P3", "Needs R (DescTools).", "convention")
BASIS["table.find_correlation_between three or more columns"] = _b(
    "The table of Pearson's r for every pair (pandas DataFrame.corr()), each pair on the rows where both columns have "
    "a number, as R cor(use = \"pairwise.complete.obs\"); the strongest pairs printed with their p-values, not "
    "adjusted.",
    "show=\"p-value\" (the table of p-values); show=\"each pair\" (one row per pair, for "
    "add_adjusted_p_value_column).",
    "The table holds the same r as two columns at a time (Pearson 1896). Pairwise rows use every number; R's default "
    "use = \"everything\" gives NA with an empty cell. The p-values are not adjusted, and a note says how to.",
    ("pearson1896",), "P3", "", "convention")
BASIS['draw_smooth_line test_method="spline"'] = _b(
    "A natural cubic smoothing spline, as R smooth.spline(all.knots = TRUE), its smoothness chosen by R by "
    "generalised cross-validation; the curve is SciPy make_smoothing_spline at R's lambda.",
    "LOWESS (the default); test_method=\"loess\"; smoothness= a number (R's lambda, no R needed).",
    "Generalised cross-validation chooses the smoothness from the data (Craven & Wahba 1978); the smoothing spline is "
    "the curve that balances closeness to the dots against bending (Green & Silverman 1994).",
    ("craven1978", "green1994"), "P3", "smoothness=\"auto\" needs R.", "convention")

# ---- Statistical tests
BASIS["table.compare_averages_of"] = _b(
    "Two groups: Welch's t-test, which does not assume both groups have the same spread. Three or more: Welch's "
    "one-way ANOVA (as R oneway.test()). Effect sizes: Hedges' g with the pooled standard deviation (as R "
    "effectsize::hedges_g()), or omega squared from the classic ANOVA.",
    "test_method=\"student\", \"anova\", \"yuen\", \"brunner-munzel\", \"alexander-govern\", \"median\", "
    "\"jonckheere\"; based_on=\"ranks\" (Mann-Whitney, Kruskal-Wallis).",
    "Welch's test keeps its error rate when the spreads differ and loses almost nothing when they are equal, so it "
    "is recommended as the default, without a preliminary test of the spreads (Welch 1947; Zimmerman 2004; Ruxton "
    "2006; Delacre et al. 2017); the same holds for Welch's F against the classic ANOVA (Welch 1951; Delacre et al. "
    "2019). The pooled-SD Hedges' g is approximate when the spreads differ; omega squared is much less biased than "
    "eta squared (Okada 2013; Albers & Lakens 2018). In Okada's simulations epsilon squared was the least biased of "
    "the three, and omega squared had the smallest typical error (root mean squared error).",
    ("welch1947", "zimmerman2004", "ruxton2006", "delacre2017", "welch1951", "delacre2019", "lakens2013",
     "okada2013", "albers2018", "rochon2012"), "P2",
    "Fewer than 2 values in a group or no spread at all is refused; one-sided tests with 3 or more groups are "
    'refused. A Shapiro-Wilk note per group suggests based_on="ranks" for small, clearly skewed groups; it never '
    "switches the test: a normality pre-test changes the error rates of the test that follows, given its result, and "
    "is not correct in theory, although the overall error rate stayed acceptable in the simulations of Rochon, "
    "Gondan & Kieser 2012.")
BASIS["table.compare_averages_of based_on="] = _b(
    "Mann-Whitney U for two groups (below 50 values per group an exact p-value: without ties from SciPy, with tied "
    "values the exact conditional one from R wilcox.test(), as R 4.6 gives it; from 50 values, or with ties and no R, "
    "the normal approximation with continuity correction), with the Hodges-Lehmann shift; Kruskal-Wallis for three "
    "or more.",
    "based_on=\"averages\" (the default, Welch).",
    "Rank tests need no bell shape, but they compare more than the medians, and are not robust to unequal "
    "spreads (Fagerland & Sandvik 2009; Fay & Proschan 2010): that is why they are an option, not the default.",
    ("mann1947", "kruskal1952", "hodges1963", "fagerland2009", "fay2010"), "P3",
    "test_method= must then be a rank test.", "convention")
BASIS["table.compare_averages_of p_value_by="] = _b(
    "The p-value from 9999 random shuffles of the group labels (seed 1), exact when there are fewer arrangements "
    "than that; two-sided p twice the smaller side, as R perm::permTS().",
    "shuffles=, with_seed=.",
    "A permutation test needs only that the group labels could be swapped under the null hypothesis (Ernst 2004). "
    "9999 shuffles and seed 1 are simplydata's starting values; the seed makes the answer repeat.",
    ("ernst2004",), "P5", "Two groups and the Welch or Student test only; fewer than 99 shuffles are refused.",
    "starting value")
BASIS['table.compare_averages_of test_method="student"'] = _b(
    "Student's t-test, with the two spreads pooled into one (as R t.test(var.equal = TRUE)); the groups in sorted "
    "order, so a difference is the first minus the second.",
    "Welch's t-test (the default).",
    "Student's test is exact when the true spreads are equal, but its error rate drifts when they differ and the "
    "groups have different sizes; Welch's test loses almost nothing when they are equal (Welch 1947; Delacre et al. "
    "2017). So Student's test is an option for readers who know the spreads are equal.",
    ("student1908", "welch1947", "delacre2017"), "P2", "", "published")
BASIS["table.compare_averages_of sides="] = _b(
    "sides=1 with higher= or lower= naming the group expected higher or lower: a one-sided test, with a one-sided "
    "interval (as R t.test(alternative =)).",
    "sides=2 (the default).",
    "A one-sided test is right only when the direction was fixed before the data were seen and a result the other "
    "way would lead to the same decision as no difference (Ruxton & Neuhäuser 2010); the printout says so.",
    ("ruxton2010",), "P3", "Three or more groups with sides=1 are refused.", "published")
BASIS['table.compare_averages_of test_method="brunner-munzel"'] = _b(
    "The Brunner-Munzel test, with the t distribution for the p-value (SciPy's default, as R "
    "brunnermunzel.test()).",
    "based_on=\"ranks\" (Mann-Whitney).",
    "Brunner & Munzel 2000 test whether values of one group tend to lie higher without assuming equal spreads or "
    "shapes, where Mann-Whitney can go wrong (Fay & Proschan 2010).",
    ("brunner2000", "fay2010"), "P3", "", "published")
BASIS['table.compare_averages_of test_method="yuen"'] = _b(
    "Yuen's test of 20 % trimmed averages, each group with its own spread (as R WRS2::yuen(tr = 0.2)).",
    "Welch's t-test (the default).",
    "Yuen 1974 extends Welch's test to trimmed averages, so a few extreme values matter less; 20 % is the usual "
    "amount cut from each end.",
    ("yuen1974",), "P3", "", "convention")
BASIS["table.compare_before_and_after based_on="] = _b(
    "The Wilcoxon signed-rank test with the matched-pairs rank-biserial correlation, as R 4.6 wilcox.test(): below "
    "50 rows an exact p-value (without ties or zero changes from SciPy; with tied or zero changes the exact "
    "conditional one, V and p from R wilcox.test() itself, the zero changes ranked and then left out); from 50 "
    "rows, or with ties and no R, the normal approximation with continuity correction, rows with no change left "
    "out (as R wilcox.test(exact = FALSE)).",
    "based_on=\"averages\" (the paired t-test, the default); test_method=\"sign\".",
    "The signed-rank test needs no bell shape, but it assumes the changes are symmetric about their centre "
    "(Wilcoxon 1945; Hollander, Wolfe & Chicken 2015), so it is an option, not the default.",
    ("wilcoxon1945", "hollander2015"), "P3", "", "convention")
BASIS['table.compare_before_and_after test_method="sign"'] = _b(
    "The sign test: rows with no change left out, the exact binomial p-value on the ups and downs (as R "
    "DescTools::SignTest()).",
    "based_on=\"ranks\" (Wilcoxon signed-rank).",
    "The sign test assumes only that the changes are independent; it ignores their size, so it is safe for "
    "lopsided changes but finds less (Dixon & Mood 1946).",
    ("dixon1946",), "P3", "", "convention")
BASIS["table.compare_before_and_after yes or no columns"] = _b(
    "McNemar's test with continuity correction (as R mcnemar.test()), with the change in percent and its interval "
    "from R exact2x2::mcnemarExactDP().",
    "p_value_by=\"exact\" (the exact binomial test on the rows that changed).",
    "Only the rows that changed carry information about the change (McNemar 1947). The corrected test is R's "
    "default; Fagerland, Lydersen & Laake 2013 found the uncorrected asymptotic and mid-p tests better, and the "
    "exact test conservative.",
    ("mcnemar1947", "fagerland2013"), "P3", "", "convention")
# the statistics book, chapter 5: several groups (their averages, their pairs and their spreads)
BASIS['table.compare_averages_of test_method="anova"'] = _b(
    "The classic one-way ANOVA, with one spread pooled from all the groups (as R summary(aov()) and "
    "oneway.test(var.equal = TRUE)), and omega-squared with its interval from R effectsize.",
    "Welch's ANOVA (the default); test_method=\"alexander-govern\".",
    "The classic F test is exact when the true spreads are equal, but its error rate drifts when the spreads and the "
    "group sizes differ; Welch's F loses little when they are equal (Welch 1951; Delacre et al. 2019). So the classic "
    "test is an option for readers who know the spreads are equal.",
    ("welch1951", "delacre2019"), "P2", "", "published")
BASIS['table.compare_averages_of test_method="alexander-govern"'] = _b(
    "The Alexander-Govern test (SciPy alexandergovern, as R onewaytests::ag.test()).",
    "Welch's ANOVA (the default).",
    "Alexander & Govern 1994 give an approximate test of several averages that, like Welch's, does not assume the "
    "groups have the same spread.",
    ("alexander1994",), "P3", "", "convention")
BASIS["table.compare_averages_of based_on= (3 groups)"] = _b(
    "The Kruskal-Wallis test with the correction for tied values (SciPy kruskal, as R kruskal.test()), with rank "
    "epsilon-squared and its bootstrap interval (R effectsize, seed 1).",
    "based_on=\"averages\" (Welch's ANOVA, the default); test_method=\"median\".",
    "Kruskal & Wallis 1952 extend the rank-sum test of two groups to several; it needs no bell shape. It asks whether "
    "the values of some groups tend to lie higher than others, not whether their medians differ, so it is an option, "
    "not the default.",
    ("kruskal1952",), "P3", "", "convention")
BASIS['table.compare_averages_of test_method="median"'] = _b(
    "Mood's median test: the chi-square test of the counts above and not above the overall median (SciPy "
    "median_test with its defaults, as R chisq.test(table(group, x > median(x)))).",
    "based_on=\"ranks\" (Kruskal-Wallis).",
    "The median test uses only which side of the overall median each value lies on, so in most settings it finds "
    "less than other rank tests (Freidlin & Gastwirth 2000); it is an option for readers who want medians only.",
    ("freidlin2000",), "P3", "", "convention")
BASIS['table.compare_averages_of test_method="jonckheere"'] = _b(
    "The Jonckheere-Terpstra test for a trend across the groups in the order in_order= gives (statsmodels "
    "jonckheere_terpstra, two-sided, normal approximation).",
    "based_on=\"ranks\" (Kruskal-Wallis, any difference).",
    "Jonckheere 1954 and Terpstra 1952 give this rank test against ordered alternatives: values that rise or fall along "
    "an order chosen beforehand, such as doses; Terpstra shows that its normal approximation holds with ties.",
    ("jonckheere1954", "terpstra1952"), "P3", "in_order= must list every group once.", "convention")
BASIS['table.compare_each_pair_of test_method="tukey"'] = _b(
    "Tukey's honest significant difference with one pooled spread, the Tukey-Kramer form when the groups differ in "
    "size (SciPy tukey_hsd, as R TukeyHSD(aov())), with intervals that hold for all the pairs at once.",
    "Welch's t-tests with Holm's correction (the default); test_method=\"games-howell\" when the spreads differ.",
    "Tukey-Kramer intervals hold for all the pairs at once (Kramer 1956), and they stay on the safe side when the "
    "groups differ in size (Hayter 1984). They assume equal spreads, which Games & Howell 1976 drop.",
    ("kramer1956", "hayter1984", "games1976"), "P2",
    "A note when the biggest standard deviation is more than twice the smallest.", "published")
BASIS['table.compare_each_pair_of test_method="games-howell"'] = _b(
    "The Games-Howell test (R rstatix::games_howell_test()), with intervals that hold for all the pairs at once.",
    "test_method=\"tukey\" (equal spreads); Welch's t-tests with Holm's correction (the default).",
    "Games & Howell 1976 use Tukey's studentized range with each pair's own spread and Welch's degrees of freedom, so "
    "the intervals allow for unequal spreads and group sizes.",
    ("games1976",), "P2", "", "published")
BASIS['table.compare_each_pair_of test_method="scheffe"'] = _b(
    "Scheffé's test (R DescTools::ScheffeTest()), with intervals that hold for all the pairs at once.",
    "test_method=\"tukey\" for the pairs alone.",
    "Scheffé's intervals hold for every comparison of the averages, not only the pairs (Scheffé 1953), so for the "
    "pairs alone they are wider than Tukey's.",
    ("scheffe1953",), "P3", "", "convention")
BASIS['table.compare_each_pair_of test_method="lsd"'] = _b(
    "Fisher's least significant difference: each pair by a t-test with the spread pooled from all the groups, NOT "
    "adjusted for the number of pairs (R DescTools::PostHocTest(method = \"lsd\")).",
    "Welch's t-tests with Holm's correction (the default); test_method=\"tukey\".",
    "Without an adjustment the chance of a false alarm grows with the number of pairs; after a significant ANOVA it "
    "stays at 5 % for three groups only (Hayter 1986). The sentence says that the p-values are not adjusted.",
    ("hayter1986",), "P3", "", "convention")
BASIS['table.compare_each_pair_of test_method="dunn"'] = _b(
    "Dunn's test on the mean ranks of all the groups (R FSA::dunnTest()), adjusted with Holm's method by R p.adjust().",
    "based_on=\"ranks\" (Mann-Whitney U for each pair, with Holm's correction); test_method=\"conover\".",
    "Dunn 1964 compares each pair on the ranks of all the groups together, the usual follow-up to the Kruskal-Wallis "
    "test; Holm's method keeps the chance of any false alarm to at most 5 % (Holm 1979). Mean-rank tests make each "
    "pair depend on the other groups in the study (Benavoli et al. 2016).",
    ("dunn1964", "holm1979", "benavoli2016"), "P3", "", "convention")
BASIS['table.compare_each_pair_of show="letters"'] = _b(
    "A compact letter display from the pairs' adjusted p-values, at 0.05 (R multcompView::multcompLetters()).",
    "show=\"pairs\" (the default).",
    "Piepho 2004 gives an algorithm for letters that show every pairwise result: groups that share a letter do not "
    "differ clearly.",
    ("piepho2004",), "P3", "", "convention")
BASIS['table.compare_spreads_of test_method="bartlett"'] = _b(
    "Bartlett's test (SciPy bartlett, as R bartlett.test()), with a note for each group that does not look "
    "bell-shaped.",
    "Levene's test (the default); test_method=\"fligner\".",
    "Bartlett's test (Bartlett 1937) works well for bell-shaped values, but in Conover, Johnson & Johnson's comparison "
    "it gave far too many false alarms when they were not (Conover et al. 1981).",
    ("bartlett1937", "conover1981"), "P2", "", "published")
BASIS['table.compare_spreads_of test_method="fligner"'] = _b(
    "The Fligner-Killeen test of the distances from each group's median (SciPy fligner(center=\"median\"), as R "
    "fligner.test()).",
    "Levene's test (the default); test_method=\"bartlett\".",
    "In Conover, Johnson & Johnson's comparison, the median-centred Fligner-Killeen test was among the few tests that "
    "kept their error rate without a bell shape (Fligner & Killeen 1976; Conover et al. 1981).",
    ("fligner1976", "conover1981"), "P2", "", "published")
BASIS['table.compare_spreads_of test_method="f"'] = _b(
    "The F test of the ratio of two variances (R var.test()), with its interval.",
    "Levene's test (the default); test_method=\"ansari\" or \"mood\".",
    "The F test is exact for bell-shaped values, but very sensitive to their shape (Box 1953), so it is an option, "
    "not the default.",
    ("box1953",), "P2", "Two groups only.", "published")
BASIS['table.compare_spreads_of test_method="ansari"'] = _b(
    "The Ansari-Bradley test: SciPy ansari, as R ansari.test(); with tied values, or 50 to 54 values in a group "
    "(SciPy still exact, R not), R ansari.test() itself; without R then SciPy's p-value, and the printout says how "
    "R's differs.",
    "Levene's test (the default); test_method=\"mood\" or \"f\".",
    "Ansari & Bradley 1960 give a rank test of spread for two groups; it needs no bell shape, but it assumes both "
    "groups have the same middle.",
    ("ansari1960",), "P3", "Two groups only.", "convention")
BASIS['table.compare_spreads_of test_method="mood"'] = _b(
    "Mood's test of scale (SciPy mood, as R mood.test()).",
    "Levene's test (the default); test_method=\"ansari\" or \"f\".",
    "Mood 1954 studies a rank test of spread for two groups; it needs no bell shape, but it assumes both groups have "
    "the same middle.",
    ("mood1954",), "P3", "Two groups only.", "convention")
BASIS["table.compare_averages_of same_within="] = _b(
    "Two one-sided tests (TOST) with Welch's t, the larger p-value counting, with the 90 % interval (as R "
    "TOSTER::t_TOST()).",
    "not_lower= or not_higher= for non-inferiority.",
    "'No evidence of a difference' is not evidence of no difference; the TOST procedure tests equivalence directly "
    "(Schuirmann 1987; Lakens 2017), and Welch's form keeps it valid when the spreads differ (statsmodels' own "
    "default pools them).",
    ("schuirmann1987", "lakens2017"), "P2", "The margin must lie on both sides of 0; two groups only.")
BASIS["table.compare_averages_of matched_by="] = _b(
    "Repeated-measures ANOVA with the Greenhouse-Geisser correction and Mauchly's test (R afex::aov_ez(), whose "
    "default this is).",
    "table.explain(grouped_by=) for a mixed model; compare_matched_columns() for a rank test on columns.",
    "Repeated measurements on the same subject are not independent, and the test expects the differences between any "
    "two measurements to vary equally (sphericity); a correction for unequal ones keeps the error rate (Greenhouse & "
    "Geisser 1959). The Greenhouse-Geisser correction is conservative when they are nearly equal; in simulations of "
    "designs without groups, Haverkamp & Beauducel 2017 found the Huynh-Feldt correction (Huynh & Feldt 1976) "
    'better, which test_method="huynh-feldt" gives. The effect size is the generalised eta-squared, which can be '
    "compared across designs with and without repeated measures (Olejnik & Algina 2003).",
    ("greenhouse1959", "huynh1976", "haverkamp2017", "olejnik2003"), "P3",
    "Refused with based_on=, sides=, p_value_by=, same_within=; test_method= takes only \"greenhouse-geisser\" "
    "and \"huynh-feldt\".", "convention")
BASIS['table.compare_averages_of test_method="huynh-feldt"'] = _b(
    "The repeated-measures ANOVA with the Huynh-Feldt correction (R afex anova(correction = \"HF\"), from R car's "
    "summary of the multivariate model); an epsilon above 1 is used as 1, as car and afex do. With groups that do "
    "not change within a person (a mixed ANOVA), car uses Lecoutre's (1991) form of the epsilon, so the Huynh-Feldt "
    "df and p-value can differ from SPSS's, which used the 1976 formula at least up to 2007 (Dalgaard 2007).",
    "Leave out test_method= (or test_method=\"greenhouse-geisser\") for the Greenhouse-Geisser correction.",
    "Huynh & Feldt 1976 corrected Greenhouse-Geisser's epsilon for its bias, which makes the Greenhouse-Geisser "
    "correction too strict when sphericity nearly holds; the Huynh-Feldt epsilon is never below Greenhouse-Geisser's, "
    "so it corrects less. When epsilon is low, Huynh-Feldt's can be too large (Huynh & Feldt 1976; Dalgaard 2007), "
    "and a common rule of thumb keeps Greenhouse-Geisser below about 0.75 (Girden 1992); Haverkamp & Beauducel 2017 "
    "found Huynh-Feldt the better of the two in their simulations of designs without groups. Its epsilon can be "
    "above 1, which car and afex then use as 1 (no correction).",
    ("huynh1976", "lecoutre1991", "haverkamp2017", "girden1992", "dalgaard2007"), "P3",
    "Needs matched_by=; refused with based_on=\"trimmed averages\" (WRS2::rmanova has its own Huynh-Feldt-type "
    "correction); both epsilons are given in the result whichever is chosen.", "published")
BASIS["table.compare_averages_of grouped_by="] = _b(
    "Nested ANOVA: the treatment is tested against the variation between the units, such as the animals (R aov() "
    "with Error(unit)), not between readings.",
    "table.explain(grouped_by=) for a mixed model.",
    "Readings of one unit are not independent; testing them as if they were is pseudoreplication (Hurlbert 1984). "
    "The nested ANOVA tests the treatment against the units (Sokal & Rohlf 1995, whose rat liver glycogen data are "
    "the example).",
    ("hurlbert1984", "sokal1995"), "P2",
    "Units that are not nested in one group, units with one row and fewer than 2 units per group are refused; an "
    "unbalanced design gets a note pointing to a mixed model.")
BASIS["table.compare_averages_of for_each_group_in= with a list of columns"] = _b(
    "MANOVA with Pillai's trace first, as R summary(manova()).",
    "The other three statistics stay in the table.",
    "Pillai's trace is the most robust of the four MANOVA statistics when groups differ in size or spread (Olson "
    "1974, 1976). A MANOVA first does not by itself guard the tests of each column that follow, so the printout "
    "says to adjust their p-values too (Huberty & Morris 1989).",
    ("olson1974", "olson1976", "huberty1989"), "P2", "Groups with no more rows than columns, and rank deficiency, are refused.")
BASIS["table.compare_each_pair_of"] = _b(
    "Each pair by Welch's t-test, the p-values adjusted with Holm's method (as R pairwise.t.test(pool.sd = FALSE, "
    "p.adjust.method = \"holm\")); with based_on=\"ranks\" Mann-Whitney U as R 4.6 pairwise.wilcox.test() (exact "
    "below 50 values per group, also with tied values).",
    "test_method=\"tukey\" (Tukey-Kramer), \"games-howell\", \"scheffe\", \"lsd\", \"dunn\", \"conover\"; "
    "based_on=\"ranks\" or \"percents\"; against= (Dunnett); show=\"letters\".",
    "Holm's method keeps the chance of any false alarm to at most 5 % and always finds at least as much as "
    "Bonferroni (it is uniformly more powerful) (Holm 1979; Aickin & Gensler 1996); multiplicity should be adjusted "
    "for and the method named (Bender & Lange 2001; ICH E9). Welch's test per pair keeps the error rate when spreads "
    "differ; it gives no simultaneous intervals, which Games & Howell's procedure does "
    "(test_method=\"games-howell\"; Games & Howell 1976). Tukey-Kramer (Kramer 1956) and Dunn's test (Dunn 1964) are "
    "options.",
    ("holm1979", "aickin1996", "bender2001", "ich_e9", "games1976", "kramer1956", "dunn1964"), "P1",
    "A pair where both groups have no spread is refused; Tukey prints a note when the largest spread is more than "
    "twice the smallest.")
BASIS["table.compare_each_pair_of against="] = _b(
    "Dunnett's test: each group against the one named, with simultaneous intervals (SciPy stats.dunnett, seeded).",
    "Leave out against= for all pairs.",
    "Dunnett's procedure compares several treatments with one control and keeps the family error rate (Dunnett "
    "1955).",
    ("dunnett1955",), "P2", "Refused with test_method=, based_on= or show=\"letters\".")
BASIS["table.compare_before_and_after"] = _b(
    "Numbers: the paired t-test with Cohen's d_z. Yes/no: McNemar's test with continuity correction (as R "
    "mcnemar.test()). Three or more kinds: Bowker's test of symmetry. Chosen from the kind of column.",
    "based_on=\"ranks\" (Wilcoxon signed-rank), test_method=\"sign\", p_value_by=\"exact\" (exact McNemar), "
    "p_value_by=\"shuffling\", same_within=.",
    "The paired t-test uses the changes within each subject. McNemar's test with continuity correction is R's "
    "default; Fagerland, Lydersen & Laake 2013 found the uncorrected asymptotic and mid-p tests better, and the "
    "exact test conservative.",
    ("mcnemar1947", "bowker1948", "fagerland2013", "wilcoxon1945"), "P3",
    "Fewer than 2 rows, the same column twice, or no change at all are refused; a Shapiro-Wilk note on the "
    "changes; one-sided McNemar and Bowker are refused.", "convention")
BASIS["table.compare_average_to"] = _b(
    "The one-sample t-test with Cohen's d.",
    "based_on=\"ranks\" (Wilcoxon signed-rank); test_method=\"z\" with standard_deviation=; same_within=.",
    "The one-sample t-test is the standard test of an average against a value (Student 1908).",
    ("student1908",), "P3", "A value that is not a finite number and fewer than 2 values are refused.", "convention")
BASIS["table.compare_counts_of"] = _b(
    "The chi-square test of independence, with Yates' continuity correction for 2 x 2 tables only (as R "
    "chisq.test()); Cramér's V, unadjusted (R effectsize::cramers_v(adjust = FALSE), said in the sentence; "
    "effectsize's own default corrects it for bias).",
    "test_method=\"fisher\", \"g\", \"barnard\", \"boschloo\", \"trend\"; p_value_by=\"shuffling\" or "
    "\"exact\"; show=\"cells\".",
    "simplydata matches R chisq.test() so that results agree with R. The evidence on small tables favours other "
    "choices: Campbell 2007 recommends the 'N - 1' chi-square without Yates' correction (and Fisher's test when an "
    "expected count is below 1), and Yates' correction is conservative (Haviland 1990). Cochran 1954's rule is no "
    "expected count below 1 and at most 20 % below 5; simplydata's note is stricter. The test is Pearson's (Pearson "
    "1900), with the degrees of freedom of Fisher 1922; V is Cramér's measure of the strength of the link (Cramér "
    "1946). Barnard's and Boschloo's tests, when you ask for them, take the for_each_group_in= groups as the two "
    "samples (R Exact::exact.test() fixes the row totals).",
    ("cochran1954", "campbell2007", "haviland1990", "pearson1900", "fisher1922", "cramer1946"), "P3",
    "A row or column of zeros is refused; when an expected count is below 5, a note suggests test_method=\"fisher\" or "
    "p_value_by=\"shuffling\" (never a silent switch).", "convention")
BASIS["sdata.compare_counts"] = _b(
    "The same test as table.compare_counts_of, from a table of counts.",
    "As table.compare_counts_of.",
    "As table.compare_counts_of.",
    ("cochran1954", "campbell2007"), "P3", "As table.compare_counts_of.", "convention")
BASIS["table.compare_counts_to"] = _b(
    "The chi-square goodness-of-fit test, against equal shares unless expected= gives them; Cohen's w.",
    "expected= the shares you expect.",
    "The goodness-of-fit chi-square (Pearson 1900) is the standard test of counts against expected shares. Cochran "
    "1954 asks that "
    "no expected count be below 1 and at most 20 % below 5; simplydata's note, at any expected count below 5, is "
    "stricter.",
    ("pearson1900", "cochran1954"), "P3",
    "Shares at or below 0 and totals other than 1 or 100 are refused; expected counts below 5 get a note "
    "(compare_percent_to for two values, or merge small groups).", "convention")
BASIS["table.compare_percent_to"] = _b(
    "The exact binomial test (as R binom.test()), with the exact (Clopper-Pearson) interval and Cohen's h.",
    "interval_by=\"wilson\" or \"agresti-coull\".",
    "The exact test is valid at any size. The exact interval is conservative; Agresti & Coull 1998 and Brown, Cai "
    "& DasGupta 2001 prefer Wilson's or Agresti-Coull's, which interval_by= gives.",
    ("clopper1934", "agresti1998", "brown2001"), "P3",
    "percent= must lie between 0 and 100; below 1 a note asks whether you meant a share.", "convention")
BASIS["table.add_adjusted_p_value_column"] = _b(
    "Holm's method (as R p.adjust(method = \"holm\")).",
    "test_method=\"bonferroni\", \"benjamini-hochberg\", \"benjamini-yekutieli\", \"hochberg\", \"hommel\"; "
    "\"storey\" (q-values) and \"local fdr\" (R qvalue).",
    "Holm's method controls the chance of any false alarm, like Bonferroni, but always finds at least as much (it is "
    "uniformly more powerful; Holm 1979; Aickin & Gensler 1996); it is R's default. Whether to adjust depends on the "
    "question: it is needed when several tests lead to one conclusion (Bender & Lange 2001). Benjamini-Hochberg "
    "controls the share of false alarms instead, for screening many tests (Benjamini & Hochberg 1995). "
    "Benjamini-Yekutieli keeps the false discovery rate under any dependence between the tests, at a cost in power "
    "(Benjamini & Yekutieli 2001). Hochberg's and Hommel's methods make Holm's promise with a little more power when "
    "the tests are independent or linked in the same direction (Hochberg 1988; Hommel 1988); Hommel's finds at least "
    "as much as Hochberg's (Hommel 1989).",
    ("holm1979", "aickin1996", "benjamini1995", "bender2001", "benjamini2001", "hochberg1988", "hommel1988",
     "hommel1989"), "P2",
    "p-values outside 0 to 1 are refused; empty p-values stay empty and are not counted.")
BASIS["table.compare_spreads_of"] = _b(
    "Levene's test centred on the median (the Brown-Forsythe form), as R car::leveneTest().",
    "test_method=\"bartlett\", \"fligner\"; for two groups \"ansari\", \"mood\", \"f\".",
    "In Conover, Johnson & Johnson's comparison of 56 tests, the median-centred Levene test was among the few that "
    "kept their error rate without a bell shape (Brown & Forsythe 1974; Conover et al. 1981); Bartlett's test "
    "does not.",
    ("brown1974", "conover1981"), "P2",
    "No spread in every group is refused; Bartlett gets a note when a group is not bell-shaped.")
BASIS["table.compare_shape_to"] = _b(
    "Against the normal distribution: the Shapiro-Wilk test (as R shapiro.test()). Against another named shape: "
    "the Anderson-Darling test with a parametric-bootstrap p-value (9999 samples, seed 1).",
    "test_method=\"lilliefors\", \"dagostino\", \"jarque-bera\"; a distribution object (Kolmogorov-Smirnov or "
    "Cramér-von Mises); samples= and with_seed= for the bootstrap p-value (refused by the other tests, whose "
    "p-value is not simulated).",
    "Shapiro-Wilk is among the most powerful normality tests against most alternatives (Shapiro & Wilk 1965; Yap & "
    "Sim 2011). With estimated parameters the Anderson-Darling table p-values do not hold (Stephens 1974), so the "
    "p-value comes from a parametric bootstrap (Stute, González Manteiga & Presedo Quindimil 1993). The other tests "
    "are those of Anderson & Darling 1954, Lilliefors 1967, D'Agostino & Pearson 1973 and Jarque & Bera 1987.",
    ("shapiro1965", "yap2011", "stephens1974", "stute1993", "anderson1954", "lilliefors1967", "dagostino1973",
     "jarque1987"), "P2",
    "Each test's smallest size is checked; Shapiro-Wilk above 5000 values is refused; with 30 or more values a "
    "note says the test flags even harmless differences.")
BASIS["table.compare_shapes_of"] = _b(
    "Two groups: the two-sample Kolmogorov-Smirnov test (exact below 10000 pairs, as R ks.test()). Three or "
    "more: the k-sample Anderson-Darling test with a permutation p-value (9999, seed 1).",
    "shuffles=, with_seed=.",
    "Kolmogorov-Smirnov is the standard test of two whole distributions and matches R ks.test() (Massey 1951). "
    "The k-sample Anderson-Darling test (Scholz & Stephens 1987) also works for two groups and is usually more "
    "powerful, especially in the tails; simplydata keeps Kolmogorov-Smirnov for two groups to match R.",
    ("massey1951", "scholz1987"), "P3", "Fewer than 99 shuffles are refused.", "convention")
BASIS["table.check_random_order"] = _b(
    "The runs test about the median, without continuity correction (as R randtests::runs.test()); values equal "
    "to the median are dropped and counted, with a note when several are tied there.",
    "sorted_by= for the order.",
    "The runs test asks whether values above and below the middle alternate as often as chance would make them "
    "(Wald & Wolfowitz 1940; Swed & Eisenhart 1943 for the one-sample form).",
    ("wald1940", "swed1943"), "P3", "Fewer than 3 values, or no values on one side of the median, are refused.",
    "convention")
BASIS["table.compare_matched_columns"] = _b(
    "Friedman's test with Kendall's W; for yes/no columns Cochran's Q; two columns go to compare_before_and_after.",
    "test_method=\"quade\" or \"page\"; compare_averages_of(matched_by=) for repeated-measures ANOVA on averages.",
    "Friedman's rank test compares several measurements on the same subjects without a bell shape (Friedman "
    "1937); Cochran's Q is its form for yes/no answers (Cochran 1950). For a comparison of averages in long "
    "format, compare_averages_of(matched_by=) gives repeated-measures ANOVA. Kendall's W (Kendall & Babington "
    "Smith 1939) is the effect size that goes with Friedman's test.",
    ("friedman1937", "cochran1950", "kendall1939"), "P3", "Text with more than 2 values and fewer than 2 rows are refused.",
    "convention")
BASIS["table.compare_correlations"] = _b(
    "Two groups: Fisher's z test with Zou's interval of the difference. Two correlations sharing a column in one "
    "sample: Steiger's z (R cocor).",
    "There is no other test here.",
    "Steiger 1980 gives the tests for correlations from the same sample; Zou 2007 gives intervals for the "
    "difference; cocor implements both (Diedenhofen & Musch 2015).",
    ("steiger1980", "zou2007", "diedenhofen2015"), "P2",
    "Exactly 2 groups, at least 4 rows per group, and pairs that share exactly one column; otherwise refused.")
BASIS["sdata.compare_averages"] = _b(
    "Welch's t-test (two groups) or Welch's ANOVA (three or more), from averages, standard deviations and counts.",
    "test_method=\"student\" or \"anova\".",
    "As table.compare_averages_of: Welch's tests stay valid when the spreads differ (Delacre et al. 2017, 2019).",
    ("welch1947", "delacre2017", "delacre2019"), "P2",
    "Counts must be whole numbers of at least 2 and standard deviations above 0.")

# ---- Risks and rates
BASIS["table.compare_risks"] = _b(
    "Against the first group in sorted order: the risk in each group with its exact interval, the risk "
    "difference with Newcombe's score interval, the risk ratio and odds ratio with Wald intervals on the log "
    "scale, and the chi-square p-value with Yates' correction (as R prop.test()); the number needed to treat.",
    "against=; p_value_by=\"exact\" (Fisher, with the conditional odds ratio); allowing_for= (Mantel-Haenszel); "
    "same_within=, not_lower=, not_higher=.",
    "Absolute risks and the risk difference are printed with the ratios, as reporting guidance asks (Lang & Altman "
    "2015). Newcombe's score interval for a difference of proportions does far better than the Wald interval "
    "(Newcombe 1998); the log-scale intervals of the ratios are the standard ones (Katz et al. 1978; Woolf 1955); "
    "the NNT interval follows Altman 1998. The Yates-corrected p-value matches R prop.test(); Campbell 2007 prefers "
    "the uncorrected 'N - 1' chi-square.",
    ("newcombe1998", "katz1978", "woolf1955", "altman1998", "lang2015", "campbell2007", "zhang1998", "davies1998"),
    "P2",
    "No 0.5 is added to empty cells (a note says so); when more than 10 % have the outcome, a note says the odds "
    "ratio is not a risk ratio (the 10 % rule of Zhang & Yu 1998; the gap grows with the baseline risk and the size "
    "of the effect, Davies et al. 1998); a group with no events gives an empty p-value, as prop.test().")
BASIS["table.compare_risks allowing_for="] = _b(
    "The Mantel-Haenszel odds ratio and risk ratio over the strata, the Mantel-Haenszel test with continuity "
    "correction (as R mantelhaen.test()), and the Breslow-Day test that the odds ratios agree (without Tarone's "
    "correction).",
    "Leave out allowing_for= for the crude comparison.",
    "Mantel-Haenszel pooling is the classic way to compare two groups within strata (Mantel & Haenszel 1959; "
    "Greenland & Robins 1985 for the risk ratio). The Breslow-Day test is from Breslow & Day 1980. Tarone 1985 "
    "showed that the Breslow-Day statistic needs a correction to follow the chi-square distribution; simplydata does "
    "not apply it yet. A large Breslow-Day p-value does not show that the odds ratios are the same, so each group's "
    "odds ratio is printed too (statsmodels Table2x2).",
    ("mantel1959", "greenland1985", "breslow1980", "tarone1985"), "P3",
    "Two groups and two-sided only; strata with one group are left out (with a note); fewer than 2 usable strata "
    "are refused; when Breslow-Day's p is below 0.05 a note asks for each stratum's odds ratio.", "convention")
BASIS["table.compare_risks same_within="] = _b(
    "Two one-sided tests of the risk difference against the margin, with the 90 % Wald interval (as R "
    "TOSTER::twoprop_test()); not_lower= or not_higher= give one-sided Wald tests.",
    "not_lower=, not_higher=.",
    "Equivalence is tested with two one-sided tests (Schuirmann 1987; Lakens 2017). The Wald interval matches "
    "TOSTER; it is too narrow for small samples or risks near 0 or 100 % (Newcombe 1998), where score intervals "
    "do better.",
    ("schuirmann1987", "lakens2017", "newcombe1998"), "P3",
    "Two groups only; a margin between 0 and 1 gets a note asking whether percentage points were meant.",
    "convention")
BASIS["sdata.compare_risks"] = _b(
    "The same measures as table.compare_risks, from counts, against the first group given (the order of names=); "
    "R epiR::epi.2by2() puts the first group given on top of the ratio instead, and R prop.test() takes the first "
    "group minus the second, which the note says, with the against= that gives R's way round.",
    "As table.compare_risks.",
    "As table.compare_risks.",
    ("newcombe1998", "katz1978", "altman1998"), "P2", "As table.compare_risks.")
BASIS["table.find_rate_of"] = _b(
    "Events per 1000 units of time, with the exact Poisson interval (as R poisson.test()).",
    "per= another unit; interval= another level.",
    "The exact (Garwood) interval is valid even with few events (Garwood 1936). Per 1000 is simplydata's "
    "starting value for the unit.",
    ("garwood1936",), "P3", "Events must be whole numbers of at least 0 and time at least 0.", "convention")
BASIS["table.compare_rates"] = _b(
    "The rate ratio against the first group in sorted order, with the exact conditional test and the exact "
    "interval of R poisson.test(); rates per 1000 (a starting value).",
    "against=, per=; same_within=, not_lower=, not_higher=.",
    "Conditioning on the total number of events gives an exact test of two Poisson rates (Przyborowski & Wilenski "
    "1940), R's poisson.test(); exact tests are conservative, and mid-p versions are an alternative (Fay 2010). The "
    "exact interval of one rate is Garwood 1936's.",
    ("przyborowski1940", "garwood1936", "fay2010b"), "P3",
    "Without R the interval is left out, with a note; no events in either group gives an empty result, with a "
    "note.", "convention")
BASIS["sdata.compare_rates"] = _b(
    "The same test as table.compare_rates, from counts and times, against the first group given (the order of "
    "names=); R poisson.test() puts the first group given on top of the ratio instead, which the note says, with "
    "the against= that gives R's way round.",
    "As table.compare_rates.", "As table.compare_rates (Przyborowski & Wilenski 1940).", ("przyborowski1940",),
    "P3", "As table.compare_rates.", "convention")

# ---- Diagnostic tests
BASIS["table.compare_to_truth"] = _b(
    "A 2 x 2 table: sensitivity, specificity and the predictive values with exact (Clopper-Pearson) intervals, "
    "likelihood ratios (R epiR), and the same results in natural frequencies ('of 1000 people'). A score column "
    "goes to an ROC curve (AUC with DeLong's interval, the best cut-off by Youden's index).",
    "cut_off=, positive_when=\"lower\", prevalence=.",
    "STARD asks for these measures with their intervals (Bossuyt et al. 2015); natural frequencies make them easier "
    "to read (Gigerenzer & Hoffrage 1995). The exact interval matches epiR; method comparisons prefer Wilson's "
    "interval for single proportions (Brown, Cai & DasGupta 2001). A cut-off chosen on the same data makes the test "
    "look better than it is (Ewald 2006; Leeflang et al. 2008).",
    ("bossuyt2015", "gigerenzer1995", "clopper1934", "brown2001", "delong1988", "youden1950", "ewald2006",
     "leeflang2008"), "P1",
    "A truth column with no positives or no negatives is refused; a cut-off chosen on these data gets a note that "
    "it will look worse on new data; an AUC below 0.5 suggests positive_when=.")
BASIS['table.compare_to_truth show="how true the chances are"'] = _b(
    "For a column of chances made elsewhere: the Brier score and the Brier score of always predicting the share of "
    "yes (R DescTools::BrierScore(), the same route check_model_of uses), the calibration intercept (statsmodels GLM "
    "Binomial with offset logit(chance) and a constant, as R glm(y ~ 1 + offset(qlogis(p)), family = binomial)) and "
    "the calibration slope (statsmodels GLM Binomial of the truth on logit(chance), as R glm(y ~ qlogis(p))), with "
    "Wald intervals, as R confint.default().",
    "Leave out show= for the ROC analysis of the column as a score; check_model_of(outcome=\"yes or no\") for "
    "simplydata's own model.",
    "The Brier score (Brier 1950) measures how far the chances are from what happened; the calibration slope and "
    "intercept (Cox 1958) say whether the chances are too extreme and too high or low overall, which Van Calster et "
    "al. 2019 count among the checks every prediction model needs. The intercept is calibration in the large (the "
    "offset model); R rms::val.prob()'s \"Intercept\" is the intercept of the slope model, another number. Vergouwe et "
    "al. 2005 suggest at least 100 rows with and 100 without the outcome when a model is checked on new data, so the "
    "check can find chances that are clearly off; with fewer, every number of the check is unsteady, the Brier score "
    "too.",
    ("brier1950", "cox1958", "vancalster2019", "vergouwe2005"), "P2",
    "Chances must lie from 0 to 1 (a percent column stops with \"Did you mean\" and add_column(divide_by=100)); "
    "rows with chances of exactly 0 or 1 are left out of the slope and intercept, with a note; a fit with no reliable answer (separation) "
    "says the intercept and slope cannot be worked out; fewer than 100 rows with or without the outcome get a note; "
    "without R, the Brier score is worked out with DescTools' formula and the printout says so.", "published")
BASIS['table.compare_to_truth with_picture='] = _b(
    "with_picture=True (with show=\"how true the chances are\") gives back the calibration picture: the share of yes in "
    "the tenths of the chances (pandas qcut) against their average chance, with the diagonal, as check_model_of draws "
    "it.",
    "Leave out with_picture= for the table of measures.",
    "Van Calster et al. 2019 advise a calibration picture beside the numbers; tenths are the usual groups, as R "
    "performance::performance_hosmer() cuts them.",
    ("vancalster2019",), "P5", "Needs show=\"how true the chances are\".", "convention")
BASIS["sdata.compare_to_truth"] = _b(
    "The same measures as table.compare_to_truth, from counts; from sensitivity, specificity and prevalence "
    "alone, the arithmetic only, without intervals.",
    "As table.compare_to_truth.",
    "As table.compare_to_truth. The likelihood ratios say how much a result changes the odds of the condition (Deeks "
    "& Altman 2004), and the diagnostic odds ratio sums a test up in one number (Glas et al. 2003); the predictive "
    "values depend on the prevalence, which prevalence= changes (Altman & Bland 1994).",
    ("bossuyt2015", "gigerenzer1995", "deeks2004", "glas2003", "altman1994"), "P1",
    "Prevalence must lie between 0 and 100; the counts are given by name, and four numbers without names are "
    "refused with both readings (R epiR::epi.tests() reads them as true positives, false positives, false "
    "negatives, true negatives; simplydata's options are found, missed, false_alarms, correct_negatives).")
BASIS["table.compare_accuracy"] = _b(
    "DeLong's test of two AUCs on the same people (pROC::roc.test(method = \"delong\", paired = TRUE)).",
    "There is no other test here.",
    "DeLong's method compares correlated ROC curves without assuming a shape (DeLong, DeLong & Clarke-Pearson "
    "1988).",
    ("delong1988",), "P2", "Exactly two number columns.")
BASIS["draw_trade_off_curve"] = _b(
    "Higher scores count as positive; the AUC with DeLong's 95 % interval in the legend; the best cut-off by "
    "Youden's index marked with a dot.",
    "positive_when=\"lower\"; several scores, or colour= groups.",
    "DeLong's interval needs no assumption about the score's distribution (DeLong et al. 1988). Youden's index is "
    "the usual summary of a cut-off (Youden 1950), though other criteria choose other points (Perkins & "
    "Schisterman 2006), and a cut-off chosen on the same data is optimistic (Leeflang et al. 2008). The direction "
    "is fixed, not pROC's 'auto', which can hide a test that works the wrong way round.",
    ("delong1988", "youden1950", "perkins2006", "leeflang2008"), "P2", "Needs R pROC; the score must hold numbers.")

# ---- Agreement and reliability
BASIS["table.find_agreement_between"] = _b(
    "Number columns: the ICC for single raters, absolute agreement, two-way random (ICC(A,1), Shrout and "
    "Fleiss' ICC(2,1)), from R psych::ICC(). Categories: Cohen's kappa for two raters, Fleiss' kappa (a "
    "generalisation of Scott's pi) for more.",
    "raters=, checking_for=, of= for the other ICC forms; test_method=\"kappa\", \"krippendorff\", \"lin\"; "
    "near_misses=\"linear\" or \"quadratic\" (weighted kappa).",
    "The ICC form must be chosen and reported; ICC(A,1) is the form Koo & Li's flowchart leads to when the raters "
    "are a sample of possible raters and single ratings will be used (Shrout & Fleiss 1979; McGraw & Wong 1996). "
    "Kappa is printed with the raw agreement, because it can be low when agreement is high (Feinstein & Cicchetti "
    "1990). The ICC intervals follow McGraw & Wong (psych::ICC; the interval of irr 0.85 icc() for ICC(A,k) is a "
    "little different), and Krippendorff's alpha comes from R icr, which gives Krippendorff's published examples "
    "(Hayes & Krippendorff 2007; with 3 or more raters and no empty cell, irr 0.85 kripp.alpha() gives another "
    "number, 0.617 against 0.622 in our check). Krippendorff's alpha uses every value that can be paired, also in "
    "rows with an empty cell, as icr does; the other measures use complete rows.",
    ("koo2016", "shrout1979", "mcgraw1996", "cohen1960", "cohen1968", "fleiss1971", "hayes2007", "feinstein1990"),
    "P1",
    "The ICC words (poor to excellent) use both ends of the interval (Koo & Li 2016); fewer than 2 complete rows "
    "are refused.")
BASIS["table.find_limits_of_agreement"] = _b(
    "Bland-Altman limits: the average difference plus and minus 1.96 standard deviations (n - 1), with "
    "intervals for the average and both limits; Lin's concordance as well.",
    "interval= another level.",
    "Bland & Altman's limits answer 'do the two methods agree?', which a correlation does not (Bland & Altman "
    "1986); the intervals of the limits are their approximate ones (Bland & Altman 1999), which are a little too "
    "narrow in small samples, where exact intervals exist (Carkeet 2015).",
    ("bland1986", "bland1999", "carkeet2015", "lin1989"), "P1", "Needs R; both columns must hold numbers.")
BASIS["draw_difference_dots"] = _b(
    "The Bland-Altman picture: differences against averages, with the limits (n - 1 standard deviation) and their "
    "95 % intervals shaded.",
    "There is no option for the limits.",
    "As table.find_limits_of_agreement (Bland & Altman 1999). statsmodels' own limits divide by n, so they come "
    "from R. Across goes the average of the two readings, not one of them, which would make a false slope appear "
    "(Bland & Altman 1995).",
    ("bland1986", "bland1995", "bland1999"), "P1", "Needs R; two different number columns.")
BASIS["table.find_reliability_of"] = _b(
    "Cronbach's alpha (raw), with Feldt's interval and alpha with each item left out (R psych).",
    "interval= another level.",
    "Alpha with an interval is the usual report (Cronbach 1951); the interval is Feldt's (Feldt 1965; Feldt, "
    "Woodruff & Salih 1987, as psych::alpha.ci()); the printout says that alpha rises "
    "with more items and does not show that the items measure one thing (Sijtsma 2009). Methodologists prefer "
    "omega, which does not assume that every item is tied equally strongly to the trait (McNeish 2018); simplydata does not yet offer it.",
    ("cronbach1951", "feldt1965", "feldt1987", "sijtsma2009", "mcneish2018"), "P3",
    "Columns must hold numbers; a note names an item whose removal raises alpha.", "convention")

# ---- Fitting
BASIS["table.fit_line"] = _b(
    "Least squares (SciPy linregress for the printed line; one result row per term, the intercept and the slope, "
    "from statsmodels as fit_curve(of_degree=1)); the 95 % intervals from the t distribution with n - 2 "
    "degrees of freedom, as R confint(lm(...)).",
    "test_method=\"theil-sen\", \"siegel\", \"standardised major axis\", \"major axis\", \"deming\", "
    "\"passing-bablok\"; with_bends=; changes_at=.",
    "Least squares predicts y from x. When both columns carry error and the question is how they change together, "
    "another line answers it (Warton et al. 2006), which test_method= offers. The same line and R squared can come "
    "from very different patterns of dots (Anscombe 1973), so draw the dots too.",
    ("warton2006", "anscombe1973"), "P3", "Fewer than 3 rows and a constant x are refused; notes on the shape of the residuals.",
    "convention")
BASIS["table.fit_line test_method=\"theil-sen\""] = _b(
    "Sen's slope (the median of all pairwise slopes) with its 95 % interval; the intercept is median(y) - slope x "
    "median(x) (SciPy's default).",
    'test_method="siegel" (repeated medians; Siegel 1982).',
    "The Theil-Sen slope resists outliers (Sen 1968); R mblm takes the median of y - slope x x instead, which the "
    "help says.",
    ("sen1968", "siegel1982"), "P3", "", "convention")
BASIS["table.fit_line test_method=\"standardised major axis\""] = _b(
    "The standardised major axis with smatr's own 95 % intervals (R smatr::sma()).",
    "test_method=\"major axis\".",
    "When neither column is the 'cause', as in allometry, the standardised major axis describes how two measures "
    "change together (Warton et al. 2006, 2012).",
    ("warton2006", "warton2012smatr"), "P2", "A note when the slope's sign is not pinned down (p of 0.05 or more).")
BASIS["table.fit_line test_method=\"deming\", y_error_over_x_error="] = _b(
    "Deming regression with the ratio of error variances you give (1 when not given), with mcr's analytical "
    "intervals.",
    "y_error_over_x_error=.",
    "Deming regression allows for error in both methods of a method comparison (Linnet 1993). The ratio should "
    "come from replicate measurements; 1 when it is not given is simplydata's starting value. The analytical "
    "intervals repeat exactly, where mcr's default bootstrap changes from run to run.",
    ("linnet1993",), "P2", "", "starting value")
BASIS["table.fit_line test_method=\"passing-bablok\""] = _b(
    "Passing and Bablok's rank-based line with its own intervals (mcr's \"analytical\").",
    "test_method=\"deming\".",
    "Passing & Bablok 1983 designed the method for comparing two laboratory methods; it resists outliers and "
    "assumes no distribution.",
    ("passing1983",), "P2", "Fewer than 10 pairs and negative values are refused; below 30 pairs a note.")
BASIS["table.fit_line with_bends="] = _b(
    "A continuous broken line (segmented's model, seed 1), with Davies' test of 'no bend at all'.",
    "with_bends= 1 to 3.",
    "The bend's own p-value is not valid because the data chose where the bend is; Davies' test allows for that "
    "(Davies 1987; Muggeo 2003).",
    ("davies1987", "muggeo2003"), "P2", "Needs 5 rows per piece; when no bend is found the straight line is kept, "
    "with a note.")
BASIS["table.fit_line changes_at="] = _b(
    "Segmented regression of an interrupted time series: a change of level and of slope at the point given, rows "
    "at the point counting as after; the lag-1 autocorrelation of the residuals is printed.",
    "changes_at= the point.",
    "Lopez Bernal, Cummins & Gasparrini 2017 model both changes and ask that autocorrelation be checked and, when "
    "it is large, allowed for (for example with HAC standard errors); simplydata prints it but does not adjust.",
    ("bernal2017",), "P2", "At least 3 rows on each side of the point.")
BASIS["table.fit_curve"] = _b(
    "A polynomial of degree 2 by least squares (raw powers, as R lm(y ~ poly(x, 2, raw = TRUE))), fitted on x "
    "mapped onto [-1, 1] and turned back into the raw powers by statsmodels t_test(), so the standard errors keep "
    "their digits when the powers are nearly in proportion (NIST Filip).",
    "of_degree= 1 to 10; of_kind= a named curve; fit_formula() for any formula.",
    "Degree 2 is a starting value, not a published rule; from degree 4 a note says the curve wiggles and points "
    "to smoothing or a formula. The fit is checked on the polynomial problems of the NIST linear StRD.",
    ("nist_strd_lls",), "P5", "Degrees outside 1 to 10 and too few distinct x are refused.", "starting value")
BASIS["table.fit_curve of_kind=\"logistic growth\""] = _b(
    "Start values from R's self-starting model (stats::getInitial()), or a search of the whole range without R; "
    "then least squares.",
    "of_kind= another named curve.",
    "Self-starting models find start values from the data, so the fit does not depend on a guess (Pinheiro & "
    "Bates 2000; Bates & Watts 1988); the least-squares answer is the same either way.",
    ("pinheiro2000", "bates1988"), "P3", "Refused with a hint when the fit does not settle.", "convention")
BASIS["table.fit_formula"] = _b(
    "Nonlinear least squares by trust region reflective (SciPy least_squares method \"trf\"), start values 1 (or "
    "the middle of between=), Wald t intervals as summary(nls); AIC as R logLik.nls.",
    "test_method=\"levenberg-marquardt\" (as minpack.lm::nlsLM(); R nls() uses Gauss-Newton and gives the same "
    "estimates when both converge) or \"dogbox\"; search=\"whole range\" (differential evolution first); start=, "
    "between=.",
    "Least squares is what R nls() fits. " + _TRUST_REGION_NIST + " The Wald intervals rest on a straight-line "
    "approximation; Bates & Watts 1988 show they can be poor for strongly curved models and prefer "
    "profile-likelihood intervals (R confint()), which simplydata does not yet offer.",
    ("nist_strd", "bates1988"), "P2",
    "Levenberg-Marquardt with limits, impossible start values and a search that does not settle are refused; values "
    "the data do "
    "not pin down get infinite standard errors, a note and converged \"no\" (R nls() stops there); with R squared "
    "near 0 as well, the note says the search may have stopped in a flat region and suggests other start values or "
    "search=\"whole range\"; R squared below 0.01 alone gets the same hint; a value at its limit gets a note.",
    "published")
BASIS["table.fit_dose_response"] = _b(
    "The 4-parameter log-logistic curve (drc's LL.4), with the ED50 and its delta-method interval.",
    "of_kind=\"3 parameter log-logistic\", \"5 parameter log-logistic\", \"weibull\"; doses_for_effect=.",
    "LL.4 is drc's usual model (Ritz et al. 2015); the OECD guidance lists log-logistic curves among several "
    "models for ecotoxicity data (OECD 2006), so of_kind= offers the others. The ED50 should come from the fitted "
    "curve with its interval, not from the raw averages (Ritz et al. 2015); drc gives no interval unless asked, so "
    "simplydata always asks.",
    ("ritz2015", "oecd2006"), "P3",
    "Negative doses and too few distinct doses are refused; an ED outside the doses tested gets a note.",
    "convention")
BASIS["fit_dose_response"] = _b(
    "The 4-parameter log-logistic curve (drc's LL.4), as table.fit_dose_response, drawn over 300 doses evenly "
    "spaced on a log scale, with the ED50 and its interval in the legend.",
    "of_kind= as table.fit_dose_response.",
    "As table.fit_dose_response (Ritz et al. 2015; OECD 2006).",
    ("ritz2015", "oecd2006"), "P3", "As table.fit_dose_response; needs R drc.", "convention")
BASIS["table.find_best_power_of"] = _b(
    "The Box-Cox power with its 95 % profile-likelihood interval, and the simple power (1, 0.5, 0, -1 ...) inside "
    "the interval nearest to it.",
    "test_method=\"yeo-johnson\" (also for values at or below 0); using= (R car::powerTransform).",
    "Box & Cox 1964 chose the power by likelihood; the interval shows which simple powers fit as well. For counts "
    "and shares a matching model is better than a transformation (O'Hara & Kotze 2010), which a note says.",
    ("box1964", "ohara2010"), "P2", "Fewer than 10 values are refused; Box-Cox refuses values at or below 0.")

# ---- Finding and solving
BASIS["sdata.find_where_smallest"] = _b(
    "One unknown with between=: Brent's method (as R optimize()) after a scan of 200 points. Several unknowns: "
    "Nelder-Mead (R optim()'s default), or L-BFGS-B within limits; linear problems: the HiGHS solver.",
    "test_method=; search=\"whole range\" (differential evolution); rules=; whole_numbers=True.",
    "Nelder-Mead and Brent's method are R's defaults (Nelder & Mead 1965). The 200-point scan, L-BFGS-B for limits "
    "and HiGHS for linear problems are simplydata's choices. Nelder-Mead can stop at a point that is not a "
    "minimum (McKinnon 1998), which is why the scan and search=\"whole range\" exist.",
    ("nelder1965", "mckinnon1998"), "P3",
    "A missing start or range is refused; notes when the search did not settle or the best point is at an edge.",
    "convention")
BASIS["sdata.find_where_biggest"] = _b(
    "The same methods as find_where_smallest, on the negative of the formula.",
    "As find_where_smallest.", "As find_where_smallest.", ("nelder1965",), "P3", "As find_where_smallest.",
    "convention")
BASIS["sdata.solve"] = _b(
    "One unknown in a range: every sign change in a scan of 1000 steps, each solved by Brent's method (as "
    "rootSolve::uniroot.all(), whose own default is 100 steps); a polynomial: all its roots (as polyroot()); "
    "equations together: exact linear algebra (as solve()), or Powell's hybrid method (MINPACK hybrd, SciPy root()'s "
    "default; R nleqslv's default is Broyden with a double-dogleg step).",
    "test_method=\"bisection\", \"ridder\", \"toms748\", \"levenberg-marquardt\", \"broyden\"; start=.",
    "Brent's method and Powell's hybrid method are the standard solvers of SciPy and MINPACK. The 1000-step scan is "
    "simplydata's own starting value; the printout says that roots that only touch zero can be missed by a sign "
    "scan.",
    (), "P5", "A different number of unknowns and equations, and singular linear systems, are refused.",
    "starting value")

# ---- Values between points
BASIS["table.find_values_at"] = _b(
    "Straight lines between the points (as R approx()); repeated places averaged; places outside the data left "
    "empty.",
    "joined_by=\"smooth curve\", \"curve without overshoot\", \"steps\", \"nearest\" and more; smoothness=; "
    "outside=\"extend\".",
    "Straight lines invent the least; the other ways are one option away. These are R approx()'s defaults "
    "(ties = mean, rule = 1).",
    (), "P3", "Too few points, and collinear points on a map, are refused; extension gets a note.", "convention")
BASIS["table.make_map_of"] = _b(
    "50 steps in each direction, joined as find_values_at (triangles for scattered points, bilinear on a full grid), "
    "places outside the points left empty.",
    "steps=, joined_by=, smoothness=.",
    "The same rules as find_values_at; 50 steps is a starting value for a smooth-looking map.",
    (), "P5", "At most 1 000 000 places.", "starting value")

# ---- Distributions
BASIS["table.fit_distribution_to"] = _b(
    "The normal distribution, fitted by maximum likelihood (as R MASS::fitdistr() or fitdistrplus).",
    "distribution= any name; fixed= to hold values; \"kernel density\".",
    "Maximum likelihood is the standard estimator (Venables & Ripley 2002; Delignette-Muller & Dutang 2015). The "
    "normal's standard deviation by maximum likelihood divides by n, which a note says.",
    ("venables2002", "delignette2015"), "P3",
    "Data outside the distribution's range, no spread, and a negative binomial with variance not above the mean "
    "are refused; a note when the search did not settle.", "convention")
BASIS["nums.fit_distribution"] = _b(
    "The same fit as table.fit_distribution_to.", "As table.fit_distribution_to.", "As table.fit_distribution_to.",
    ("venables2002", "delignette2015"), "P3", "As table.fit_distribution_to.", "convention")
BASIS["table.compare_distributions_for"] = _b(
    "Normal, lognormal, gamma and Weibull, ranked by AIC, with the goodness-of-fit statistics of "
    "fitdistrplus::gofstat (no p-values).",
    "distributions= your own list.",
    "AIC compares models fitted to the same data (Akaike 1974; Burnham & Anderson 2002); a note says a difference "
    "below 2 is too small to choose.",
    ("akaike1974", "burnham2002", "delignette2015"), "P2",
    "Count and continuous families are not mixed; a family that fails is left out, with a note.")
BASIS["dist.find_chance_that_value"] = _b(
    "The chance above a value is the survival function (SciPy sf()), not 1 - cdf().",
    "is_below=, is_between=.",
    "1 - cdf() loses all its digits far out in the tail; sf() keeps them. This is numerical care, not a "
    "statistical choice.",
    (), "P3", "", "convention")

# ---- Models
BASIS["table.explain"] = _b(
    "A linear model by least squares (as R lm()), with t-based 95 % intervals, R squared and the F test. Group "
    "columns are compared with their first level in sorted order. The outcome family is never switched by itself. "
    "The estimates come from statsmodels' QR fit; their standard errors come from the QR factor as R's summary.lm() "
    "takes them, with chol2inv() (R's own method), because statsmodels' inv(R'R) loses digits on nearly collinear "
    "columns (NIST Longley).",
    "outcome= (yes or no, counts, positive numbers, ordered groups, shares ...), grouped_by=, effects=, "
    "robust_errors=, table_of_tests=, interval_by=, p_value_by= and the other options below.",
    "simplydata follows R's lm() so that every number matches what reviewers can check. It never chooses a model "
    "family from the data, because that choice belongs to the question asked; instead the printout checks the "
    "model and points to a better family. With an interaction, the effect of a column inside it holds only where "
    "the other columns of the interaction are at their first group or 0 (Brambor, Clark & Golder 2006), and the "
    "printout says so.",
    ("obrien2007", "austin2015", "brambor2006"), "P4",
    "Notes: residuals not bell-shaped; fewer than 10 rows per effect (a starting value: Austin & Steyerberg 2015 "
    "found about 2 per column enough for linear models); a variance inflation factor above 5 (a rule of thumb whose "
    "limits O'Brien 2007 discusses); a 0/1 outcome suggests outcome=\"yes or no\". Refused: no more rows than "
    "values to estimate, columns that say the same thing, a group column with one level.", "convention")
# the statistics book, chapter 8: multiple regression, ANOVA tables and multiple imputation (each DOI looked up in
# Crossref on 2026-12-15)
REFERENCES.update({
    "brambor2006": _ref("Brambor et al. 2006", "Brambor T, Clark WR, Golder M (2006). Understanding Interaction "
                        "Models: Improving Empirical Analyses. Political Analysis 14(1):63-82.",
                        doi="10.1093/pan/mpi014"),
    "yates1934unequal": _ref("Yates 1934b", "Yates F (1934). The Analysis of Multiple Classifications with Unequal "
                             "Numbers in the Different Classes. Journal of the American Statistical Association "
                             "29(185):51-66.", doi="10.1080/01621459.1934.10502686"),
    "meeker2017": _ref("Meeker et al. 2017", "Meeker WQ, Hahn GJ, Escobar LA (2017). Statistical Intervals: A Guide "
                       "for Practitioners and Researchers (2nd ed.). Wiley.", doi="10.1002/9781118594841"),
    "aitken1936": _ref("Aitken 1936", "Aitken AC (1936). On Least Squares and Linear Combination of Observations. "
                       "Proceedings of the Royal Society of Edinburgh 55:42-48.", doi="10.1017/S0370164600014346"),
    "cameron2015": _ref("Cameron & Miller 2015", "Cameron AC, Miller DL (2015). A Practitioner's Guide to "
                        "Cluster-Robust Inference. Journal of Human Resources 50(2):317-372.",
                        doi="10.3368/jhr.50.2.317"),
    "hastie1986": _ref("Hastie & Tibshirani 1986", "Hastie T, Tibshirani R (1986). Generalized Additive Models. "
                       "Statistical Science 1(3):297-310.", doi="10.1214/ss/1177013604"),
    "rubin1976": _ref("Rubin 1976", "Rubin DB (1976). Inference and missing data. Biometrika 63(3):581-592.",
                      doi="10.1093/biomet/63.3.581"),
    "sterne2009": _ref("Sterne et al. 2009", "Sterne JAC, White IR, Carlin JB, Spratt M, Royston P, Kenward MG, "
                       "Wood AM, Carpenter JR (2009). Multiple imputation for missing data in epidemiological and "
                       "clinical research: potential and pitfalls. BMJ 338:b2393.", doi="10.1136/bmj.b2393"),
})
BASIS["table.explain using="] = _b(
    "Every column in using= enters one least-squares model (multiple regression, as R lm(y ~ a + b + c)); each "
    "effect holds the other columns fixed; a group column is compared with its first group in sorted order "
    "(treatment contrasts, R's default).",
    "\"a * b\" in using= adds the interaction; table_of_tests= tests each column as a whole.",
    "Holding the other columns fixed is how a regression allows for measured confounders; the columns are chosen "
    "from the question, not from the data (Harrell 2015).",
    ("harrell2015",), "P4", "Columns that say the same thing are refused.", "convention")
BASIS["table.explain outcome=\"yes or no\""] = _b(
    "Logistic regression (as R glm(family = binomial)): odds ratios with Wald 95 % intervals (as R "
    "confint.default()) and z-tests, the model as a whole by a likelihood-ratio test; 'yes' chosen from the usual "
    "pairs (yes/no, true/false, 1/0), else the second value in sorted order, and printed.",
    "interval_by=\"profile\"; p_value_by=\"likelihood ratio\"; show=\"risk ratios\"; link=\"probit\" or "
    "\"cloglog\".",
    "Wald intervals and z-tests are what R's summary() and confint.default() give. Profile-likelihood intervals "
    "and likelihood-ratio tests are more accurate with few rows or large effects (Venzon & Moolgavkar 1988; Hosmer, "
    "Lemeshow & Sturdivant 2013), and R's confint() of a glm gives profile intervals; both are one option away. With "
    "few events per column the model is unreliable (Peduzzi et al. 1996; Vittinghoff & McCulloch 2007), and with "
    "separation the estimates do not exist (Albert & Anderson 1984): both are checked. Firth's penalised "
    "likelihood, which gives finite estimates under separation (Heinze & Schemper 2002), is not in simplydata yet.",
    ("venzon1988", "hosmer2013", "peduzzi1996", "vittinghoff2007", "albert1984", "zhang1998", "mcfadden1974",
     "nagelkerke1991", "tjur2009", "heinze2002"), "P3",
    "Notes: fewer than 10 events per effect; separation (R's 'fitted probabilities numerically 0 or 1'), with "
    "the advice to use fewer columns or merge groups; more than 10 % with the outcome, where an odds ratio is not a "
    "risk ratio (Zhang & Yu 1998). The fit is summarised by McFadden's, Nagelkerke's and Tjur's R squared "
    "(McFadden 1974; Nagelkerke 1991; Tjur 2009).", "convention")
BASIS["table.explain outcome=\"counts\""] = _b(
    "Poisson regression with a log link (as R glm(family = poisson)): rate ratios with Wald intervals (as R "
    "confint.default()); time= adds the log of the time as an offset.",
    "outcome=\"counts that vary a lot\" (negative binomial), \"counts (overdispersed)\" (quasi-Poisson), "
    "\"counts with many zeros\"; link=; interval_by=\"profile\".",
    "Counts are best modelled as counts, not log-transformed (O'Hara & Kotze 2010); overdispersion must be checked "
    "before trusting the intervals (Zuur, Ieno & Elphick 2010). When the counts vary more, quasi-Poisson and "
    "negative binomial models give big and small counts different weights, so their effects can differ (Ver Hoef & "
    "Boveng 2007). Profile intervals are more accurate than Wald intervals with few rows (Venzon & Moolgavkar 1988) "
    "and are one option away.",
    ("ohara2010", "zuur2010", "verhoef2007", "venzon1988"), "P4",
    "Non-whole or negative counts are refused; when the residual deviance is more than 1.5 times its degrees of "
    "freedom (a starting value; the Pearson statistic is the more usual measure), a note says the intervals are too "
    "narrow and names the other families (never a silent switch). With fewer than 10 events (the counts added up) "
    "per effect a note says the results are unstable: a Poisson model's information grows with the counts, not "
    "with the rows, so 24 cells holding thousands of deaths get no note (a starting value, as the rule of 10 events "
    "per effect for yes or no).")
BASIS["table.explain outcome=\"counts that vary a lot\""] = _b(
    "Negative binomial regression (NB2, as R MASS::glm.nb()), theta by maximum likelihood.",
    "outcome=\"counts (overdispersed)\" for quasi-Poisson.",
    "Negative binomial and quasi-Poisson weight the counts differently; Ver Hoef & Boveng 2007 show how to choose. "
    "glm.nb is the reference implementation (Venables & Ripley 2002).",
    ("verhoef2007", "venables2002"), "P3",
    "When theta grows without limit (no extra spread), the fit is refused and outcome=\"counts\" suggested.",
    "convention")
BASIS["table.explain outcome=\"counts (overdispersed)\""] = _b(
    "Quasi-Poisson with the Pearson dispersion, t-tests (as R summary(glm(family = quasipoisson))) and Wald "
    "intervals.",
    "outcome=\"counts that vary a lot\".",
    "The quasi-likelihood dispersion is estimated from Pearson's statistic (Wedderburn 1974; McCullagh & Nelder "
    "1989), as R does. The negative binomial is the other usual choice; it gives small counts more weight than "
    "quasi-Poisson does (Ver Hoef & Boveng 2007).",
    ("wedderburn1974", "mccullagh1989", "verhoef2007"), "P3", "There is no AIC (no likelihood), which is said.",
    "convention")
BASIS["table.explain outcome=\"positive numbers\""] = _b(
    "Gamma regression with a log link (as R glm(family = Gamma(link = \"log\"))), Pearson dispersion, t-tests.",
    "link=\"inverse\" (R's own default for Gamma) or \"identity\".",
    "The log link gives ratios, which are easier to read, and keeps predictions positive (McCullagh & Nelder "
    "1989); choosing it over R's inverse link is simplydata's own choice.",
    ("mccullagh1989",), "P5", "Values at or below 0 are refused.", "starting value")
BASIS["table.explain outcome=\"yes or no (overdispersed)\""] = _b(
    "Quasi-binomial, as R glm(family = quasibinomial): the shares, with the tries as weights and the Pearson "
    "dispersion.",
    "outcome=\"yes or no\" with out_of=.",
    "Wedderburn's quasi-likelihood with the Pearson dispersion is R's quasibinomial (McCullagh & Nelder 1989); a "
    "two-column outcome in statsmodels would give another dispersion.",
    ("wedderburn1974", "mccullagh1989"), "P3", "", "convention")
BASIS["table.explain outcome=\"ordered groups\""] = _b(
    "The proportional-odds model with a logit link (as R MASS::polr()).",
    "outcome=\"groups\" for groups with no order.",
    "McCullagh's proportional-odds model is the standard model for ordered categories (McCullagh 1980).",
    ("mccullagh1980",), "P3", "Fewer than 3 groups are refused; text needs in_order=.", "convention")
BASIS["table.explain outcome=\"groups\""] = _b(
    "Multinomial logistic regression, each group against the first in sorted order (as R nnet::multinom()).",
    "in_order= to choose the first group.",
    "The baseline-category logit model is the usual model for unordered outcomes; R's first level is the baseline.",
    (), "P3", "", "convention")
BASIS["table.explain outcome=\"shares\""] = _b(
    "Beta regression with a logit link and one precision (R betareg).",
    "There is no other family for shares here.",
    "Beta regression models shares between 0 and 1 directly (Ferrari & Cribari-Neto 2004), with a precision "
    "for how tightly they gather (Smithson & Verkuilen 2006); R betareg is described by Cribari-Neto & Zeileis "
    "(2010). Shares of exactly 0 or 1 need the extended-support form of betareg 3.2 and later (Kosmidis & Zeileis "
    "2026), which simplydata does not use yet.",
    ("ferrari2004", "smithson2006", "cribari2010", "kosmidis2026"), "P2", "Values outside (0, 1) are refused, with a hint to divide percents by 100.")
BASIS["table.explain outcome=\"counts with many zeros that vary a lot\""] = _b(
    "Zero-inflated negative binomial with a logistic zero part and the same columns in both parts "
    "(pscl::zeroinfl(dist = \"negbin\")'s defaults).",
    "zero_part_using= other columns for the zero part; outcome=\"counts with many zeros\" (Poisson).",
    "Lambert 1992 introduced zero-inflated models; pscl is their R reference (Zeileis, Kleiber & Jackman 2008).",
    ("lambert1992", "zeileis2008"), "P3", "Counts with no zeros are refused (use the plain count outcomes).",
    "convention")
BASIS["table.explain outcome=\"counts in two steps\""] = _b(
    "A hurdle model: a logistic part for zero or not, and a Poisson part cut off at 1 for the counts above 0 "
    "(pscl::hurdle()).",
    "outcome=\"counts in two steps that vary a lot\" (negative binomial counts); zero_part_using=.",
    "Mullahy 1986's two-part model; pscl's binomial zero part is the textbook form (Zeileis et al. 2008), where "
    "statsmodels' default zero part is Poisson.",
    ("mullahy1986", "zeileis2008"), "P3", "All zeros or no zeros are refused.", "convention")
BASIS["table.explain zero_part_using="] = _b(
    "The zero part gets its own columns (pscl's y ~ x | z); without the option both parts use the columns of "
    "using=.",
    "Leave it out for the same columns in both parts.",
    "Both forms are pscl's (Zeileis, Kleiber & Jackman 2008).",
    ("zeileis2008",), "P3", "", "convention")
BASIS["table.explain weights="] = _b(
    "Precision weights, as R lm(weights =) (statsmodels WLS, or GLM var_weights); rows with weight 0 are left out, "
    "as R does.",
    "There is no frequency-weight option.",
    "Precision weights are what R's weights= means; frequency weights would change the degrees of freedom. The "
    "printout says which kind was used. Weighted least squares is the case of Aitken 1936's generalised least "
    "squares in which the rows are independent but differ in spread.",
    ("aitken1936",), "P3", "Negative weights and text columns are refused.", "convention")
BASIS["table.explain matched_by="] = _b(
    "Conditional logistic regression with the exact conditional likelihood (as R survival::clogit(), method = "
    "\"exact\"), fitted by Newton's method to the end.",
    "There is no other method here.",
    "Matched sets must be compared within themselves; the exact conditional likelihood is clogit's default (Gail, "
    "Lubin & Rubinstein 1981). statsmodels' default optimiser stops a little short, so Newton's method finishes.",
    ("gail1981",), "P3", "Sets without both a yes and a no are dropped (with a note); fewer than 2 such sets are "
    "refused.", "convention")
BASIS["table.explain show=\"risk ratios\""] = _b(
    "Modified Poisson regression (Zou 2004): a Poisson model for the 0/1 column with robust (HC0) standard errors.",
    "test_method=\"log-binomial\".",
    "Odds ratios overstate risk ratios when the outcome is common (Zhang & Yu 1998; McNutt et al. 2003). Modified "
    "Poisson gives the risk ratio itself (Zou 2004). It rarely fails to converge, because a Poisson model sets no "
    "upper limit to its predictions; a log-binomial model stops when a predicted chance reaches 1.",
    ("zou2004", "mcnutt2003", "zhang1998"), "P2", "Only for yes/no outcomes.")
BASIS["table.explain test_method=\"log-binomial\""] = _b(
    "A binomial model with a log link, as R glm(family = binomial(link = \"log\")).",
    "show=\"risk ratios\" alone (modified Poisson).",
    "The log-binomial model gives risk ratios directly, where a logistic model gives odds ratios, which overstate "
    "them when the outcome is common (McNutt et al. 2003). A log link does not keep the chances below 1, so the "
    "search can fail; modified Poisson regression is then the way (Zou 2004).",
    ("mcnutt2003", "zou2004"), "P4",
    "When it does not converge or a predicted chance reaches 1, simplydata says so and points to modified Poisson.")
BASIS["table.explain giving_outliers_less_weight="] = _b(
    "Huber M-estimation with k = 1.345, the median absolute deviation as scale, Huber's H1 covariance (R "
    "MASS::rlm()'s defaults).",
    "For experts, giving_outliers_less_weight=\"S\" or \"MM\" gives the S- or MM-estimator (statsmodels RLMDetS, "
    "RLMDetSMM; as R robustbase::lmrob()), which also resist rows with extreme x.",
    "Huber's estimator gives large residuals less weight (Huber 1964); k = 1.345 is the default of MASS::rlm "
    "and statsmodels (Venables & Ripley 2002). It does not resist rows with extreme x, which the printout says.",
    ("huber1964", "venables2002"), "P3", "Numbers outcomes only; the down-weighted rows are listed.", "convention")
BASIS["table.explain with_knots="] = _b(
    "A natural cubic spline with its inner knots at the quantiles of all the values, as R splines::ns() places "
    "them, without its constant; the whole-curve test asks 'is it flat?'.",
    "with_knots= 1 to 10; curve_for= for a smooth chosen by the data.",
    "Natural splines are the standard way to let a number column bend inside a model (Perperoglou et al. 2019). "
    "simplydata places the knots as R ns() does; Harrell 2015 places restricted cubic spline knots at fixed "
    "quantiles instead (for example 5, 35, 65 and 95 %).",
    ("perperoglou2019", "harrell2015"), "P3", "Too many repeated values for separate knots are refused.",
    "convention")
BASIS["table.explain show=\"standardised effects\""] = _b(
    "The model fitted again on z-scores (standard deviation with n - 1) of the number columns, and of the outcome "
    "when it is a number (as R effectsize::standardize_parameters(method = \"refit\")).",
    "Leave show= out for effects in the columns' own units.",
    "Standardised effects depend on this sample's spread and are not measures of importance (Greenland, "
    "Schlesselman & Criqui 1986), which the printout says; Gelman 2008 discusses scaling by two standard "
    "deviations instead.",
    ("greenland1986", "gelman2008"), "P3", "A column with no spread is refused.", "convention")
BASIS["table.explain show=\"how well it fits\""] = _b(
    "The fit measures of the same model as a table of their own, one row per measure, as statsmodels gives them "
    "(rsquared, rsquared_adj, fvalue and f_pvalue, aic, bic, nobs, deviance, prsquared, llr_pvalue) and R prints "
    "them under summary() (as R broom::glance()); AIC and BIC as R AIC() and BIC().",
    "Leave show= out for the effects, one row per term (statsmodels params, R broom::tidy()).",
    "The effects and the measures of the whole model are different kinds of numbers; kept in one table, a chain "
    "that sorts or picks effects mixes them. Akaike 1974 and Burnham & "
    "Anderson 2002 on reading AIC.",
    ("akaike1974", "burnham2002"), "P2", "A model kind with no fit measures is refused, saying so.", "convention")
BASIS["table.explain interval_by=\"bootstrap\""] = _b(
    "Rows drawn again whole (case resampling), the same model fitted to each, 9999 times (seed 1), BCa intervals "
    "(as R boot::boot.ci(type = \"bca\")).",
    "interval_by=\"profile\"; resamples=, with_seed=.",
    "Case resampling keeps each row's columns together (Davison & Hinkley 1997); BCa intervals correct for bias "
    "and skew (Efron 1987).",
    ("davison1997", "efron1987"), "P2",
    "A resample that loses a rare group is refused (merge it, or use profile intervals); below 20 rows a note. Small "
    "and medium tables go to SciPy in one batch; big ones in batches of about 256 MB with the same draws, so the "
    "interval is the same (the last digits a computer keeps can differ).")
BASIS["table.explain interval_by=\"profile\""] = _b(
    "Profile-likelihood intervals, R's confint() of a glm.",
    "interval_by=\"wald\" (the default) or \"bootstrap\".",
    "Profile intervals are safer than Wald intervals with few rows or effects far from 1 (Venzon & Moolgavkar 1988); "
    "R's confint() gives them for a glm (in stats since R 4.4; before, in MASS).",
    ("venzon1988",), "P2", "Yes/no and count outcomes only.")
BASIS["table.explain p_value_by=\"likelihood ratio\""] = _b(
    "Each column left out in turn and the deviances compared (chi-square, 1 df), as R drop1(m, test = \"LRT\").",
    "Leave it out for Wald z-tests.",
    "Likelihood-ratio tests behave better than Wald tests in small samples and near the edge of the parameter "
    "space (Hosmer, Lemeshow & Sturdivant 2013 in the logistic case).",
    ("hosmer2013",), "P2", "Yes/no and count outcomes only; not with grouped_by=.")
BASIS["table.explain robust_errors="] = _b(
    "HC3 standard errors (statsmodels for linear models, R sandwich::vcovHC(type = \"HC3\") for the others).",
    "Leave it out for the model's own standard errors; effects=\"for the whole population\" for grouped rows.",
    "HC3 keeps its error rate in small samples better than White's original HC0 (MacKinnon & White 1985; Long & "
    "Ervin 2000, who recommend it below 250 rows). A column gives cluster-robust errors, which need many groups to "
    "be right (Cameron & Miller 2015): with fewer than about 20, a note says they may be too small. Their t-tests "
    "and F tests use the number of groups - 1 as degrees of freedom, as statsmodels does and Cameron & Miller 2015 "
    "advise with few groups.",
    ("white1980", "mackinnon1985", "long2000", "cameron2015"), "P2", "Refused with grouped_by= (GEE is suggested).")
BASIS["table.explain test_whether="] = _b(
    "A test of one equation of the effects, or of a list together (\"hours = sleep\", \"hours = 2\"): statsmodels "
    "f_test() for least squares (an F test) and wald_test(scalar=True) for the GLMs (a Wald chi-square test), as R "
    "car::linearHypothesis(); with robust_errors= the robust covariance (linearHypothesis(vcov. =)).",
    "Leave out test_whether= for the test of each effect against 0; compare_models(using=, against=) for whether "
    "extra columns help; table_of_tests= for each column as a whole.",
    "A linear hypothesis is tested with the Wald statistic of its restrictions; for a least-squares model that is the "
    "F test of the restricted against the full model (Fox & Weisberg 2019). For yes or no and counts the effects are "
    "on the model's own scale (log odds, log rates), which the printout says.",
    ("fox2019",), "P2",
    "least-squares and GLM models only (outcome= numbers, yes or no, counts, positive numbers); refused with "
    "grouped_by=, curve_for=, test_method=, multiple imputation and the other model kinds, each with advice; a name "
    "that is not a term stops with the list of terms; a number always means the number (a column named like one, "
    "or two terms with one name, stop with advice to rename); equations that repeat or contradict each other, and "
    "more equations than cluster errors from G groups can test (G - 1), are refused with their reason; with cluster "
    "errors the second df is the number of groups - 1, as statsmodels gives it (R linearHypothesis() takes the "
    "residual df, so its p-value is smaller), which the printout says.", "published")
BASIS["table.explain table_of_tests="] = _b(
    "No table unless asked; with table_of_tests=\"type 2\" (R car's default), each column tested after the others but "
    "before its interactions (as R car::Anova(type = 2)).",
    "table_of_tests=\"type 3\" (sum-to-zero coding done for you) or \"in order\" (type 1, as R anova()).",
    "Type II tests respect the principle of marginality (an interaction is not judged without its main effects) and "
    "are more powerful than type III for unbalanced data (Langsrud 2003); type III needs sum-to-zero coding to mean "
    "anything, which simplydata sets. For main effects type III gives the tests of Yates 1934b's weighted squares of "
    "means for unequal numbers in the groups.",
    ("langsrud2003", "yates1934unequal"), "P2", "Not with grouped_by= and the newer outcome families.")
BASIS["table.explain grouped_by="] = _b(
    "A linear mixed model with a random intercept for each group, fitted by REML (as R lme4::lmer()); Wald "
    "z-tests and Wald intervals. Yes/no and count outcomes go to R lme4::glmer() (Laplace approximation).",
    "p_value_by=\"satterthwaite\" (lmerTest t-tests); own_slope_for= (random slopes); crossed_with=; nested "
    "groups with a list.",
    "REML is the default of lme4 and nlme and corrects the downward bias of maximum likelihood in the variances "
    "(Harville 1977; Bates et al. 2015). lme4 itself prints no p-values: the Wald z-tests are simplydata's choice. "
    "With few groups they call too many effects clear (they are anti-conservative), and Satterthwaite or "
    'Kenward-Roger degrees of freedom keep the error rate near 5 % (Luke 2017), which p_value_by="satterthwaite" '
    "gives (lmerTest's own default). The random-intercept model is that of Laird & Ware 1982; the marginal and "
    "conditional R squared are Nakagawa & Schielzeth 2013's, as R performance::r2_nakagawa() gives them. Bolker et "
    "al. 2009 is a guide to mixed models for yes/no answers and counts. A column that varies within and between "
    "groups mixes two effects; centring it within groups with add_column(for_each_group_in=) and adding the group "
    "averages separates them (Kreft et al. 1995; Enders & Tofighi 2007).",
    ("harville1977", "bates2015", "luke2017", "satterthwaite1946", "kenward1997", "harrison2018", "bolker2009",
     "laird1982", "nakagawa2013", "kreft1995", "enders2007"), "P5",
    "Fewer than 5 groups get a note (poorly estimated; Harrison et al. 2018); groups at least as many as rows, "
    "fewer than 2 groups and other outcomes are refused; a singular fit and a fit that did not settle get notes.",
    "starting value")
BASIS["table.explain crossed_with="] = _b(
    "Two groupings crossed with each other, (1 | school) + (1 | class), fitted by REML as lme4's default.",
    "grouped_by= alone for one grouping.",
    "Leaving out a crossed grouping (subjects and items) inflates false positives (Baayen, Davidson & Bates "
    "2008); lme4 fits crossed groupings directly (Bates et al. 2015).",
    ("baayen2008", "bates2015"), "P2", "Fewer than 5 groups in a grouping get a note.")
BASIS["table.explain effects="] = _b(
    "With effects=\"for the whole population\": GEE with exchangeable correlation and robust (sandwich) standard "
    "errors, as R geepack::geeglm().",
    "within_groups=\"in time order\" (AR-1), \"independent\", \"each pair its own\" (unstructured) or \"by gap in time\" "
    "(stationary, up to rows_back= rows); grouped_by= with two columns for groups inside groups (nested); "
    "outcome=\"ordered groups\" for ordinal GEE (global odds ratio); leave effects= out for a mixed model.",
    "GEE answers questions about the population average, mixed models about a typical group (Liang & Zeger 1986; "
    "Zeger, Liang & Albert 1988; Hubbard et al. 2010). These sandwich standard errors, worked out from the spread "
    "the data show and not from the model, are too small with few groups; Mancl & DeRouen 2001 give a bias-corrected "
    "estimator, which simplydata does not yet offer.",
    ("liang1986", "zeger1988", "hubbard2010", "mancl2001"), "P2",
    "Fewer than 20 groups (a starting value) get a note that the robust standard errors may be too small.")
BASIS["table.explain empty_cells="] = _b(
    "With empty_cells=\"multiple imputation\": 20 tables filled by chained equations (predictive mean matching "
    "with 5 donors, seed 1), each fitted and pooled by Rubin's rules with Barnard-Rubin degrees of freedom (as R "
    "mice).",
    "with_seed=; leave it out to use complete rows only.",
    "Multiple imputation keeps the uncertainty of the filled cells (Rubin 1987; Barnard & Rubin 1999); predictive "
    "mean matching with 5 donors is mice's default (van Buuren & Groothuis-Oudshoorn 2011). 20 imputations is "
    "simplydata's starting value (mice's own default is 5); White, Royston & Wood 2011 suggest at least as many "
    "as the percentage of incomplete rows, which simplydata does not check. The answer holds when the cells are "
    "missing at random, that is when, once the other columns are known, whether a cell is empty has nothing to do "
    "with its own missing value (Rubin 1976); Sterne et al. 2009 list the pitfalls.",
    ("rubin1987", "barnard1999", "vanbuuren2011", "white2011", "rubin1976", "sterne2009"), "P5",
    "Rows with gaps in text columns are left out, with a note; without gaps the ordinary fit is used; refused with "
    "grouped_by=, time=, out_of=.", "starting value")
BASIS["table.explain curve_for="] = _b(
    "A generalised additive model (R mgcv::gam(method = \"REML\")) with a thin-plate regression spline for each "
    "column named.",
    "with_knots= for a natural spline with fixed knots.",
    "A generalised additive model lets a column follow a smooth curve inside the model (Hastie & Tibshirani 1986). "
    "REML chooses the smoothness more reliably than GCV, which tends to under-smooth (Wood 2011).",
    ("hastie1986", "wood2011"), "P2", "Columns with fewer than 10 different values are refused (mgcv's own limit).")
BASIS["table.explain for_percentile="] = _b(
    "Quantile regression by R quantreg's exact simplex (Barrodale-Roberts), with standard errors by \"nid\" for "
    "every number of rows.",
    "for_percentile= 1 to 99.",
    "Quantile regression (Koenker & Bassett 1978) describes the edges of the data, not only the average. The "
    "\"nid\" sandwich (Hendricks & Koenker 1992) gives standard errors and p-values at any size, which is why "
    "simplydata uses it; quantreg's own default below 1001 rows, rank-inversion intervals, covers better in small "
    "samples (Kocherginsky, He & Mu 2005) but gives no p-values.",
    ("koenker1978", "hendricks1992", "koenker2005", "kocherginsky2005"), "P5",
    "Numbers outcomes only; a note below 20 rows.", "starting value")
BASIS["table.explain changes_at="] = _b(
    "An interrupted time series: a change of level and of slope at the point given (rows at the point count as "
    "after), with the lag-1 autocorrelation of the residuals.",
    "changes_at= the point.",
    "Lopez Bernal, Cummins & Gasparrini 2017 model both changes and ask that autocorrelation be checked and, when "
    "it is large, allowed for; simplydata prints it but does not adjust.",
    ("bernal2017",), "P2", "")
BASIS["table.explain spread_changes_with="] = _b(
    "Generalised least squares fitted by REML (nlme's default): a group column gives each group its own spread "
    "(varIdent); a number column a spread that grows as a power of it (varPower).",
    "Leave it out for one spread.",
    "These are nlme's variance functions (Pinheiro & Bates 2000); the model with and without them is compared.",
    ("pinheiro2000",), "P3", "Zeros with varPower, groups with fewer than 2 rows and other outcomes are refused.",
    "convention")
BASIS["table.explain neighbours_alike_in_order_of="] = _b(
    "Evenly spaced values give AR(1) correlation (corAR1); uneven gaps give continuous-time AR(1) (corCAR1).",
    "Leave it out for independent rows.",
    "corCAR1 allows for the size of each gap (Pinheiro & Bates 2000); which one was used is printed.",
    ("pinheiro2000",), "P3", "Repeated order values are refused; a correlation above 0.99 gets a note.",
    "convention")
BASIS["table.add_predicted_column"] = _b(
    "No interval unless asked; for_new_rows=True gives a 95 % prediction interval; intervals of GLMs are worked "
    "out on the link scale.",
    "interval=, for_new_rows=.",
    "Intervals on the link scale stay inside the possible range when turned back (McCullagh & Nelder 1989). The "
    "confidence interval is for the average of rows like this one; the prediction interval, for one new row, is "
    "wider (Meeker, Hahn & Escobar 2017).",
    ("mccullagh1989", "meeker2017"), "P3", "for_new_rows= is refused for outcomes other than numbers.", "convention")
BASIS["table.add_predicted_column for_new_rows="] = _b(
    "With interval= and for_new_rows=True: the 95 % prediction interval, where one new row with these values "
    "would fall (statsmodels get_prediction() obs_ci_lower and obs_ci_upper, as R predict(interval = "
    "\"prediction\")).",
    "Leave it out for the confidence interval of the predicted average.",
    "A prediction interval adds the spread of single rows to the uncertainty of the average, so it is always "
    "wider than the confidence interval (Meeker, Hahn & Escobar 2017).",
    ("meeker2017",), "P3", "Refused for outcomes other than numbers.", "convention")
BASIS["table.find_model_averages_of"] = _b(
    "Model averages from R emmeans on the response scale, other number columns at their average and groups "
    "counted equally; all pairs compared with Tukey's adjustment; for mixed models the degrees of freedom "
    "emmeans chooses (Kenward-Roger), printed.",
    "comparing=, within_each_group_in=, over_range_of=.",
    "Estimated marginal means (Searle, Speed & Milliken 1980) compare groups at the same values of the other "
    "columns; emmeans is the R reference (Lenth). Tukey's adjustment for groups of different sizes is Kramer 1956's. "
    "Comparisons do not need a significant overall test first.",
    ("searle1980", "emmeans", "kenward1997", "kramer1956"), "P3",
    "A column inside an interaction gets a note; a number column for for_each_group_in= is refused.", "convention")
BASIS["table.find_model_averages_of comparing=\"each with the first\""] = _b(
    "Each group against the first group (in sorted order, or the first of in_order=), with emmeans' own "
    "adjustment for this method (dunnettx), printed.",
    "comparing=\"each pair\", \"each with the next\", \"each with the average\", \"trend\".",
    "Comparing with one control is Dunnett's problem (Dunnett 1955); emmeans' dunnettx is its approximation.",
    ("dunnett1955", "emmeans"), "P3", "", "convention")
BASIS["table.find_model_averages_of within_each_group_in="] = _b(
    "The interaction test first (emmeans joint_tests()), then the comparisons within each group.",
    "Leave it out for the overall comparisons.",
    "Groups must be compared with the interaction test, not by which simple effects have small p-values: the "
    "difference between significant and not significant is not itself significant (Gelman & Stern 2006).",
    ("gelman2006",), "P2", "")
BASIS["table.find_model_averages_of over_range_of="] = _b(
    "50 evenly spaced values from the smallest to the largest; the other columns as emmeans holds them.",
    "over_range_of= another column.",
    "50 points make a smooth line; a starting value, not a published rule.",
    ("emmeans",), "P5", "", "starting value")
BASIS["table.find_model_averages_of with_picture="] = _b(
    "with_picture=True gives back a chart of the numbers R emmeans gave instead of the table: with over_range_of=, "
    "the line of model averages with its 95 % band (chart.draw_lines and chart.draw_band, one colour for each group "
    "of for_each_group_in=); without it, one dot for each group with its 95 % interval (chart.draw_dots and "
    "chart.draw_error_bars). The pairs are not drawn.",
    "Leave out with_picture= for the table; draw it yourself with the chart words the printout names.",
    "A picture of model predictions with their intervals shows what a model says more plainly than a table of "
    "coefficients (Lenth's emmeans and its plots; the averages are those of Searle, Speed & Milliken 1980); the "
    "chart draws only what emmeans computed, so it adds no number of its own. For a yes/no outcome, the average "
    'change in chance of each column (Arel-Bundock et al. 2024) is drawn the same way: explain(show="changes in '
    'chance"), then draw_forest_plot(x="change in chance", y="term") on start_chart().',
    ("emmeans", "searle1980", "arelbundock2024"), "P5",
    "Refused with comparing= and within_each_group_in= (those give comparisons, not averages); predictions stay "
    "inside the range of the data, as over_range_of= does.", "convention")
BASIS["table.check_model_of"] = _b(
    "The four pictures of R plot(lm): residuals against fitted values, Q-Q, scale-location, leverage with Cook's "
    "distance contours at 0.5 and 1; Breusch-Pagan (Koenker's studentised form) and White's tests as notes; for "
    "yes/no outcomes calibration in tenths, Hosmer-Lemeshow (10 groups) and the Brier score.",
    "There are no options for the pictures.",
    "Model checks are shown before they are tested: tests flag harmless departures in large samples, and the "
    "Hosmer-Lemeshow test depends on its groups (Hosmer et al. 1997); calibration is best shown (Van Calster et "
    "al. 2019). Koenker's form of the Breusch-Pagan test does not assume bell-shaped errors (Koenker 1981). The "
    "Brier score is the average squared distance between the predicted chance and what happened (Brier 1950).",
    ("cook1977", "breusch1979", "koenker1981", "white1980", "hosmer1997", "vancalster2019", "brier1950"), "P2",
    "Rows with Cook's distance above 0.5 get a note; a large p-value is said not to prove a good fit; for yes/no "
    "and counts the Q-Q picture is not read as a check of a bell curve (their residuals need not follow one).")
BASIS['table.check_model_of show="what each column adds"'] = _b(
    "One added-variable picture for each effect (statsmodels plot_partregress, as R car::avPlots()): what is left of "
    "the outcome once the other columns are taken out, against what is left of the column, with statsmodels' line; a "
    "group column gets one picture for each group but the first.",
    "Leave out show= for the four pictures of the whole model; show=\"bends in each column\" for the "
    "component-plus-residual pictures.",
    "The slope of an added-variable picture is the column's effect in the whole model, and its dots show which rows "
    "pull that effect and how strongly the column is tied to the others (Velleman & Welsch 1981; Fox & Weisberg "
    "2019, who draw one for each effect, as here).",
    ("velleman1981", "fox2019"), "P2",
    "outcome=\"numbers\" only (statsmodels' picture is for ordinary least squares; R car avPlots() also draws "
    "GLMs, which simplydata does not draw yet); an interaction gets its own picture, as in car; refused with "
    "grouped_by=, sorted_by= and test_method=; more than 12 pictures are refused with advice to name fewer columns.",
    "published")
BASIS['table.check_model_of show="bends in each column"'] = _b(
    "One component-plus-residual picture for each number column (statsmodels plot_ccpr, as R car::crPlots()): the "
    "column times its effect plus the residuals, against the column, with the straight line and a LOWESS line "
    "(statsmodels lowess; R crPlots() draws a loess line, so the smooth lines can differ a little).",
    "Leave out show= for the four pictures of the whole model; show=\"what each column adds\" for the added-variable "
    "pictures; curve_for= on explain() fits the curve the picture suggests.",
    "A partial residual picture shows whether one column needs a curve, once the others are in the model (Larsen & "
    "McCleary 1972; Fox & Weisberg 2019). statsmodels does not centre the column's part, R car does: the dots are "
    "shifted by a fixed amount, with the same shape and slope, which the printout says.",
    ("larsen1972", "fox2019"), "P2",
    "outcome=\"numbers\" only; group columns are left out with a note (a group column cannot bend), and a model with "
    "only group columns is refused; refused with grouped_by=, sorted_by=, test_method= and interactions (car "
    "crPlots() refuses them too); more than 12 pictures are refused.", "published")
BASIS["table.show_rows_that_pull_model"] = _b(
    "Rows with Cook's distance above 4/n, biggest first (at most 10), with leverage and residuals; for mixed models "
    "groups above 4/k.",
    "There is no option for the cut-off.",
    "Cook's distance measures how much a row moves the fit (Cook 1977); 4/n is a rule of thumb (Bollen & Jackman "
    "1990; see also Bollen & Jackman 1985), not a test, and the printout says to remove a row only for a reason. Leverage is the diagonal of the "
    "hat matrix (Hoaglin & Welsch 1978).",
    ("cook1977", "bollen1990", "bollen1985", "hoaglin1978"), "P5", "Above 1 the row is said to pull very strongly.", "starting value")
BASIS["table.compare_models"] = _b(
    "Nested models tested as R anova(m0, m1): the F test for linear models, quasi-Poisson and Gamma; the "
    "likelihood-ratio test for the others; mixed models refitted by maximum likelihood first; AIC and BIC as R "
    "logLik.",
    "using= a list of models for an AIC table; check_on_left_out_rows=True.",
    "Comparing nested models by F or likelihood-ratio tests is standard; models fitted by REML must be refitted by "
    "maximum likelihood before their fixed effects are compared (Pinheiro & Bates 2000). The likelihood-ratio "
    "statistic follows a chi-square distribution in large samples (Wilks 1938); AIC is Akaike's criterion (Akaike "
    "1974) and BIC Schwarz's (Schwarz 1978).",
    ("pinheiro2000", "akaike1974", "wilks1938", "schwarz1978"), "P3",
    "Models that are not nested get AIC only (note); an AIC difference below 2 gets a note; identical models are "
    "refused.", "convention")
BASIS["table.compare_models using=[[...], [...]]"] = _b(
    "AICc when there are fewer than 40 rows per value estimated, else AIC, with Akaike weights; every value "
    "estimated counts, the residual spread too, as R logLik().",
    "There is no BIC table.",
    "Burnham & Anderson 2002 recommend AICc, and say it matters when n / K is below about 40 (Hurvich & Tsai "
    "1989); counting the residual spread as R does keeps the numbers equal to R's.",
    ("burnham2002", "hurvich1989"), "P2",
    "Quasi-Poisson models (no likelihood) and duplicate models are refused.")
BASIS["table.compare_models check_on_left_out_rows=True"] = _b(
    "10-fold cross-validation (R boot::cv.glm(K = 10)), seed 1 so the parts repeat, the same parts for every "
    "model; when the rows cannot be split into 10 parts of about equal size, cv.glm takes the nearest number that "
    "can (11 for 32 rows), and the sentence says that number.",
    "with_seed=.",
    "Ten parts balance bias and variance better than leaving out one row at a time, which is cv.glm's own default "
    "(Breiman & Spector 1992; Hastie, Tibshirani & Friedman 2009). A model checked only on the rows it was fitted to "
    "looks better than it is (Babyak 2004). cv.glm belongs to the book of Davison & Hinkley 1997.",
    ("breiman1992", "hastie2009", "davison1997", "babyak2004"), "P2",
    "Fewer than 20 rows, grouped_by= and other outcomes are refused.")
BASIS["table.find_columns_that_predict"] = _b(
    "The lasso (R glmnet, alpha = 1), its penalty by 10-fold cross-validation (seed 1), the largest penalty within "
    "one standard error of the best (lambda.1se); columns standardised; no p-values.",
    "test_method=\"elastic net\" (alpha = 0.5); outcome=\"yes or no\" or \"counts\".",
    "The one-standard-error rule, which its authors call a rule of thumb, picks a simpler model that predicts about "
    "as well (Hastie, Tibshirani & Friedman 2009; Friedman, Hastie & Tibshirani 2010). Ordinary p-values are not "
    "valid after selection, so none are printed (Whittingham et al. 2006; Berk et al. 2013). The elastic net mixes "
    "the lasso with ridge regression (Zou & Hastie 2005; Hoerl & Kennard 1970).",
    ("tibshirani1996", "friedman2010", "hastie2009", "whittingham2006", "berk2013", "zou2005", "hoerl1970"), "P3",
    "Ridge (it keeps every column), fewer than 2 columns and fewer than 20 rows are refused.", "convention")
BASIS["table.find_group_levels_of"] = _b(
    "Each group's level from R lme4 ranef(condVar = TRUE), with level plus and minus 1.96 conditional standard "
    "deviations.",
    "There is no other method here.",
    "Without condVar ranef() gives no uncertainty. The printout warns not to use these levels as data in later "
    "tests, which ignores their uncertainty (Houslay & Wilson 2017). The levels are shrunk towards the average, "
    "as best linear unbiased predictions are (Robinson 1991).",
    ("houslay2017", "bates2015", "robinson1991"), "P4", "Needs grouped_by=; nested groups and other outcomes are refused.")

# ---- Lines and curves (options with their own entries)
BASIS["table.add_smoothed_column test_method=\"loess\", interval="] = _b(
    "R loess's own defaults: span 0.75, local curves of degree 2, no robustness steps; the band uses loess's own "
    "degrees of freedom.",
    "smoothness= another span; interval= the level.",
    "These are the defaults of Cleveland's loess as implemented in R (Cleveland & Devlin 1988).",
    ("cleveland1988",), "P3", "At least 5 readings.", "convention")
BASIS["draw_smooth_line test_method=\"loess\", with_confidence_band="] = _b(
    "R loess's own defaults: span 0.75, local curves of degree 2, no robustness steps (not lowess).",
    "smoothness= another span.",
    "As table.add_smoothed_column(test_method=\"loess\") (Cleveland & Devlin 1988).",
    ("cleveland1988",), "P3", "At least 5 different x.", "convention")

# ---- Patterns across columns
BASIS["table.add_principal_components"] = _b(
    "Principal components of the columns on the same scale (the correlation matrix, as R prcomp(scale. = TRUE)), "
    "2 components, each turned so its biggest weight is positive.",
    "same_scale=False (the covariance matrix); how_many=.",
    "When columns are in different units, PCA of the unscaled columns is driven by the column with the biggest "
    "numbers; scaling is the standard advice (Jolliffe & Cadima 2016). Two components (for a picture) is "
    "simplydata's starting value.",
    ("jolliffe2016",), "P2", "A column with no spread is refused when scaling; at least 2 columns and 3 rows.")
BASIS["table.find_principal_components_of"] = _b(
    "The same principal components as add_principal_components (correlation matrix).",
    "same_scale=False.", "As add_principal_components (Jolliffe & Cadima 2016).", ("jolliffe2016",), "P2",
    "As add_principal_components.")
BASIS["table.add_clusters"] = _b(
    "k-means (R stats::kmeans, Hartigan-Wong, 25 random starts, seed 1) with 3 clusters, on columns put on the same "
    "scale.",
    "how_many=; test_method=\"hierarchical\" (Ward's linkage, or average, complete, single); same_scale=False.",
    "Hartigan-Wong is R's default algorithm (Hartigan & Wong 1979); many starts avoid a poor local answer (Jain 2010 "
    "reviews k-means and its choices). The number of clusters is the user's question: 3 is a starting value, and "
    "silhouettes (Rousseeuw 1987) help choose it.",
    ("hartigan1979", "ward1963", "rousseeuw1987", "jain2010"), "P5",
    "Fewer different rows than clusters are refused; tied heights in hierarchical clustering get a note. The "
    "silhouette width (R cluster::silhouette, 48 bytes a pair of rows) is an extra figure: above about 9,100 rows it "
    "is left out with a note and the clusters stay the same; show=\"silhouette\" is then refused before R starts. "
    "The limit is simplydata's own choice.",
    "starting value")
BASIS["table.find_distances_between_rows"] = _b(
    "Bray-Curtis dissimilarity (vegan::vegdist's default), on the values as given.",
    "measure=\"euclidean\", \"manhattan\", \"jaccard\".",
    "Bray-Curtis ignores shared absences and was among the most robust measures of community difference in Faith, "
    "Minchin & Belbin 1987 (Bray & Curtis 1957); Euclidean distance on raw abundances is not. On raw abundances "
    "Bray-Curtis is dominated by the most abundant taxa, so a transformation first is often advised (Legendre & "
    "Gallagher 2001).",
    ("bray1957", "faith1987", "legendre2001"), "P2",
    "Negative values and rows of zeros are refused for Bray-Curtis and Jaccard (Euclidean is suggested); columns= "
    "is required, so that a row number, a temperature or a read total is never counted in the distances; "
    "measure=\"jaccard\" is presence / absence (vegan binary = TRUE), which a note says, because vegan's own "
    "default Jaccard is quantitative.")
BASIS["table.add_nmds"] = _b(
    "Non-metric multidimensional scaling (vegan::metaMDS) on Bray-Curtis, 2 dimensions, 20 to 100 random starts "
    "(seed 1), and no automatic square-root or Wisconsin transformation (metaMDS's own default is to transform); "
    "the stress read with Clarke's guide.",
    "dimensions=, tries=, measure=.",
    "NMDS keeps only the rank order of the distances (Kruskal 1964); Bray-Curtis kept in step with ecological "
    "distance better than most measures in the study of Faith et al. 1987; Clarke 1993 gives the guide for reading "
    "the stress (below 0.05 excellent, 0.1 good, 0.2 usable). No hidden transformation and up to 100 starts are "
    "simplydata's own choices.",
    ("kruskal1964", "clarke1993", "faith1987"), "P5",
    "All rows the same are refused; columns= is required (a row number or a temperature would be counted as a "
    "kind); a note says what metaMDS's own default would transform when the largest value is above 9; a note when "
    "the best answer was not found twice. " + _R_MEMORY.format(
        rows="3,200", per_pair=384, what="vegdist and metaMDS with its random starts"), "starting value")
BASIS["table.compare_profiles_of"] = _b(
    "PERMANOVA (vegan::adonis2) on Bray-Curtis with 999 permutations (seed 1), followed by a test of the spread "
    "within groups (betadisper).",
    "measure=, permutations=, with_seed=.",
    "PERMANOVA compares groups on any distance (Anderson 2001), but a difference in spread can look like a "
    "difference in place (Warton, Wright & Wang 2012), above all when the groups have different sizes (Anderson & "
    "Walsh 2013), so the spread is tested too (Anderson 2006).",
    ("anderson2001", "anderson2006", "warton2012", "anderson2013"), "P4",
    "Fewer than 2 groups or a group with 1 row are refused, and so is a missing columns= (a row number or a "
    "temperature would be counted as a kind); when the spreads differ (p below 0.05), a note "
    "suggests looking at the NMDS. " + _R_MEMORY.format(rows="3,200", per_pair=384,
                                                        what="vegdist, adonis2, betadisper and permutest"))

# ---- Survival
BASIS["table.find_survival_over_time"] = _b(
    "Kaplan-Meier curves with 95 % intervals on the log scale (Greenwood's standard error), as R survfit(); the "
    "median time with its interval.",
    "at_time_points=, test_method=\"life table\", allowing_for=, followed_from=, average_time_up_to=.",
    "Kaplan & Meier's estimator is the standard (Kaplan & Meier 1958); the log-scale interval is R survival's "
    "default (Therneau & Grambsch 2000). Log-log and arcsine-root intervals cover better in small samples (Klein & "
    "Moeschberger 2003), and SAS and Stata use log-log by default; simplydata does not yet offer them.",
    ("kaplan1958", "therneau2000", "klein2003", "gooley1999"), "P3",
    "An event column with three or more kinds is refused and find_risk_over_time named, because 1 - Kaplan-Meier "
    "overstates the risk when another event can come first (Gooley et al. 1999).", "convention")
BASIS["table.find_survival_over_time at_time_points="] = _b(
    "The curve is flat between event times: the survival at a time is that of the last event time at or before "
    "it (R summary(survfit(), times =)).",
    "at_time_points= the times.",
    "This is the Kaplan-Meier step function itself (Kaplan & Meier 1958). Times after a group's last follow-up "
    "are left empty, not carried on, which is said.",
    ("kaplan1958",), "P3", "Negative and repeated times are refused; unsorted times are sorted, with a note.",
    "convention")
BASIS["table.find_survival_over_time test_method=\"life table\""] = _b(
    "The actuarial life table (R KMsurv::lifetab()): intervals start at the times given, the last is open, rows "
    "lost in an interval count as followed for half of it.",
    "Leave test_method= out for Kaplan-Meier.",
    "The actuarial method of Cutler & Ederer 1958, for follow-up known only in intervals (Klein & Moeschberger "
    "2003).",
    ("cutler1958", "klein2003"), "P3", "Needs at_time_points= starting at 0.", "convention")
BASIS["table.find_survival_over_time allowing_for="] = _b(
    "Direct adjustment: each row's curve is predicted as if in each group from a Cox model and averaged over all "
    "rows (R adjustedCurves, method = \"direct\"), with intervals; never the curve of an 'average' row.",
    "Leave it out for unadjusted curves.",
    "The curve of an 'average patient' is not the average of the patients' curves (Nieto & Coresh 1996; Cole & "
    "Hernán 2004); Denz, Klaaßen-Mielke & Timmesfeld 2023 compare the adjustment methods.",
    ("nieto1996", "cole2004", "denz2023"), "P2", "Needs for_each_group_in=; refused with followed_from=.")
BASIS["table.find_survival_over_time followed_from="] = _b(
    "Each row is at risk only after its start (left truncation, R Surv(start, stop, event)).",
    "Leave it out when everyone was followed from time 0.",
    "Counting a row as at risk before it entered the study biases the estimates (Cain et al. 2011); delayed entry "
    "is handled as Klein & Moeschberger 2003 describe.",
    ("cain2011", "klein2003"), "P4",
    "Empty start times and starts not before the end are refused; fewer than 10 rows at risk at the first event "
    "get a note that the start of the curve is shaky.")
BASIS["table.find_survival_over_time average_time_up_to="] = _b(
    "The restricted mean survival time up to the horizon you name (R summary(survfit(), rmean =)).",
    "average_time_up_to= the horizon.",
    "The average time without the event up to a horizon is easier to read than a hazard ratio and needs no "
    "proportional hazards (Royston & Parmar 2013; Uno et al. 2014). The horizon must be chosen by you, so none is "
    "set silently.",
    ("royston2013", "uno2014"), "P2", "A horizon beyond the shortest group's follow-up is refused, with the largest "
    "allowed value.")
BASIS["table.compare_survival"] = _b(
    "The log-rank test (equal weight to every event time), as R survdiff().",
    "allowing_for= (stratified), followed_from=, average_time_up_to= (restricted means), competing_with= (Gray's "
    "test).",
    "The log-rank test is the standard comparison of whole survival curves and the most powerful when hazards "
    "are proportional (Mantel 1966; Peto & Peto 1972).",
    ("mantel1966", "peto1972"), "P3",
    "Fewer than 2 groups or no events are refused; groups with no expected events are dropped, as R does, with a "
    "note.", "convention")
BASIS["table.compare_survival allowing_for="] = _b(
    "The stratified log-rank test: groups compared within each stratum and the results added up (R survdiff(... "
    "+ strata())).",
    "Leave it out for the plain log-rank test.",
    "Stratifying keeps a strong factor from hiding or creating a difference (Kalbfleisch & Prentice 2002).",
    ("kalbfleisch2002",), "P3", "Number columns are refused; more than 20 strata get a note.", "convention")
BASIS["table.compare_survival followed_from="] = _b(
    "The log-rank test with delayed entry: each row counts as at risk only after its start (statsmodels "
    "survdiff(entry=)).",
    "Leave it out when everyone was followed from time 0.",
    "R survdiff takes no start times. The log-rank test with delayed entry (Klein & Moeschberger 2003; Therneau & "
    "Grambsch 2000) equals the score test of a Cox model with exact ties (coxph(Surv(start, stop, event) ~ group, "
    "ties = \"exact\")); the printout names that R call, and simplydata's reliability study compares the two on real "
    "data.",
    ("klein2003", "therneau2000"), "P5", "Refused with allowing_for=.", "starting value")
BASIS["table.compare_survival average_time_up_to="] = _b(
    "The difference and ratio of restricted mean survival times up to the horizon you name (R survRM2::rmst2()); "
    "arm 1 is the second group in sorted order.",
    "average_time_up_to= the horizon.",
    "Royston & Parmar 2013 and Uno et al. 2014. survRM2's own default horizon is the shortest of the groups' last "
    "times; simplydata always passes yours.",
    ("royston2013", "uno2014"), "P2", "More than 2 groups give per-group values only, with a note.")
BASIS["table.compare_survival competing_with="] = _b(
    "Gray's test of the chance of each event over time (cmprsk::cuminc), not a log-rank test with the competing "
    "event censored.",
    "Leave it out when nothing competes.",
    "Gray 1988 compares cumulative incidence when another event can come first.",
    ("gray1988",), "P2", "value= is required; the same value in both is refused.")
BASIS["table.explain_survival"] = _b(
    "The Cox proportional hazards model with Efron's method for tied times (as R coxph()), Wald intervals; the "
    "proportional-hazards check by R cox.zph() and Harrell's C.",
    "allowing_for= (strata), followed_from=, competing_with=, test_method=\"fine-gray\", distribution= (accelerated "
    "failure time).",
    "Efron's approximation is more accurate than Breslow's when times are tied (Hertz-Picciotto & Rockhill "
    "1997) and is R's default; the Schoenfeld-residual test checks proportional hazards (Grambsch & Therneau 1994); "
    "C is optimistic on the rows the model was fitted to (Harrell, Lee & Mark 1996), which is said.",
    ("cox1972", "efron1977", "hertzpicciotto1997", "grambsch1994", "harrell1996"), "P2",
    "No events, too few rows, constant columns and columns that say the same thing are refused; a column whose "
    "effect may change over time gets a note pointing to average_time_up_to=; a fit that did not settle and "
    "extreme estimates get notes.")
BASIS["table.explain_survival allowing_for="] = _b(
    "A stratified Cox model: each stratum has its own baseline risk (R coxph(... + strata())), so it gets no "
    "hazard ratio.",
    "Put the column in using= for its hazard ratio.",
    "Stratification allows for a factor whose hazards are not proportional (Therneau & Grambsch 2000).",
    ("therneau2000",), "P3", "Number columns are refused.", "convention")
BASIS["table.explain_survival followed_from="] = _b(
    "Each row is at risk only after its start (R coxph(Surv(start, stop, event) ~ ...)); when a row starts at an "
    "event time, the model is fitted by R coxph itself, and the printout says so.",
    "Leave it out when everyone was followed from time 0.",
    "Start-stop rows handle delayed entry and columns that change over time; an exposure that starts during "
    "follow-up must not count from time 0, which would add immortal time (Suissa 2008; Therneau & Grambsch 2000; "
    "Klein & Moeschberger 2003).",
    ("suissa2008", "therneau2000", "klein2003"), "P4", "Empty start times and starts not before the end are refused.")
BASIS["table.explain_survival competing_with="] = _b(
    "Cause-specific Cox model: the event asked about, with the competing event counted as the end of follow-up.",
    "test_method=\"fine-gray\" for the risk itself.",
    "Austin, Lee & Fine 2016 recommend cause-specific hazards for questions about causes and Fine-Gray for "
    "predicting risk, and Latouche et al. 2013 advise reporting both; the printout names the other model.",
    ("austin2016", "latouche2013"), "P2", "")
BASIS["table.explain_survival test_method=\"fine-gray\""] = _b(
    "Fine and Gray's subdistribution hazard model (cmprsk::crr) with robust (sandwich) standard errors.",
    "Leave test_method= out for the cause-specific model.",
    "Fine & Gray 1999 model the risk of an event when another can come first; their hazard ratios are not ordinary "
    "hazard ratios, which the printout says (Austin, Lee & Fine 2016; Latouche et al. 2013): they give the "
    "direction of the effect on the risk, not its size (Austin & Fine 2017).",
    ("fine1999", "austin2016", "austin2017", "latouche2013"), "P2", "Needs value= and competing_with=; refused with allowing_for= "
    "or followed_from=.")
BASIS["table.explain_survival distribution="] = _b(
    "The accelerated failure time model of R survreg(): time ratios exp(coefficient), never hazard ratios; for "
    "Weibull the shape in words.",
    "distribution=\"weibull\", \"exponential\", \"lognormal\", \"log-logistic\".",
    "An accelerated failure time model estimates how much longer or shorter the time is (Kalbfleisch & Prentice "
    "2002); AIC is printed so that distributions can be compared.",
    ("kalbfleisch2002",), "P3", "Times of 0 are refused (a Cox model is suggested).", "convention")
BASIS["table.find_risk_over_time"] = _b(
    "Nothing competing: 1 minus Kaplan-Meier. With competing_with=: the Aalen-Johansen estimate (R survfit with "
    "a factor event) with log-scale 95 % intervals; the competing event is a state of its own.",
    "competing_with=, value=, for_each_group_in=.",
    "1 - Kaplan-Meier overstates the risk when another event can come first (Gooley et al. 1999); the Aalen-Johansen "
    "estimate does not (Klein & Moeschberger 2003). The printout shows what 1 - Kaplan-Meier would have given.",
    ("gooley1999", "klein2003"), "P2", "Three or more kinds of outcome without competing_with= are refused.")
BASIS["table.add_time_and_event_columns"] = _b(
    "Follow-up ends at the first of the end dates (an empty date does not end it); the event counts when its "
    "date came first or on the same day; a year is 365.25 days and a month 30.4375 days.",
    "unit=\"weeks\", \"months\", \"years\"; until=.",
    "This is data preparation, not a statistical method; 365.25-day years are the convention of R Epi (cal.yr) "
    "and of person-year tables in epidemiology, and the printout says it.",
    (), "P3", "End dates before start dates are refused; events before the start (prevalent cases) are left out, "
    "with a note.", "convention")
BASIS["draw_survival_curves"] = _b(
    "Kaplan-Meier curves with censoring marks; no confidence band and no numbers at risk unless asked.",
    "with_confidence_band=True (95 %, log scale), with_at_risk_table=True, allowing_for=, followed_from=.",
    "Kaplan & Meier 1958. Here simplydata departs from reporting advice, which asks for the numbers at risk and "
    "the uncertainty to be shown (Pocock, Clayton & Altman 2002; Morris et al. 2019); both are one option away.",
    ("kaplan1958", "pocock2002", "morris2019"), "P5",
    "An event column with three or more kinds is refused (draw_risk_curves is named).", "starting value")
BASIS["draw_survival_curves followed_from="] = _b(
    "Each row is at risk only after its start (delayed entry).",
    "Leave it out when everyone was followed from time 0.", "As table.find_survival_over_time(followed_from=).",
    ("klein2003",), "P4", "Refused with allowing_for=.")
BASIS["draw_survival_curves allowing_for="] = _b(
    "Direct adjustment: each row's curve predicted in each group, then averaged over all rows.",
    "Leave it out for unadjusted curves.", "As table.find_survival_over_time(allowing_for=) (Nieto & Coresh 1996).",
    ("nieto1996", "denz2023"), "P2", "Needs colour=; refused with the at-risk table or followed_from=.")
BASIS["draw_risk_curves"] = _b(
    "With nothing competing, the chance of having had the event is 1 minus the Kaplan-Meier curve (R "
    "plot(survfit(...), fun = \"event\")).",
    "competing_with=; with_confidence_band=True.",
    "As table.find_risk_over_time (Gooley et al. 1999).", ("gooley1999",), "P2",
    "Three or more kinds of outcome without competing_with= are refused.")
BASIS["draw_risk_curves competing_with="] = _b(
    "The Aalen-Johansen estimate: the competing event is a state of its own, never counted as censored.",
    "Leave it out when nothing competes.", "As table.find_risk_over_time (Gooley et al. 1999).", ("gooley1999",),
    "P2", "Needs R survival.")

# ---- Combining studies
BASIS["table.combine_studies"] = _b(
    "Risk ratios for counts (studies with no events in either group left out), Hedges' g for averages; random "
    "effects with REML; Hartung-Knapp intervals with the ad hoc rule (never narrower than the normal interval); "
    "the prediction interval from 3 studies; from 10 studies, a small-study test (Peters' test for counts, else "
    "Egger's classic weighted regression, metafor::regtest(model = \"lm\"), named in the sentence because "
    "metafor's own default is the mixed-effects version) and trim-and-fill as a what-if.",
    "show=, test_method= (DerSimonian-Laird, Paule-Mandel, common effect, Mantel-Haenszel, Peto), interval_by=, "
    "for_each_group_in=, using=.",
    "The method is chosen before the data, never by the heterogeneity test (Borenstein et al. 2010). REML and "
    "Paule-Mandel estimate the between-study spread better than DerSimonian-Laird; Veroniki et al. 2016 favour "
    "Paule-Mandel for counts and averages and REML too for averages, and Langan et al. 2019 favour REML, the default "
    "of metafor and RevMan (Cochrane Handbook). Hartung-Knapp intervals miss the true effect much less often than "
    "normal ones when studies are few (IntHout, Ioannidis & Borm 2014); here they are never narrower than the normal "
    "ones (Röver, Knapp & Friede 2015). Prediction intervals say how much true effects "
    "differ (Riley, Higgins & Deeks 2011; IntHout et al. 2016); I-squared is the share of the spread that is "
    "beyond chance, not its size, and grows with the size of the studies (Rücker et al. 2008). "
    "Funnel tests need 10 studies (Sterne et al. 2011); Peters' test was developed for odds ratios (Peters et al. 2006), and trim-and-fill "
    "(Duval & Tweedie 2000) performs poorly under heterogeneity, although it is less biased than the usual models when publication bias is "
    "there, so Peters et al. 2007 advise it as a sensitivity analysis: it is printed as a "
    "what-if only. With rare events, inverse-variance "
    "methods with a 0.5 correction are biased and Mantel-Haenszel or Peto do better (Bradburn et al. 2007), which "
    "test_method= gives.",
    ("cochrane10", "borenstein2010", "veroniki2016", "langan2019", "inthout2014", "rover2015", "riley2011",
     "inthout2016", "higgins2009", "sterne2011", "peters2006", "peters2007", "egger1997", "duval2000", "deeks2002",
     "hedges1981", "viechtbauer2010", "hartung2001", "hedges1999", "sweeting2004", "bradburn2007", "rucker2008"),
    "P1",
    "Fewer than 2 studies, impossible values (events above the count, an estimate outside its interval ...) and "
    "mixed input routes are refused; notes below 5 studies (the spread is hard to estimate), without a prediction "
    "interval below 3, and 'too few studies (under 10)' for small-study effects, which are 'not proof of "
    "publication bias'; empty cells get 1/2 added (metafor's default, which can pull small studies towards no "
    "effect: Sweeting et al. 2004), with a note. There is no note yet for rare events.")
BASIS["table.combine_studies estimates="] = _b(
    "A column with 'ratio' (or OR, HR, RR ...) in its name is combined on the log scale; each estimate and its "
    "interval become a log ratio and its variance (metafor conv.wald()), and the result is shown back as a ratio.",
    "estimates_are_ratios= decides otherwise; standard_errors= instead of intervals.",
    "Ratios are combined on the log scale, where their sampling distribution is close to normal (Cochrane "
    "Handbook, chapter 10).",
    ("cochrane10", "viechtbauer2010"), "P1", "Interval columns that cannot be found are refused, with the names "
    "expected.")
BASIS["table.combine_studies test_method="] = _b(
    "With test_method=\"dersimonian-laird\": the moment estimator of the between-study spread (metafor \"DL\"); "
    "\"paule-mandel\" is \"PM\"; \"common effect\" is \"EE\".",
    "Leave test_method= out for REML.",
    "DerSimonian-Laird is the classic estimator of older meta-analyses (DerSimonian & Laird 1986) but "
    "underestimates the spread (Veroniki et al. 2016). Paule-Mandel (Paule & Mandel 1982) is recommended for "
    "binary and continuous data by Veroniki et al. 2016; Langan et al. 2019 prefer REML and found Paule-Mandel "
    "biased upward when study sizes differ widely.",
    ("dersimonian1986", "paule1982", "veroniki2016", "langan2019"), "P2",
    "When REML does not converge, the refusal names Paule-Mandel and DerSimonian-Laird.")
BASIS["table.combine_studies test_method=\"common effect\""] = _b(
    "With test_method=\"common effect\": one effect shared by every study (metafor \"EE\"), each study weighted by 1 / "
    "its variance, with the normal interval; no between-study spread and no prediction interval.",
    "Leave test_method= out for random effects (REML).",
    "A common-effect (fixed-effect) model assumes one true effect behind every study, so its answer is that shared "
    "effect; a random-effects model assumes the true effects differ and estimates their average (Borenstein et al. "
    "2010). The model is chosen before the data, never by the heterogeneity test (Borenstein et al. 2010; Cochrane "
    "Handbook, chapter 10).",
    ("borenstein2010", "cochrane10"), "P2",
    "The printout says that it gives no prediction interval and no between-study spread; interval_by=\"Hartung-Knapp\" "
    "with it is refused.")
BASIS["table.combine_studies test_method=\"mantel-haenszel\""] = _b(
    "Mantel-Haenszel weights, a common-effect method: no between-study spread and no prediction interval.",
    "Leave test_method= out for random effects.",
    "Mantel & Haenszel 1959; a common-effect method assumes every study measures the same effect, which the "
    "printout says.",
    ("mantel1959", "cochrane10"), "P3", "Counts or rates only; no meta-regression; no trim-and-fill.", "convention")
BASIS["table.combine_studies test_method=\"peto\""] = _b(
    "Peto's one-step odds ratio, a common-effect method; it gives odds ratios only.",
    "Leave test_method= out for random effects.",
    "Peto's method is the least biased for rare events with balanced groups (Bradburn et al. 2007; the Cochrane "
    "Handbook), but biased when effects are large (Yusuf et al. 1985 for the method).",
    ("yusuf1985", "bradburn2007", "cochrane10"), "P2", "Counts only; other show= values are refused.")
BASIS["table.combine_studies interval_by="] = _b(
    "With interval_by=\"normal\": the normal (z) interval and p-value of older meta-analyses.",
    "Leave it out for Hartung-Knapp.",
    "The normal interval is too narrow with few studies (IntHout, Ioannidis & Borm 2014; Partlett & Riley 2017), "
    "so it is offered for comparison with older papers only. With very few studies (2 to 4) the Hartung-Knapp "
    "interval is honest but very wide, so the test has very low power (Bender et al. 2018).",
    ("inthout2014", "partlett2017", "bender2018"), "P2", "Hartung-Knapp with a common-effect method is refused.")
BASIS["table.combine_studies for_each_group_in="] = _b(
    "Each subgroup its own random-effects model with its own between-study spread; the test of subgroup "
    "difference compares the subgroup estimates (a common-effect meta-regression), as RevMan and R meta do.",
    "using= for a meta-regression.",
    "Separate spreads per subgroup follow RevMan and R meta (tau.common = FALSE); Borenstein & Higgins 2013 discuss "
    "both and advise one pooled spread when subgroups have few studies. Subgroups must be compared with the test of "
    "difference, not by which subgroup's interval leaves out no effect (Sun et al. 2010).",
    ("borenstein2013", "sun2010", "cochrane10"), "P3",
    "Subgroups with no informative study are dropped (note); fewer than 5 studies in a subgroup get a note.",
    "convention")
BASIS["table.combine_studies using="] = _b(
    "A meta-regression with the default estimator and Hartung-Knapp intervals; R squared says how much of the "
    "between-study spread the columns account for.",
    "interval_by=\"normal\".",
    "Knapp & Hartung 2003 give the test for meta-regression; Thompson & Higgins 2002 warn that few studies make "
    "chance links likely and that the link is between studies, not within them.",
    ("knapp2003", "thompson2002"), "P2", "Number columns only; fewer than 10 studies per column get a note.")
BASIS["draw_forest_plot"] = _b(
    "Ratios on a log scale with the line of no effect at 1, other effects on a plain scale with the line at 0; "
    "on combine_studies results, squares sized by weight, diamonds for the combined effects and a line for the "
    "prediction interval.",
    "log_scale=, line_at=, size=.",
    "A log scale makes a ratio of 2 and of 0.5 the same distance from 1 (Lewis & Clarke 2001; Cochrane Handbook).",
    ("lewis2001", "cochrane10"), "P2", "With several interval levels, the first is drawn and a note names the rest.")
BASIS["draw_funnel_plot"] = _b(
    "Each study against its standard error (0 at the top), the combined effect of combine_studies as the line, "
    "and pseudo 95 % limits; ratios on a log scale.",
    "There are no options for the limits.",
    "Sterne & Egger 2001 recommend the standard error on the vertical axis; the printout says asymmetry is not "
    "proof of publication bias (Sterne et al. 2011).",
    ("sterne2001", "sterne2011"), "P1",
    "Refused for correlations (their standard error is on Fisher's z scale), meta-regressions and fewer than 3 "
    "studies.")

# ---- Planning a study (power)
BASIS["sdata.find_how_many_needed"] = _b(
    "80 % power, significance 0.05, two-sided, two groups of equal size; the two-sample t-test formula (as R "
    "power.t.test(), counting only the right direction for a two-sided test); the answer rounded up. Three or "
    "more groups: one-way ANOVA (Cohen's f); counts: chi-square (Cohen's w), or two percents (R power.prop.test).",
    "power=, significance=, sides=, groups=, for_test=, percents=, same_within=, interval_width=, based_on=, "
    "using=, outcome=, test_method=, in_clusters_of=, drawing_from=.",
    "80 % power at a two-sided 5 % level is the convention of Cohen 1988 and G*Power (Faul et al. 2009); two-sided "
    "tests are the regulatory norm (ICH E9). The effect to plan for is the smallest that matters (Lenth 2001), "
    "never the one a finished study found (Hoenig & Heisey 2001).",
    ("cohen1988", "faul2009", "ich_e9", "lenth2001", "hoenig2001"), "P1",
    "Power not above the significance, effects of 0, and one-sided F and chi-square tests are refused; notes for "
    "the equal-spread formula (Welch in the test) and for no Yates correction.")
BASIS["sdata.find_chance_of_finding"] = _b(
    "Significance 0.05, two-sided, as R power.t.test() (strict = FALSE).",
    "As find_how_many_needed.",
    "As find_how_many_needed (Cohen 1988; ICH E9).", ("cohen1988", "ich_e9"), "P1",
    "values_per_group= is required; a note when the power is below 80 %.")
BASIS["sdata.find_how_many_needed interval_width="] = _b(
    "The Wilson interval, named explicitly (R presize::prec_prop(method = \"wilson\")); for an average "
    "presize::prec_mean.",
    "There is no other interval here.",
    "Wilson's interval keeps its coverage better than the Wald interval (Brown, Cai & DasGupta 2001); presize's "
    "own method= is a list of four and warns when none is chosen (Haynes et al. 2021).",
    ("brown2001", "haynes2021"), "P2", "spread= is required for an average; with percents=, a width under 1 is "
    "refused with both readings (percentage points, or a share as presize's conf.width).")
BASIS["sdata.find_how_many_needed for_test="] = _b(
    "For for_test=\"compare_survival\": the events needed by Schoenfeld's formula for the log-rank test (R "
    "gsDesign::nEvents()), then the people from the share expected to have the event.",
    "test_method=\"freedman\".",
    "Survival power depends on the number of events, not of people (Schoenfeld 1983; Hsieh & Lavori 2000), so the "
    "events are printed first.",
    ("schoenfeld1983", "hsieh2000"), "P2",
    "A hazard ratio of 1 or below 0 is refused; the printout says it assumes proportional hazards and plans no "
    "recruitment time or drop-out.")
BASIS["sdata.find_how_many_needed test_method="] = _b(
    "With test_method=\"freedman\": Freedman's (1982) formula, two groups of the same size.",
    "Leave test_method= out for Schoenfeld's formula.",
    "Freedman 1982 is the other classic log-rank formula; it gives slightly larger numbers than Schoenfeld's.",
    ("freedman1982", "powersurvepi"), "P3", "Needs percents=.", "convention")
BASIS["sdata.find_how_many_needed using="] = _b(
    "Regression power on Cohen's f squared, statsmodels FTestPowerF2 (as R pwr::pwr.f2.test()); the rows are "
    "the denominator degrees of freedom plus the columns plus 1.",
    "for_test=\"compare_models\" with against=.",
    "Cohen 1988, chapter 9; the newer statsmodels class names the degrees of freedom the right way round.",
    ("cohen1988", "faul2009"), "P3", "One-sided tests are refused; each name counts as 1 degree of freedom, with "
    "a note.", "convention")
BASIS["sdata.find_how_many_needed outcome="] = _b(
    "For outcome=\"yes or no\": Demidenko's (2007) formula with the variance correction (R pwrss), one bell-shaped "
    "column, the odds ratio per standard deviation.",
    "by_running= on find_chance_of_finding for several columns.",
    "Demidenko's formula is more general than that of Hsieh, Bloch & Larsen 1998 and usually more accurate (Faul et "
    "al. 2023, the G*Power manual, chapter 29); with the variance correction it gives G*Power's answer (337 in the "
    "manual's example).",
    ("demidenko2007", "hsieh1998", "faul2009", "gpower_manual"), "P2", "Several columns are refused.")
BASIS["sdata.find_how_many_needed in_clusters_of="] = _b(
    "The independent number times the design effect 1 + (m - 1) x ICC, rounded up, then whole clusters.",
    "alike_within_clusters= the ICC.",
    "The design effect is the standard allowance for clustering (Donner, Birkett & Buck 1981; CONSORT for cluster "
    "trials, Campbell et al. 2012); unequal cluster sizes need more (Eldridge, Ashby & Kerry 2006), which a note "
    "says.",
    ("donner1981", "campbell2012", "eldridge2006"), "P1",
    "An ICC outside 0 to 1 and clusters below 2 are refused; fewer than 10 clusters get a note.")
BASIS["sdata.find_how_many_needed based_on="] = _b(
    "Power by simulation with the very test compare_averages_of(based_on=\"ranks\") runs (Mann-Whitney), 10000 "
    "tries (seed 1), normal data shifted by the effect; the smallest number that reaches the power.",
    "tries=, with_seed=, drawing_from=.",
    "Simulation is the general answer when no formula fits the test that will be run (Arnold et al. 2011); the "
    "rank-test formulas need a chance such as P(X < Y), for which you must first choose a value (Noether 1987). SciPy's own significance default is "
    "0.01, so simplydata passes its own.",
    ("arnold2011", "noether1987"), "P2", "Two-sided only; the answer moves a little with the seed, which is said.")
BASIS["sdata.find_how_many_needed same_within="] = _b(
    "Power of the TOST equivalence test (R TOSTER::power_t_TOST()), assuming a true difference of 0 unless "
    "difference= says otherwise.",
    "difference=.",
    "Equivalence must be planned with its own test (Schuirmann 1987; Lakens 2017). A true difference of 0 is the "
    "most hopeful case; plan with difference= if you expect any difference.",
    ("schuirmann1987", "lakens2017"), "P2", "spread= is required; the difference must lie inside the margin.")
BASIS["sdata.find_chance_of_finding drawing_from="] = _b(
    "Seeded simulation (seed 1, 10000 tries, drawn 1000 at a time) with the test compare_averages_of runs: "
    "Welch's t-test (based_on=\"ranks\" gives Mann-Whitney).",
    "tries=, with_seed=.",
    "Simulation answers the power of the test actually run for the distributions you expect (Arnold et al. 2011); "
    "the seed makes the answer repeat and the Monte Carlo interval is printed.",
    ("arnold2011",), "P2", "Distribution objects only; effect options are refused with it.")
BASIS["sdata.find_chance_of_finding by_running="] = _b(
    "Your function, run once per seed (1, 2, ... 500 by default); the p-values below significance= are counted.",
    "tries=, with_seed=.",
    "Simulation of any study design (Arnold et al. 2011); the seeds make the answer repeat.",
    ("arnold2011",), "P2", "A function that gives a different p for the same seed, or p outside 0 to 1, is refused.")

# ---- Smoothing and trend
BASIS["table.add_smoothed_column"] = _b(
    "A centred moving average of 5 readings, the ends left empty (as R stats::filter(x, rep(1/5, 5), sides = 2)).",
    "test_method=\"median\", \"savitzky-golay\", \"exponential\", \"gaussian\", \"lowess\", \"loess\", \"spline\", "
    "\"whittaker\", \"wiener\"; window=, ends=.",
    "The moving average is the simplest smoother and repeats R exactly; the window of 5 is a starting value, not a "
    "published rule. The other methods keep their packages' defaults (Savitzky & Golay 1964; Cleveland 1979); the "
    "running median and its end rule are Tukey's (1977), as R runmed().",
    ("savitzky1964", "cleveland1979", "tukey1977"), "P5",
    "Even or too large windows are refused; empty cells and uneven spacing are refused for window methods.",
    "starting value")
BASIS["nums.smooth"] = _b(
    "A centred moving average of 5 numbers, the ends left empty.", "As table.add_smoothed_column.",
    "As table.add_smoothed_column.", (), "P5", "As table.add_smoothed_column.", "starting value")
BASIS["nums.remove_trend"] = _b(
    "Removes a least-squares straight line (SciPy detrend, as residuals(lm(x ~ seq_along(x)))).",
    "test_method=\"average\"; breaks= (separate lines per piece, as SciPy).",
    "A straight line is the simplest trend; the help says that MATLAB and R pracma join the pieces, SciPy does not. "
    "Detrending first changes what autocorrelations and spectra show (Shumway & Stoffer 2017).",
    ("shumway2017",), "P3", "Empty values and fewer than 3 numbers are refused.", "convention")
BASIS["table.find_trend_of"] = _b(
    "Sen's slope with its 95 % interval and the Mann-Kendall test with continuity correction (R trend); with "
    "repeats_every=, the seasonal Mann-Kendall test and seasonal Sen slope.",
    "repeats_every=.",
    "Sen's slope and the Mann-Kendall test need no bell shape and resist outliers (Sen 1968; Mann 1945); the "
    "seasonal form compares the same season across years (Hirsch, Slack & Smith 1982). The test assumes "
    "independent readings; autocorrelation inflates its false alarms (Hamed & Rao 1998; Yue et al. 2002). "
    "simplydata checks for it but does not offer the modified test.",
    ("sen1968", "mann1945", "hirsch1982", "hamed1998", "yue2002"), "P2",
    "Fewer than 4 readings are refused; without R only the slope is given, with a note. Without repeats_every= the "
    "readings left after Sen's line are tested for lag-1 autocorrelation (statsmodels acf and Ljung-Box at lag 1, "
    "lag 1 being the reading before); when it is positive with p < 0.05 a note says the p-value is too small and "
    "names the modified test (R modifiedmk). With "
    "repeats_every= the method line says independence is assumed, not checked.")
BASIS["table.add_trend_and_season"] = _b(
    "STL (season and trend by loess) with a season window of 7, as R stl(s.window = 7), not robust.",
    "season_window=\"fixed\" or another odd number; robust=True; test_method=\"moving averages\" (R decompose) or "
    "\"straight line\".",
    "STL handles any season length and resists outliers when robust (Cleveland et al. 1990). R stl() has no "
    "default season window; 7 is simplydata's starting value.",
    ("cleveland1990",), "P5", "Fewer than 2 full cycles and even or small windows are refused.", "starting value")
BASIS["table.find_autocorrelation_of"] = _b(
    "The autocorrelation up to 10 x log10(n) rows back (as R acf()), the white-noise band +-1.96 / sqrt(n), and "
    "the Ljung-Box test.",
    "show=\"partial\" or \"covariance\"; band=\"bartlett\"; rows_back=.",
    "These are R acf()'s defaults; the Bartlett band (Bartlett 1946) widens with the lag for moving-average "
    "processes; the Ljung-Box test checks many lags at once (Ljung & Box 1978).",
    ("bartlett1946", "ljung1978"), "P3", "Fewer than 4 readings, a constant series and uneven spacing are refused.",
    "convention")
BASIS["table.check_steady_over_time"] = _b(
    "Steady around one level: the ADF test with a constant only (R urca::ur.df(type = \"drift\"), MacKinnon's "
    "p-value from urca::punitroot()) and the KPSS test of a steady level (tseries::kpss.test(null = \"Level\")), "
    "read together.",
    "test_method=\"adf\" or \"kpss\"; around=\"straight line\": tseries::adf.test() (constant and trend) and "
    "kpss.test(null = \"Trend\").",
    "The two tests have opposite null hypotheses, so reading them together separates 'steady', 'wanders' and "
    "'cannot tell' (Dickey & Fuller 1979; Kwiatkowski et al. 1992); that only works when both ask the same "
    "question, so the ADF regression follows around= (tseries::adf.test always includes a trend, which would pass a "
    "steadily rising series as steady around a level). tseries has no constant-only ADF test, so that one is "
    "urca's, with MacKinnon's (1996) response-surface p-value. The rows back make it the augmented test of Said & "
    "Dickey (1984).",
    ("dickey1979", "said1984", "kwiatkowski1992", "mackinnon1996"), "P3",
    "Fewer than 10 readings are refused; needs R; the printout says which question both tests ask.", "convention")
BASIS["table.find_change_points_in"] = _b(
    "Changes in the average by PELT with the MBIC penalty (R changepoint::cpt.mean(method = \"PELT\")), after "
    "dividing by the noise estimated as the median absolute deviation of neighbouring differences / sqrt(2).",
    "change=\"average and spread\"; penalty=\"bic\", \"aic\", \"hannan-quinn\".",
    "PELT finds the best set of changes exactly and fast (Killick, Fearnhead & Eckley 2012); cpt.mean's own default "
    "method finds at most one change. MBIC is changepoint's default penalty (Zhang & Siegmund 2007). cpt.mean "
    "assumes a noise of 1, so simplydata scales by a robust difference-based noise estimate (in the spirit of Hall, "
    "Kay & Titterington 1990), its own step, said in the method line.",
    ("killick2012", "zhang2007", "killick2014", "hall1990"), "P2",
    "Fewer than 4 readings and readings that do not vary are refused.")
BASIS['table.find_change_points_in based_on="ranks"'] = _b(
    "Pettitt's rank test for one change in level (R trend::pettitt.test()), with the change after the reading where "
    "the Mann-Whitney statistic of the split is largest, and its approximate p-value.",
    "Leave out based_on= for the PELT search (Killick & Eckley 2014), which finds several changes but gives no "
    "p-value.",
    "Pettitt 1979 built the test from the Mann-Whitney statistic of every split, so it needs no bell shape; its "
    "p-value is an approximation, good below 0.5, which the printout says. It finds one change only, which the "
    "printout says too. On the Nile's yearly flow it finds the drop after 1898 that Cobb 1978 studied.",
    ("pettitt1979", "killick2014", "cobb1978"), "P3",
    "Refused with penalty= and change=\"average and spread\"; fewer than 4 readings and readings that do not vary "
    "are refused; a note when more than half the readings share their value with another (ties weaken the ranks); "
    "when the statistic is as large at several places, the printout names them and shows the first.", "convention")

# ---- Forecasts
BASIS["table.forecast"] = _b(
    "Holt-Winters exponential smoothing (R HoltWinters()) with an undamped trend, and a season added when "
    "repeats_every= is given; 12 steps ahead with 95 % intervals; a Ljung-Box check of the residuals.",
    "test_method=\"last value\", \"same season last time\", \"average\", \"straight on\", \"arima\" (order= "
    "three numbers, or \"automatic\": R auto.arima), \"season removed first\" (R stlf); trend=\"automatic\", "
    "season=\"automatic\" (R ets chooses the form); steps_ahead=, interval=, trend=False, season=\"multiplied\".",
    "Holt-Winters is the classic exponential smoothing (Winters 1960). The evidence favours other defaults: modern "
    "practice chooses among exponential smoothing models by AICc (Hyndman et al. 2002; Hyndman & Athanasopoulos "
    "2021), and damped trends usually forecast better than straight ones (Gardner & McKenzie 1985); simplydata "
    "offers both through trend=\"automatic\" and season=\"automatic\" (R ets, by AICc, damped trends tried), but "
    "keeps Holt-Winters as the default. The residual check uses the lag rule of Hyndman & Athanasopoulos, with the "
    "degrees of freedom forecast::checkresiduals takes off (every ets value, the ARIMA estimates, none for "
    "HoltWinters), named in the printout, so the p-values of two methods are not on one footing. Prediction "
    "intervals take the model as known, so they are usually too narrow (Chatfield 1993).",
    ("winters1960", "hyndman2002", "hyndman2008", "fpp3", "gardner1985", "ljung1978", "chatfield1993"), "P3",
    "A season needs 2 full cycles; ARIMA orders are chosen only when asked (order=\"automatic\"), and the order "
    "chosen is printed; residuals that still hold a pattern get a note.", "convention")
BASIS["nums.forecast"] = _b(
    "As table.forecast.", "As table.forecast.", "As table.forecast.", ("winters1960", "fpp3"), "P3",
    "As table.forecast.", "convention")
BASIS["table.compare_forecasts_for"] = _b(
    "The last 12 readings held back; last value, same season last time (or the average), straight on and "
    "exponential smoothing compared by MASE.",
    "test_method=, check_on_last=.",
    "MASE compares forecasts across series and is defined even with zeros (Hyndman & Koehler 2006). It divides by "
    "the one-step error of the simple forecast within the fitted readings, so below 1 is not the same as beating "
    "the simple forecast on the held-back readings; the printout says so.",
    ("hyndman2006", "fpp3"), "P2", "At least 2 methods; ARIMA needs order= (three numbers, or \"automatic\").")

# ---- Cycles and filters
BASIS["table.find_spectrum_of"] = _b(
    "The raw periodogram (no taper, mean removed), scaled so the powers add up to the variance (simplydata's "
    "choice of scaling); the 3 strongest peaks named.",
    "test_method=\"welch\" (averaged pieces of 256 readings, Hann window), \"lomb-scargle\" (uneven times); show=.",
    "The periodogram shows every frequency the data allow; its values scatter widely and do not settle with more "
    "data, which Welch's averaged periodogram reduces (Welch 1967), so test_method=\"welch\" is offered. Uneven "
    "times take the Lomb-Scargle periodogram (Lomb 1976; Scargle 1982).",
    ("welch1967", "lomb1976", "scargle1982"), "P3", "Fewer than 4 readings, empty cells and uneven spacing are refused (Lomb-Scargle takes "
    "uneven times).", "convention")
BASIS["nums.find_spectrum"] = _b(
    "As table.find_spectrum_of.", "As table.find_spectrum_of.", "As table.find_spectrum_of.", ("welch1967",), "P3",
    "As table.find_spectrum_of.", "convention")
BASIS["table.add_filtered_column"] = _b(
    "A Butterworth filter of order 4, run forwards and backwards (zero phase, SciPy sosfiltfilt), the ends padded "
    "by odd reflection (SciPy's default).",
    "test_method=\"chebyshev\", \"chebyshev 2\", \"elliptic\", \"bessel\"; steepness=; both_ways=False; "
    "remove_at=.",
    "The Butterworth filter has no ripple in the band kept; running it both ways removes the shift in time. The "
    "ends are handled by SciPy's padding (Gustafsson 1996 gives another way to start the filter). Order 4 is a "
    "common engineering starting value, not a published rule.",
    ("gustafsson1996",), "P5", "Frequencies outside (0, Nyquist), steepness outside 1 to 20 and too few readings "
    "for two-way filtering are refused.", "starting value")
BASIS["sdata.frequency_filter"] = _b(
    "A Butterworth filter of order 4 run both ways, as table.add_filtered_column.", "As table.add_filtered_column.",
    "As table.add_filtered_column.", ("gustafsson1996",), "P5", "As table.add_filtered_column.", "starting value")
BASIS["table.find_each_peak_that"] = _b(
    "Every local maximum (SciPy signal.find_peaks() with no thresholds unless you give them); flat tops counted once; the "
    "prominence and the width at half prominence of each.",
    "is_at_least=, apart=, stands_out_by=, wide_at_least=.",
    "No threshold is a neutral start: which peaks matter is your question, and the conditions say it in words. "
    "These are SciPy's defaults.",
    (), "P3", "Empty cells are never peaks; apart= and wide_at_least= need even spacing.", "convention")

# ---- Twins: the same choice on the numbers words and the chart words
BASIS["nums.find_standard_deviation"] = _b(
    "The sample standard deviation, dividing by n - 1, empty values skipped.",
    "There is no other kind here.",
    "As table.find_standard_deviation_of: the n - 1 form of the GUM, R and pandas (NumPy's own default divides by "
    "n).",
    ("gum2008",), "P1", "Fewer than 2 values give an empty answer, with a note.")
BASIS["nums.find_percentile"] = _b(
    "Linear interpolation (R quantile(type = 7)), empty values skipped.",
    "table.find_percentile_of(test_method=) for the other types.",
    "As table.find_percentile_of (Hyndman & Fan 1996).", ("hyndman1996",), "P3", "", "convention")
BASIS["table.add_rank_column"] = _b(
    "Rank 1 for the biggest value; ties share the lowest rank (1, 2, 2, 4), as in sports.",
    "biggest_first=False.",
    "A ranking for reading, not a statistical method; rank tests rank the data themselves (average ranks for "
    "ties).",
    (), "P5", "", "starting value")
BASIS["table.add_missing_dates every="] = _b(
    "Without every=, the most common step between the dates (snapped to months, quarters or years when close), "
    "printed.",
    "every= the step.",
    "Data preparation, not a statistical method: the step found is always printed so it can be checked.",
    (), "P5", "Dates with no nameable step are refused.", "starting value")
BASIS["nums.find_autocorrelation"] = _b(
    "As table.find_autocorrelation_of: 10 x log10(n) rows back, the white-noise band, Ljung-Box.",
    "show=, band=, rows_back=.", "As table.find_autocorrelation_of.", ("bartlett1946", "ljung1978"), "P3",
    "As table.find_autocorrelation_of.", "convention")
BASIS["draw_autocorrelation_bars"] = _b(
    "As table.find_autocorrelation_of, drawn with the dashed white-noise band of R plot(acf()).",
    "show=, band=\"bartlett\", rows_back=.", "As table.find_autocorrelation_of.", ("bartlett1946",), "P3",
    "As table.find_autocorrelation_of.", "convention")
BASIS["draw_cross_correlation_bars"] = _b(
    "The cross-correlation of two columns (as R ccf(), with the lag sign turned round) for 10 rows back each way, "
    "with the band +-1.96 / sqrt(n).",
    "rows_back=. table.find_correlation_between(rows_back=) uses R's 10 x log10(n) instead.",
    "These are R ccf()'s band and a fixed starting number of lags; the printout says a correlation does not show "
    "that one thing causes the other. Shared trends give high bars at many shifts (Shumway & Stoffer 2017).",
    ("shumway2017",), "P5", "Exactly two columns, filled and evenly spaced.", "starting value")
BASIS["draw_trend_and_season"] = _b(
    "The same STL decomposition.", "test_method=, repeats_every=.", "As table.add_trend_and_season (Cleveland "
    "et al. 1990).", ("cleveland1990",), "P5", "As table.add_trend_and_season.", "starting value")
BASIS["draw_forecast"] = _b(
    "Holt-Winters exponential smoothing as table.forecast, 12 steps ahead, the 95 % interval as a band.",
    "As table.forecast.", "As table.forecast.", ("winters1960", "fpp3"), "P3", "As table.forecast.", "convention")
BASIS["draw_spectrum"] = _b(
    "The periodogram as table.find_spectrum_of, on a log scale, the 3 strongest peaks labelled.",
    "test_method=\"welch\", show=, log_scale=False.", "As table.find_spectrum_of (Welch 1967 for the averaged form).",
    ("welch1967",), "P3", "As table.find_spectrum_of.", "convention")
BASIS["draw_spectrum_over_time"] = _b(
    "Pieces of 256 readings with a Hann window and half overlap (SciPy spectrogram), in decibels.",
    "window=, window_shape=.",
    "Overlapping pieces, each with a window, are the way of Welch 1967, and SciPy's spectrogram does the same; 256 "
    "is a starting value that trades time against frequency detail.",
    ("welch1967",), "P5", "", "starting value")
BASIS["nums.keep_each_frequency_that"] = _b(
    "A Butterworth filter of order 4, run both ways, as table.add_filtered_column.", "As table.add_filtered_column.",
    "As table.add_filtered_column.", ("gustafsson1996",), "P5", "As table.add_filtered_column.", "starting value")
BASIS["nums.remove_each_frequency_that"] = _b(
    "A Butterworth filter of order 4, run both ways; is_equal_to= removes one frequency with a notch filter.",
    "As table.add_filtered_column; and_multiples=True for a notch at each multiple (SciPy iirnotch each; the "
    "average stays).",
    "As table.add_filtered_column.", ("gustafsson1996",), "P5", "As table.add_filtered_column.", "starting value")
BASIS["nums.find_each_peak_that"] = _b(
    "Every local maximum, as table.find_each_peak_that.", "As table.find_each_peak_that.",
    "As table.find_each_peak_that.", (), "P3", "", "convention")
BASIS["draw_peak_dots"] = _b(
    "Every local maximum marked, as table.find_each_peak_that.", "is_at_least=, apart=, stands_out_by=, dips=.",
    "As table.find_each_peak_that.", (), "P3", "", "convention")
BASIS["table.compare_each_pair_of matched_by="] = _b(
    "Paired t-tests (or Wilcoxon signed-rank with based_on=\"ranks\") for each pair, Holm's adjustment (as R "
    "pairwise.t.test(paired = TRUE)).",
    "based_on=\"ranks\"; after Friedman's test test_method=\"nemenyi\" or \"conover\".",
    "As table.compare_each_pair_of: Holm's method (Holm 1979).", ("holm1979",), "P2",
    "Subjects not measured in every group are dropped (note); duplicate subject-group rows are refused.")

# ---- Communities and resistomes (S3c-1)
BASIS["table.add_diversity_columns"] = _b(
    "Richness, Shannon with the natural log (as vegan, base e) and Simpson as 1 - the sum of squared shares (the "
    "Gini-Simpson index: the chance that two counts drawn at random are of different kinds).",
    "show=\"inverse simpson\", \"chao1\", \"evenness\", \"hill numbers\"; at_total_count= for rarefaction.",
    "These are vegan's definitions: Shannon's entropy (Shannon 1948) with the natural log, and 1 - the sum of squared "
    "shares, the Gini-Simpson form of Simpson's concentration (Simpson 1949 defined the concentration itself, drawing "
    "without replacement). The printout names the log base because scikit-bio used base 2 before version 0.6.1. "
    "Indices are not diversities: a 10 % drop in Shannon is not a 10 % drop in diversity, so the printout also gives "
    "the number of equally common kinds (Jost 2006).",
    ("shannon1948", "simpson1949", "jost2006"), "P3",
    "Negative values are refused; a row of zeros gets empty cells and a note; when row totals differ more than "
    "two-fold, a note says richness depends on the number of counts and points to at_total_count=.", "convention")
BASIS["table.add_diversity_columns at_total_count="] = _b(
    "Rarefaction as the expected richness in a sample of that many counts (Hurlbert 1971, vegan rarefy()), not a "
    "random subsample, so the answer is the same every time.",
    "Leave it out for observed richness.",
    "The expected value (Hurlbert 1971) gives the same answer every time, where a random subsample would change from "
    "run to run; rarefying of any kind still discards the extra depth of deeper samples (McMurdie & Holmes 2014). "
    "Method comparisons prefer coverage-based standardisation for comparing richness (Chao & Jost 2012), which "
    "simplydata does not yet offer.",
    ("hurlbert1971", "mcmurdie2014", "chao2012"), "P3",
    "Non-whole numbers are refused (rarefaction needs raw counts); a row with fewer counts than asked gets an empty "
    "cell (vegan gives its observed richness), and the printout names it.", "convention")
BASIS["table.add_diversity_columns show=\"chao1\""] = _b(
    "The bias-corrected Chao1 with its standard error, as vegan::estimateR().",
    "show=\"richness\" for observed richness.",
    "Chao1 is a lower bound for the number of kinds, estimated from the kinds seen once or twice (Chao 1987); the "
    "bias-corrected form (Chao 2005) stays finite when no kind is seen twice. It is meaningless when singletons were "
    "removed (as some amplicon pipelines do), which simplydata does not check yet.",
    ("chao1987", "chao2005"), "P3", "Non-whole numbers are refused: Chao1 needs raw counts.", "convention")
BASIS["table.add_diversity_columns show=\"hill numbers\""] = _b(
    "Hill numbers of order 0, 1 and 2 (richness, exp(Shannon), inverse Simpson).",
    "show= the single indices.",
    "Hill numbers are numbers of equally common kinds, so a doubling means doubled diversity (Hill 1973a; Jost 2006); "
    "comparing samples still needs the same depth or coverage, especially for orders 0 and 1 (Chao et al. 2014).",
    ("hill1973", "jost2006", "chao2014"), "P2", "")
BASIS["draw_richness_curves"] = _b(
    "vegan's rarefaction curves (rarecurve()) for each row, about 50 points on the shortest curve, with a dotted "
    "line at the smallest row total.",
    "colour= to colour the rows by a group.",
    "Richness can only be compared at the same number of counts (Hurlbert 1971); the dotted line marks the largest "
    "such number. The curves are vegan's; 50 points is a starting value for a smooth curve. Coverage-based curves "
    "(Chao & Jost 2012) are not yet offered.",
    ("hurlbert1971", "chao2012"), "P3", "Non-whole numbers are refused.", "convention")
BASIS["table.add_log_ratio_columns"] = _b(
    "The centred log ratio (clr, R compositions::clr()); zeros, when there are any, replaced first by "
    "zCompositions' Bayesian-multiplicative method (GBM), with no column deleted.",
    "test_method=\"alr\" (against= the reference) or \"ilr\"; zeros_replaced_by=\"adding 1\".",
    "Counts that are shares of a total are compositional, and log ratios are the analysis that respects that "
    "(Aitchison 1982; Gloor et al. 2017). The Bayesian-multiplicative replacement estimates each zero from the data "
    "and keeps the ratios of the other parts (Martín-Fernández et al. 2015; Palarea-Albaladejo & Martín-Fernández "
    "2015). cmultRepl's own default deletes columns that are more than 80 % zeros with only a message; keeping them "
    "is simplydata's choice, and their log ratios then rest mostly on replaced values (Lubbe, Filzmoser & Templ 2021 "
    "compare replacements when zeros are many).",
    ("aitchison1982", "gloor2017", "martinfernandez2015", "palarea2015", "lubbe2021"), "P2",
    "Negative values, a single column and rows of zeros are refused; with the multiplicative replacement, non-whole "
    "numbers are refused; a column with fewer than 2 values above 0 is refused, with the line that merges it with "
    "others.")
BASIS['table.add_log_ratio_columns test_method="alr"'] = _b(
    "Each part over the part named in against= (R compositions::alr(ivar =)).",
    "test_method=\"clr\" (the default) or \"ilr\".",
    "The additive log ratio needs a reference part, which you name (Aitchison 1982).",
    ("aitchison1982",), "P3", "against= is required.", "convention")
BASIS['table.add_log_ratio_columns test_method="ilr"'] = _b(
    "Isometric log ratios with the default basis of R compositions::ilr().",
    "test_method=\"clr\" (the default).",
    "ilr coordinates depend on the basis chosen (Egozcue et al. 2003): another basis (scikit-bio's) gives other "
    "numbers but the same distances between rows, which the printout says.",
    ("egozcue2003",), "P3", "", "convention")
BASIS["table.add_log_ratio_columns zeros_replaced_by=\"adding 1\""] = _b(
    "1 added to every count before the logs (as vegan::decostand(pseudocount = 1)), only when there are zeros.",
    "Leave it out for the Bayesian-multiplicative replacement.",
    "A pseudocount is simple but the answer depends on the number added, which the printout says; model-based "
    "replacement does not have that problem (Martín-Fernández et al. 2015). The 1 is simplydata's value.",
    ("martinfernandez2015",), "P3", "Non-whole numbers are refused; ilr with adding 1 is refused.", "starting value")
BASIS["table.add_principal_coordinates"] = _b(
    "Classical scaling (PCoA) of the Bray-Curtis distances on the counts as given (R stats::cmdscale(eig = TRUE)), 2 "
    "axes, each turned so its value of largest size is positive; the share of the first axis and the running total, "
    "out of the positive eigenvalues.",
    "measure=, how_many=.",
    "Principal coordinates show any distance in a few axes (Gower 1966). Bray-Curtis is the convention for counts "
    "and held up well in simulated gradients (Faith et al. 1987); it is not a straight-line distance, so some "
    "eigenvalues are negative, and the printout says how many and how large. Turning the axes gives the same answer "
    "on every computer.",
    ("gower1966", "faith1987"), "P3", "Fewer than 3 rows are refused. " + _R_MEMORY.format(
        rows="4,564", per_pair=192, what="vegdist, cmdscale run once and wcmdscale"), "convention")
BASIS['table.add_principal_coordinates measure="aitchison"'] = _b(
    'Zeros replaced first (the Bayesian way of Martín-Fernández et al. 2015, "GBM"; no column deleted), then the '
    "Aitchison distance: the straight-line distance between the rows' clr log ratios.",
    "measure=\"bray-curtis\" (the default).",
    "The Aitchison distance is the distance of compositional data (Aitchison 1982; Gloor et al. 2017); vegan's "
    "vegdist refuses zeros for it, so simplydata replaces them as add_log_ratio_columns does.",
    ("aitchison1982", "gloor2017", "martinfernandez2015"), "P2", "As add_log_ratio_columns.")
BASIS['table.find_distances_between_rows measure="aitchison"'] = _b(
    'With measure="aitchison": zeros replaced first (the Bayesian way of Martín-Fernández et al. 2015, "GBM"; no '
    "column deleted), then the straight-line distance between the rows' clr log ratios.",
    "measure=\"bray-curtis\" (the default), \"euclidean\", \"manhattan\", \"jaccard\".",
    "As add_principal_coordinates(measure=\"aitchison\") (Aitchison 1982; Gloor et al. 2017).",
    ("aitchison1982", "gloor2017", "martinfernandez2015"), "P2", "As add_log_ratio_columns.")
BASIS["table.explain_profiles_of"] = _b(
    "Distance-based RDA on Bray-Curtis distances (vegan dbrda()), the same distance as compare_profiles_of; the "
    "adjusted R squared first; each column tested after all the others (by = \"margin\"); 999 permutations after "
    "set.seed(1).",
    "measure=, test_method=\"canonical correspondence\", allowing_for=, permutations=, with_seed=.",
    "db-RDA tests how columns explain differences in make-up on any distance (Legendre & Anderson 1999; vegan's "
    "dbrda follows McArdle & Anderson 2001, which keeps non-Euclidean distances without correction). The unadjusted "
    "R squared grows with every column, so the adjusted one is printed first (Peres-Neto et al. 2006). Each column "
    "is tested after all the others, so the order of using= does not matter; vegan's own default tests only the "
    "whole model, and by = \"terms\" would test in order. Marginal tests lose power when columns overlap and skip "
    "main effects that also appear in an interaction. Bray-Curtis and marginal tests are simplydata's choices.",
    ("legendre1999", "mcardle2001", "peresneto2006"), "P5",
    "More columns than rows - 2 are refused; collinear columns get a note. " + _R_MEMORY.format(
        rows="3,500", per_pair=320, what="vegdist, dbrda and its permutation tests"), "starting value")
BASIS["table.explain_profiles_of measure=\"hellinger\""] = _b(
    "RDA on the Hellinger-transformed counts (square roots of the shares), never on raw counts; each column tested "
    "after all the others.",
    "measure=\"bray-curtis\" (the default).",
    "Raw abundances give Euclidean-based RDA the problems of Euclidean distance; the Hellinger transformation reduces "
    "them, removing the double-zero problem and the dominance of abundant kinds (Legendre & Gallagher 2001).",
    ("legendre2001",), "P2", "")
BASIS['table.explain_profiles_of test_method="canonical correspondence"'] = _b(
    "CCA on the counts themselves (chi-square distances), so no measure=; its adjusted R squared from permutations "
    "(vegan), after set.seed.",
    "Leave test_method= out for db-RDA.",
    "Canonical correspondence analysis (ter Braak 1986) suits long gradients with unimodal responses.",
    ("terbraak1986",), "P3", "Rows that add up to 0 are refused.", "convention")
BASIS["table.explain_profiles_of allowing_for="] = _b(
    "A partial analysis: the column is taken into account first (vegan Condition()) and not tested.",
    "Leave it out for no conditioning.",
    "This is partial RDA, as used in variation partitioning (Peres-Neto et al. 2006); allowing_for= has the same "
    "meaning on the other words.",
    ("peresneto2006",), "P3", "", "convention")
BASIS["table.find_correlation_between_profiles"] = _b(
    "The Pearson Mantel correlation between the two sets of distances, 999 permutations after set.seed(1); second= "
    "with 3 or more columns of whole numbers from 0 is read as counts and gets measure=, other measurements get "
    "straight-line distances after each column is put on the same scale.",
    "test_method=\"procrustes\"; measure=, permutations=, with_seed=.",
    "The Mantel test is the classic comparison of two distance matrices. It answers a question about distances, not "
    "about the columns themselves, which the printout says, and it has low power (Legendre, Fortin & Borcard 2015); "
    "Peres-Neto & Jackson 2001 found Procrustes more powerful, which test_method= gives.",
    ("legendre2015", "peresneto2001"), "P3", "Different rows in the two sets and fewer than 5 rows are refused. "
    + _R_MEMORY.format(rows="5,000", per_pair=160, what="two sets of distances and mantel or protest"),
    "convention")
BASIS["table.find_correlation_between_profiles test_method=\"procrustes\""] = _b(
    "PROTEST on the first two principal coordinates of each set: the Procrustes correlation and its permutation "
    "p-value.",
    "Leave test_method= out for the Mantel test.",
    "Peres-Neto & Jackson 2001 found Procrustes analysis more powerful than the Mantel test for matching two data "
    "sets. Two axes per set is simplydata's starting value.",
    ("peresneto2001",), "P2", "As the Mantel test.")
BASIS["table.compare_profiles_of test_method=\"anosim\""] = _b(
    "Clarke's ANOSIM R from ranked distances, 999 permutations after set.seed(1), with the spread check "
    "(betadisper).",
    "Leave test_method= out for PERMANOVA.",
    "ANOSIM is Clarke's rank-based test (Clarke 1993). It mixes a difference in spread with a "
    "difference in place, more so than PERMANOVA (Anderson & Walsh 2013), so the spread check is printed (Anderson 2006).",
    ("clarke1993", "anderson2013", "anderson2006"), "P3", "As compare_profiles_of (" + _R_MEMORY.format(
        rows="3,200", per_pair=384, what="vegdist, anosim, betadisper and permutest").rstrip(".") + ").",
    "convention")
BASIS['table.compare_profiles_of show="contributions"'] = _b(
    "SIMPER: each column's average contribution to the Bray-Curtis difference between each pair of groups, with "
    "its permutation p-value from permutations= shuffles (999, vegan::simper's own default; seed 1).",
    "Leave show= out for the test.",
    "SIMPER ranks columns with large and variable counts high even when they do not differ, and its p-values "
    "mislead (Warton, Wright & Wang 2012); the table is a description, which the printout says. The p-values are "
    "given because vegan gives them by default and permutations= must never be dropped without a word.",
    ("warton2012",), "P2", "R's working memory is checked before R starts: vegan::simper keeps each column's "
    "contribution for each pair of rows from two different groups, 256 bytes a pair plus 48 bytes a pair and column; "
    "above 2 GB for one word (simplydata's own limit) it is refused with a sentence that suggests fewer "
    "rows from each group or fewer columns.")
BASIS['table.compare_profiles_of measure="aitchison"'] = _b(
    "Zeros replaced (GBM, no column deleted), then the Aitchison distance.",
    "measure=\"bray-curtis\" (the default).",
    "As add_principal_coordinates(measure=\"aitchison\") (Aitchison 1982; Gloor et al. 2017).",
    ("aitchison1982", "gloor2017"), "P2", "As add_log_ratio_columns.")
BASIS["table.add_clusters how_many=\"automatic\""] = _b(
    "Average linkage on the distances, and the number of clusters (2 to 10) with the largest average silhouette "
    "width (R cluster::silhouette); on a tie, the fewer clusters.",
    "how_many= a number.",
    "Choosing the number by the largest average silhouette is a common rule (Rousseeuw 1987; Kaufman & Rousseeuw "
    "1990). It is not chosen for having won a comparison: the well-known study of 30 such rules (Milligan & Cooper "
    "1985) is older than the silhouette. 2 to 10 and "
    "'fewer on a tie' are simplydata's starting values. Average linkage is chosen for Bray-Curtis distances, because "
    "Ward's method assumes straight-line distances (Ward 1963).",
    ("rousseeuw1987", "kaufman1990", "milligan1985", "ward1963"), "P5", "Fewer than 4 rows are refused. Above about "
    "9,100 rows (the silhouette widths, 48 bytes a pair of rows in R) it is refused before R starts, with a sentence "
    "that suggests how_many= a number or fewer rows (simplydata's own limit).",
    "starting value")
BASIS["table.add_clusters measure="] = _b(
    "The counts as they are (no rescaling) for Bray-Curtis distances, with average linkage (Ward is refused with "
    "it), the same as draw_cluster_tree.",
    "linkage=\"complete\" or \"single\"; measure=\"euclidean\".",
    "Ward's method minimises squared Euclidean distances (Ward 1963), so it does not fit Bray-Curtis itself; average "
    "linkage (UPGMA) is the common choice for ecological distances and usually keeps the distances best (highest "
    "cophenetic correlation; Borcard, Gillet & Legendre 2018). Ward on the square roots of Bray-Curtis distances is "
    "a valid alternative (Murtagh & Legendre 2014), not offered.",
    ("ward1963", "borcard2018", "murtagh2014"), "P3", "Ward with Bray-Curtis is refused.", "convention")
BASIS["draw_cluster_tree"] = _b(
    "Average linkage for Bray-Curtis distances, the same choice as table.add_clusters, so the tree matches the "
    "clusters; the cophenetic correlation as a note.",
    "measure=, linkage=.",
    "As table.add_clusters(measure=): average linkage is the common choice for ecological distances (Borcard, Gillet "
    "& Legendre 2018), and Ward's method does not fit Bray-Curtis (Ward 1963).",
    ("borcard2018", "ward1963"), "P3", "", "convention")
BASIS["table.add_axes_that_separate_groups"] = _b(
    "Linear discriminant analysis (R MASS::lda()) with MASS's default prior chances, the group shares in the data; "
    "each axis turned so its biggest value is positive; leave-one-out classification.",
    "how_many=.",
    "Fisher's discriminant axes (Fisher 1936) as MASS fits them (Venables & Ripley 2002); the prior is printed, "
    "because equal priors would classify differently. Leave-one-out accuracy is nearly unbiased, unlike in-sample "
    "accuracy, as long as the columns were not chosen on the same data.",
    ("fisher1936", "venables2002"), "P3",
    "Fewer than 2 groups, a group with fewer than 2 rows, and no more rows - groups than columns (the pooled spread "
    "cannot be worked out) are refused; a group with no more rows than columns gets a note; a column constant "
    "within groups is refused with MASS's reason; how_many= is at most the smaller of groups - 1 and the number of "
    "columns.", "convention")
BASIS["table.add_correspondence_axes"] = _b(
    "Correspondence analysis as vegan's cca() with no explaining columns, row scores with scaling = \"sites\" "
    "(vegan's default is \"species\"); each axis turned so its biggest value is positive.",
    "how_many=.",
    "Correspondence analysis (reciprocal averaging; Hill 1973b) fits counts with unimodal responses (ter Braak "
    "1985); it weights rare kinds heavily (Legendre & Gallagher 2001). Site scaling keeps the chi-square distances "
    "between rows, which is why it is chosen for axes added to the rows.",
    ("hill1973b", "terbraak1985", "legendre2001"), "P3",
    "Negative values, empty rows and columns of zeros are refused.", "convention")
BASIS["table.add_correspondence_axes show=\"numbers\""] = _b(
    "The axes as a table instead of new columns: each row's number and coordinates, each axis's eigenvalue and share "
    "of the inertia (vegan summary(eigenvals())) and the total inertia (vegan tot.chi); for text columns (MCA) the "
    "shares and the total of the adjusted inertia (ca::mjca inertia.e and inertia.t).",
    "leave out show= to add the columns CA1, CA2 to the table.",
    "Every number is the package's own, so it can be compared with a published table such as Oksanen's vegan "
    "tutorial (eigenvalues 0.5249 and 0.3568 of 2.083 on varespec). The MCA eigenvalues are not shown: R ca "
    "gives them only rounded (to 6 decimals), and simplydata does not work them out again (ter Braak 1985 for "
    "the eigenvalues of correspondence analysis).", ("terbraak1985",), "P3",
    "The same checks as add_correspondence_axes.", "convention")


# ---- Hidden factors (S3c-2)
BASIS["table.find_hidden_factors_behind"] = _b(
    "Exploratory factor analysis by R psych::fa(): the number of factors by parallel analysis (psych fa.parallel(fa "
    '= "fa")), minimum residuals (minres) fitting and an oblimin rotation (through GPArotation; Bernaards & Jennrich '
    "2005), with R's random numbers seeded (with_seed=1); rows with any empty cell left out.",
    "how_many= a number; test_method=\"maximum likelihood\" or \"principal axis\"; rotation=\"varimax\", \"promax\", \"none\".",
    "Parallel analysis keeps the factors whose eigenvalues stand out more than in random data of the same size "
    "(Horn 1965; here psych's common-factor variant, Humphreys & Ilgen 1969); the 'eigenvalue above 1' rule keeps "
    "too many (Zwick & Velicer 1986). Simulations disagree on whether the component or the factor variant is more "
    "accurate (Crawford et al. 2010; Lim & Jahng 2019), and no variant is reliable enough to treat the number as "
    "fixed, so try one factor fewer and one more; a different seed can change the number when it is borderline. "
    "Oblique rotations let factors correlate, as they often do, and are usually recommended over varimax (Fabrigar "
    "et al. 1999), though which rotation works best depends on the loading pattern (Sass & Schmitt 2010). Minres "
    "(Harman & Jones 1966), a least-squares fit, recovers weak factors better than maximum likelihood in simulations "
    "(Briggs & MacCallum 2003) and needs no bell shape; Fabrigar et al. 1999 prefer maximum likelihood for data close "
    "to normal, so this is a judgement. Minres and oblimin (by GPArotation, Bernaards & Jennrich "
    "2005) are psych::fa()'s defaults; choosing the number by "
    "parallel analysis is simplydata's choice (psych's default is one factor), and leaving out rows with empty "
    "cells too (psych would use pairwise correlations). The items are treated as numbers: for items with few "
    "categories, polychoric correlations are not yet offered.",
    ("horn1965", "humphreys1969", "zwick1986", "crawford2010", "lim2019", "fabrigar1999", "sass2010", "harman1966",
     "briggs2003", "bernaards2005", "maccallum1999", "kaiserrice1974"), "P2",
    "Needs at least 3 number columns that vary, and at least columns + 2 complete rows; rows with empty cells are "
    "left out, with a note; how_many= is at most the largest number of factors the columns can identify; refused "
    "when parallel analysis finds no factor. Notes for: KMO below 0.6 (simplydata's own mark; Kaiser & Rice 1974 "
    "call the 0.60s mediocre, the 0.50s miserable and only below 0.50 unacceptable); few rows for this many columns "
    "(how many are enough depends on how strongly the columns share factors: MacCallum et al. 1999); a factor with fewer than 3 loadings of 0.3 or more; a column loading on no "
    "factor or on two; Heywood cases (communality of 1 or more).")
BASIS["table.find_hidden_factors_behind how_many="] = _b(
    "A number of factors chosen by you: no parallel analysis (the seed is still set, for the rotation).",
    "how_many=\"automatic\" (the default, parallel analysis).",
    "When theory fixes the number of factors, you name it; Fabrigar et al. 1999 advise also fitting one factor fewer "
    "and one more.",
    ("fabrigar1999",), "P3",
    "how_many= must be a whole number from 1 to the largest number of factors the columns can identify.",
    "convention")
BASIS["table.find_hidden_factors_behind test_method="] = _b(
    "With test_method=\"maximum likelihood\": as base R factanal() fits; \"principal axis\" is psych's fm = \"pa\".",
    "Leave test_method= out for minres.",
    "Maximum likelihood assumes roughly bell-shaped data and is preferred then (Fabrigar et al. 1999); it is more "
    "prone to improper solutions with small samples or weak factors, where least-squares methods (minres, principal "
    "axis) recover factors as well or better (Briggs & MacCallum 2003; de Winter & Dodou 2012).",
    ("fabrigar1999", "briggs2003", "dewinter2012"), "P3", "", "convention")
BASIS["table.find_hidden_factors_behind rotation="] = _b(
    "With rotation=\"varimax\" (as R factanal() uses): uncorrelated factors (Kaiser 1958); \"promax\" lets them "
    "correlate; \"none\" leaves them unrotated.",
    "Leave rotation= out for oblimin.",
    "Varimax (Kaiser 1958) forces the factors to be uncorrelated, which psychological factors often are not "
    "(Fabrigar et al. 1999); it is offered to match older analyses. Unrotated, more than one factor is seldom "
    "interpretable.",
    ("kaiser1958", "fabrigar1999"), "P3", "", "convention")
BASIS["table.check_hidden_factors"] = _b(
    "Confirmatory factor analysis by normal-theory maximum likelihood (R lavaan); with empty cells, missing = \"ml\" "
    "(full information maximum likelihood), which uses every value given.",
    "formula= for a model in lavaan's own syntax.",
    "lavaan's default (\"listwise\") drops every row with an empty cell, reported only in its summary's row count. "
    "Full information maximum likelihood (lavaan's missing = \"ml\"; Rosseel 2012) uses every value given, and is "
    "unbiased and more efficient than listwise deletion when values are missing at random (Enders & Bandalos 2001; "
    "Schafer & Graham 2002); it assumes missing at random and roughly bell-shaped data. Robust standard errors "
    "(estimator MLR) and estimators for ordinal items are not yet offered. Fit guides are printed as guides, not "
    "pass marks (Hu & Bentler 1999; Marsh, Hau & Wen 2004).",
    ("rosseel2012", "enders2001", "schafer2002", "hu1999", "marsh2004"), "P2",
    "Needs measured_by= or formula=, not both; each factor needs at least 2 columns (3 advised); a factor name may "
    "not be a column name; columns must hold numbers and vary; rows with no value at all are left out, with a note; "
    "refused when lavaan does not converge or the model has negative degrees of freedom. Notes for: 0 degrees of "
    "freedom; a column measuring two factors; the 3 largest modification indices above 10, with a warning against "
    "fitting the model to the data.")
BASIS["table.check_hidden_factors formula="] = _b(
    "The model in lavaan's own syntax, run with lavaan::sem(), so hidden factors can explain each other (a structural "
    "equation model); paths shown standardised (lavaan's std.all, delta-method standard errors), as the loadings are.",
    "measured_by= for a plain measurement model.",
    "lavaan's syntax is a well-known way to write structural equation models in R (Rosseel 2012); sem() and "
    "cfa() have the same defaults, and sem() is used because the model may have paths.",
    ("rosseel2012",), "P3",
    "A formula in fit_formula's style is refused; it needs at least one name =~ columns; every column must exist and "
    "hold numbers.", "convention")

# ---- S3c-3: directions, places and extremes
BASIS["table.find_average_direction_of"] = _b(
    "The circular mean direction from 0 up to the full turn, the mean resultant length and the circular standard "
    "deviation sqrt(-2 ln R) (SciPy circmean, directional_stats, circstd); full_turn= has no default.",
    "full_turn=24 (hours), 12 (months), 365 (days of the year) or \"radians\"; for_each_group_in= for groups.",
    "Directions must be averaged as unit vectors, not as numbers (Fisher 1993; Mardia & Jupp 1999): the plain average "
    "of 350° and 10° is 180°. The circular standard deviation sqrt(-2 ln R) is the standard one in both books and in "
    "R circular. full_turn= is required because R circular reads plain numbers as radians without a word, so degrees "
    "would be read as radians.",
    ("fisher1993", "mardia1999"), "P3",
    "full_turn= must be given; values outside 0 to the full turn are read round the circle, with a note; a resultant "
    "length below 0.1 says there is no clear average direction.", "convention")
BASIS['table.compare_shape_to shape="even around the circle"'] = _b(
    "The Rayleigh test (R circular::rayleigh.test), with the units always given; the default test when full_turn= "
    "is given.",
    "test_method=\"rayleigh\" says the same; on a line, the bell-shape tests of compare_shape_to.",
    "The Rayleigh test is the standard test of uniformity against one preferred direction, and the most powerful "
    "invariant test against a von Mises alternative, that is among tests that do not need the direction in advance "
    "(Mardia & Jupp 1999, 6.3; Fisher 1993, 4.3); when the direction is known beforehand, the V test does better. It cannot see directions gathered at "
    "two opposite sides, so the printout says so when it finds no preferred direction.",
    ("mardia1999", "fisher1993"), "P2",
    "Fewer than 5 directions refused; full_turn= required; a fixed distribution with full_turn= refused.")
BASIS["table.find_autocorrelation_of x="] = _b(
    "Moran's I with every pair of places as neighbours, weights 1 / distance, each row's weights summing to 1, and a "
    "permutation p-value from 999 shuffles after set.seed(1), one-sided (nearby places more alike) (R spdep).",
    "nearest=8 for the 8 nearest places; on_globe=True for longitude and latitude; permutations=, with_seed=.",
    "Moran's I (Moran 1950) depends on the weights, which must be reported (Bivand & Wong 2018). Inverse-distance "
    "weights between all pairs need no distance band chosen by hand; row-standardising and the one-sided permutation "
    "test are spdep's defaults (Bivand & Wong 2018). We know of no study that settles the weights for every field, "
    "so this is a starting value, printed every time. Nearby places that are alike break the independence that "
    "ordinary tests assume (Legendre 1993), which is why the test exists.",
    ("moran1950", "bivand2018", "legendre1993"), "P5",
    "Two rows at one place refused, with the line that averages them; fewer than 10 places noted; longitude and "
    "latitude without on_globe=True noted; sorted_by= or rows_back= with x= refused. With every pair as neighbours R "
    "keeps a neighbour, a distance and a weight for each pair (256 bytes a pair of places): above about 3,900 places "
    "(2 GB for one word, simplydata's own limit) it is refused before R starts, with a sentence that suggests fewer "
    "places or nearest=8; it never switches to nearest= by itself, because other weights give another Moran's "
    "I.", "starting value")
BASIS["table.find_autocorrelation_of nearest="] = _b(
    "Each place's k nearest places as neighbours, alike, each row's weights summing to 1 (R spdep knearneigh).",
    "Leave nearest= out for 1 / distance weights between all pairs.",
    "k-nearest-neighbour weights give every place the same number of neighbours, useful when places are unevenly "
    "spread (Bivand & Wong 2018). Moran's I changes with the weights (on meuse 0.12 with 1 / distance, 0.49 with the "
    "8 nearest), so the printout names them.",
    ("bivand2018",), "P5", "nearest= must be below the number of places.", "convention")
BASIS["table.find_autocorrelation_of on_globe="] = _b(
    "Longitude and latitude read as places on the earth (crs 4326): great-circle distances in metres.",
    "Leave on_globe= out for straight-line distances on x and y.",
    "Straight-line distances on degrees are wrong away from the equator, because a degree east shortens with "
    "latitude; spdep measures great-circle distances when it is told that the places are longitude and latitude "
    "(longlat = TRUE), which simplydata tells it (Bivand & Wong 2018), and flat distances "
    "on longitude and latitude can mislead spatial models (Banerjee 2005). simplydata does not guess: it notes "
    "columns that look like longitude and latitude.",
    ("bivand2018", "banerjee2005"), "P4", "Refused when x= is beyond -180 to 180 or y= beyond -90 to 90.")
BASIS["table.find_variogram_of"] = _b(
    "R gstat's sample variogram (cutoff a third of the diagonal, 15 bins) and a spherical curve fitted by gstat's "
    "weighted least squares (fit.method = 7, weights pairs / distance^2) from gstat's own start values.",
    "of_kind=\"exponential\", \"gaussian\" or \"matern\"; between=[0, cutoff].",
    "Fitting by weighted least squares follows Cressie (1985); the weights pairs / distance^2, the cutoff and the "
    "bins are gstat's defaults (Pebesma 2004). The spherical curve is the usual first choice in gstat's "
    "own examples, not a published rule, so other curves are one option away; the range is said in words, because "
    "for the exponential, Gaussian and Matern curves gstat's range is not where the curve levels off. The cutoff "
    "stays below half the largest distance, beyond which the sample variogram is not trusted (Journel & Huijbregts "
    "1978).",
    ("cressie1985", "pebesma2004", "journel1978"), "P3",
    "Refused when gstat does not converge or the fit is singular; fewer than 30 places noted; shared places noted.",
    "convention")
BASIS["draw_variogram"] = _b(
    "The binned semivariances as dots and gstat's fitted curve at 200 distances (gstat::variogramLine).",
    "of_kind= and between= as on find_variogram_of.",
    "The same fit as find_variogram_of (Cressie 1985; Pebesma 2004), so the picture and the numbers agree.",
    ("cressie1985", "pebesma2004"), "P5", "A fit find_variogram_of would refuse is refused here too.", "convention")
BASIS["table.find_return_levels_of"] = _b(
    "A GEV curve fitted by maximum likelihood to block maxima (R extRemes::fevd), return levels with "
    "profile-likelihood 95 % intervals; the shape in the xi sign; no declustering.",
    "values_above= for every value above a threshold (generalised Pareto); once_in= for other return periods.",
    "Coles (2001, 3.3.3) shows that normal-approximation intervals of long return levels are too narrow and too "
    "symmetric, and recommends the profile likelihood; maximum likelihood is extRemes's default (Gilleland & Katz "
    "2016). The interval search range starts at the normal interval, because extRemes needs one.",
    ("coles2001", "gilleland2016"), "P2",
    "Daily (or any sub-yearly) rows refused for block maxima; fewer than 15 blocks noted; once_in= at or below 1 "
    "refused; a fit that does not converge noted.")
BASIS["table.find_return_levels_of values_above="] = _b(
    "Every value above the threshold, fitted with a generalised Pareto curve by maximum likelihood (R extRemes), the "
    "readings per year from the dates, the extremal index with a note below 0.7, and no silent declustering.",
    "Leave values_above= out for yearly maxima; choose the threshold with chart.draw_threshold_check().",
    "The peaks-over-threshold model (Davison & Smith 1990; Coles 2001, ch. 4) uses more of the data than yearly "
    "maxima. Values above a threshold often come in bursts; the extremal index (Ferro & Segers 2003) says how much, and "
    "declustering is left to the user, because the gap that ends a burst is a choice.",
    ("davison1990", "coles2001", "ferro2003"), "P2",
    "sorted_by= dates required, evenly spaced (daily, hourly, by the minute or monthly); empty readings refused; fewer "
    "than 10 values above refused and fewer than 30 noted.")
BASIS["draw_threshold_check"] = _b(
    "Two panels: the mean excess with its 95 % interval (extRemes::mrlplot) and the generalised Pareto shape with its "
    "95 % interval at 10 thresholds (extRemes::threshrange.plot).",
    "between= for the thresholds to look at.",
    "Coles (2001, 4.3.1) chooses the threshold where the mean excess becomes linear and the shape stays stable; the "
    "two panels are extRemes's own (Gilleland & Katz 2016).",
    ("coles2001", "gilleland2016"), "P3",
    "Fewer than 10 values above the highest threshold refused; a note when mrlplot's thresholds stop early.",
    "convention")
BASIS['table.fit_distribution_to distribution="gev"'] = _b(
    "The GEV fitted by maximum likelihood with SciPy (genextreme, then a numerical polish), the shape stored as xi. "
    "R extRemes::fevd() fits the same curve and is the check.",
    "distribution=\"gumbel\" for xi = 0; \"generalised pareto\" for the amounts above a threshold.",
    "Maximum likelihood is the standard fit of the GEV (Coles 2001, 3.3); the xi sign follows Coles and extRemes, "
    "while SciPy's genextreme takes c = -xi, so simplydata turns it round and says so.",
    ("coles2001",), "P3", "", "convention")
BASIS['table.fit_distribution_to distribution="generalised pareto"'] = _b(
    "The generalised Pareto curve fitted by maximum likelihood with SciPy (genpareto with the threshold at 0), the "
    "shape as xi.",
    "Subtract the threshold first; find_return_levels_of(values_above=) does the whole peaks-over-threshold analysis.",
    "Maximum likelihood is the standard fit of the generalised Pareto curve to the amounts above a threshold "
    "(Davison & Smith 1990; Coles 2001, 4.3); SciPy's genpareto and extRemes share the xi sign.",
    ("davison1990", "coles2001"), "P3", "", "convention")

# ---- Small additions (S3c-4)
BASIS["table.find_percentile_of weights="] = _b(
    "One rule for every weight, whole or decimal: the weighted inverted CDF, NumPy "
    "percentile(weights=, method=\"inverted_cdf\"), as R survey::svyquantile(qrule = \"math\"); weights of 2 and 2.0001 "
    "give nearly the same answer.",
    "weight_kind=\"frequency\": each row counts as often as its whole-number weight, the rows repeated and the usual "
    "rule used (any test_method=), as R quantile(rep(x, w)) and Hmisc::wtd.quantile(normwt = FALSE).",
    "One rule avoids a jump between whole and decimal weights. NumPy's weights= offers only the inverted CDF, a step, "
    "which gives another answer than the unweighted linear rule even with all weights 1; repeating the rows "
    "(weight_kind=\"frequency\") keeps the unweighted rule (Hyndman & Fan 1996, type 7).",
    ("hyndman1996",), "P3",
    "With weight_kind=\"frequency\", weights that are not whole numbers are refused, as are more than 10 million "
    "repeated rows; negative weights are refused; rows with an empty cell are skipped with a note.", "convention")
BASIS['table.find_percentile_of weight_kind="analytic"'] = _b(
    "The weighted inverted CDF (NumPy percentile(weights=, method=\"inverted_cdf\")), the rule of R "
    "survey::svyquantile(qrule = \"math\"); the default for every weight.",
    "weight_kind=\"frequency\" (whole-number weights, any test_method=).",
    "For sampling weights the population quantile is read from the weighted distribution function (Lumley 2004, the "
    "survey package; Hyndman & Fan 1996, definition 1); it is the only rule NumPy offers with weights.",
    ("lumley2004", "hyndman1996"), "P3",
    "test_method= other than the inverted CDF is refused with analytic weights; NumPy older than 2.0 is refused.",
    "convention")
BASIS["table.find_median_of weights="] = _b(
    "As find_percentile_of(weights=) at 50 %: one rule for every weight, the weighted inverted CDF.",
    "weight_kind=\"frequency\" (the rows repeated).",
    "As table.find_percentile_of weights=.", ("hyndman1996",), "P3", "As table.find_percentile_of weights=.",
    "convention")
BASIS['table.find_correlation_between show="covariance"'] = _b(
    "The covariance table from pandas DataFrame.cov(): divide by n - 1, each pair on the rows where both columns "
    "have a number, as R cov(use = \"pairwise.complete.obs\").",
    "show=\"r\" (the correlation, without units).",
    "n - 1 gives the unbiased covariance, the default of pandas and R; pairwise rows follow the correlation table of "
    "the same word. R's own default (use = \"everything\") gives NA with any empty cell. No study is needed for "
    "this convention.", (), "P3",
    "Fewer than 2 rows for a pair is refused; test_method=, sides= and the test options are refused (a covariance has no "
    "test).", "convention")
BASIS['table.forecast order="automatic"'] = _b(
    "R forecast::auto.arima chooses the order and the seasonal order by AICc, trying every order (stepwise = FALSE, "
    "approximation = FALSE) for series of up to 1,000 readings.",
    "order=(p, d, q) and seasonal_order= given by you; methods other than \"arima\".",
    "auto.arima is the published automatic procedure (Hyndman & Khandakar 2008); its quicker stepwise search and the "
    "approximation can pick another order, so simplydata searches fully where that is fast. An order chosen from "
    "the data makes the intervals a little too narrow (Hyndman & Athanasopoulos 2021), which the printout says.",
    ("hyndman2008auto", "fpp3"), "P2",
    "seasonal_order= with order=\"automatic\" is refused; the chosen orders are printed; above 1,000 readings the "
    "quicker search is used and said.")
BASIS['table.add_adjusted_p_value_column test_method="storey"'] = _b(
    "Storey's q-values from R qvalue::qvalue() with its defaults: the share of true nulls (pi0) estimated from the "
    "p-values by the smoother over lambda = 0.05 to 0.95.",
    "test_method=\"benjamini-hochberg\" (pi0 = 1); \"local fdr\".",
    "Estimating pi0 makes the false discovery rate less conservative than Benjamini-Hochberg when many tests are "
    "real (Storey 2002; Storey & Tibshirani 2003); qvalue is the authors' own package. The gain needs many p-values: "
    "with few, pi0 is unstable.",
    ("storey2002", "storey2003", "benjamini1995"), "P2",
    "Fewer than 100 p-values get a note; when qvalue cannot estimate pi0 the word refuses and names "
    "Benjamini-Hochberg; p-values outside 0 to 1 are refused and empty ones skipped.")
BASIS['table.add_adjusted_p_value_column test_method="local fdr"'] = _b(
    "Each test's local false discovery rate from R qvalue::qvalue()$lfdr (pi0 from the smoother), in a column "
    "called \"local false discovery rate\".",
    "test_method=\"storey\" (q-values: about all the results at least this small).",
    "The local false discovery rate is the chance that one test is a false discovery (Efron et al. 2001); qvalue "
    "gives it with the same pi0 as the q-values (Storey & Tibshirani 2003).",
    ("efron2001", "storey2003"), "P2", "As test_method=\"storey\".")
BASIS['table.compare_each_pair_of matched_by=, test_method="nemenyi"'] = _b(
    "Nemenyi's test after Friedman's (R PMCMRplus::frdAllPairsNemenyiTest()), on the ranks within each matched row; "
    "its studentized range allows for all the pairs, so there is no further adjustment.",
    "The default (Wilcoxon signed-rank tests with Holm); test_method=\"conover\".",
    "Nemenyi's test is the usual follow-up to Friedman's in method comparisons (Demšar 2006), but mean-rank tests "
    "make each pair depend on the other groups in the study (Benavoli et al. 2016), so it is offered on request, "
    "with that note, and Wilcoxon-Holm stays the default.",
    ("demsar2006", "benavoli2016"), "P2",
    "Fewer than 3 groups is refused; rows not measured in every group are left out with a note.")
BASIS['table.compare_each_pair_of matched_by=, test_method="conover"'] = _b(
    "Conover's test after Friedman's (R PMCMRplus::frdAllPairsConoverTest()), with Holm's adjustment.",
    "test_method=\"nemenyi\"; the default Wilcoxon-Holm.",
    "Conover's test on the ranks within blocks (Conover & Iman 1979 give its formulas) usually finds more than "
    "Nemenyi's test, which is very cautious; Holm keeps the chance of any false alarm to at most 5 % (Holm 1979), as "
    "for Conover after Kruskal-Wallis. PMCMRplus's default is single-step and scikit-posthocs adjusts nothing, so "
    "the printout says why their numbers differ. The same mean-rank caveat applies (Benavoli et al. 2016).",
    ("conover1979", "holm1979", "benavoli2016"), "P2", "As test_method=\"nemenyi\".")
BASIS['table.compare_each_pair_of based_on="percents"'] = _b(
    "Each pair by the 2 x 2 chi-square test with Yates' correction that compare_counts_of uses, Holm's adjustment, "
    "and the difference with Newcombe's interval: as R pairwise.prop.test() (whose default is the same).",
    "test_method=\"fisher\" (Fisher's exact test for each pair).",
    "Yates' correction (Yates 1934a) makes the chi-square p-value closer to the exact one for small counts, at the cost "
    "of being conservative (Haviland 1990); simplydata keeps it so that each pair agrees with compare_counts_of, "
    "compare_risks and R. Holm controls the chance of any false alarm (Holm 1979); Newcombe's interval for the "
    "difference keeps its coverage (Newcombe 1998).",
    ("yates1934", "haviland1990", "holm1979", "newcombe1998"), "P3",
    "Expected counts below 5 get a note pointing to test_method=\"fisher\"; a pair whose rows all have one value gets no "
    "p-value (as R) and is left out of Holm's adjustment.", "convention")

# ---- Epidemiology and cause and effect (S3d-2)
BASIS["table.compare_balanced_groups_of"] = _b(
    "Weighting by the inverse of the propensity score (R WeightIt, method = \"glm\"), for everyone (ATE); the effect "
    "from WeightIt::lm_weightit() with M-estimation standard errors that allow for the estimated weights; a balance "
    "table of standardised differences before and after (R cobalt, every column, the guide 0.1; yes/no columns "
    "standardised too, binary = \"std\", where cobalt's own default gives them raw, which the method line says).",
    "test_method=\"matching\"; effect_for=\"<a group>\" for the effect among that group (ATT); show=\"balance\" or "
    "\"propensity scores\".",
    "The propensity score balances the measured columns between the groups (Rosenbaum & Rubin 1983). Weighting keeps "
    "every row and gives the average effect for everyone; standard errors that ignore the estimated weights are "
    "wrong, which M-estimation corrects (Lunceford & Davidian 2004). Balance is judged by standardised differences, "
    "not by p-values, which depend on the number of rows (Austin 2009; Austin & Stuart 2015). A few very large weights "
    "make the effect unstable (Cole & Hernán 2008); simplydata notes weights above 20, a level of its own. The "
    "assumptions printed are the two the propensity score rests on: no unmeasured confounder, and overlap (Rosenbaum "
    "& Rubin 1983 call the pair strongly ignorable treatment assignment).",
    ("rosenbaum1983", "lunceford2004", "austin2009", "austin2015iptw", "cole2008"), "P2",
    "Two groups only; the overlap of the scores is printed with the rows outside it; columns still more than 0.1 "
    "apart after balancing get a note; weights above 20 get a note; the assumptions (no unmeasured column affecting "
    "both, overlap, a right propensity model) are printed every time.")
BASIS['table.compare_balanced_groups_of test_method="matching"'] = _b(
    "1:1 nearest-neighbour matching on the propensity score without replacement (R MatchIt's default), the effect "
    "among the rows of the effect_for= group (ATT) from lm() on the matched rows with standard errors clustered on "
    "the pairs (sandwich::vcovCL), as the MatchIt vignette recommends; the vignette also adjusts for the matched "
    "columns, which simplydata does not.",
    "match_within=0.2 (a caliper of 0.2 standard deviations of the logit of the score; MatchIt's own caliper= is on "
    "the score itself, which a note says); test_method=\"weighting\" for the effect for everyone.",
    "Nearest-neighbour matching is one of the most common matching methods, and the easiest to understand (Stuart "
    "2010). Standard errors clustered on the pairs are recommended after matching without replacement (Abadie & "
    "Spiess 2022). A caliper of 0.2 standard deviations of the logit of the score "
    "removes most of the bias in simulations (Austin 2011); it is offered, not the default, because it changes the "
    "group the effect is about (unmatched rows leave).",
    ("stuart2010", "ho2011", "abadie2022", "austin2011"), "P3",
    "effect_for= must name a group (matching gives the effect among one group; asked otherwise, it says to use "
    "weighting); rows left without a match are counted and named in a note.", "convention")
BASIS['table.compare_balanced_groups_of test_method="matching on same values"'] = _b(
    "Exact matching (R MatchIt::matchit(method = \"exact\")): one subclass for each combination of values of the "
    "allowing_for= columns; rows with no row of the other group in their subclass leave, and the printout counts "
    "them. The effect from lm() with the matching weights on MatchIt::match.data(), with HC3 robust standard errors "
    "(sandwich::vcovHC), as the MatchIt vignette advises for exact matching, which makes no pairs; effect_for= "
    "\"everyone\" (ATE) or a group (ATT). When rows of that population find no match, the effect is for the rows "
    "that found a match (ATM) and the result says so.",
    "test_method=\"matching\" with match_exactly_on= for exact matching on a few columns and the score on the rest; "
    "test_method=\"weighting\".",
    "Exact matching needs no propensity model and balances the matched columns perfectly (Stuart 2010; Iacus et al. "
    "2012), but rows with no exact partner leave, which changes whom the effect is about (the MatchIt vignette). "
    "Robust (HC3) errors are the vignette's advice for exact matching, which makes no pairs to cluster on; its "
    "avg_comparisons() gives the same estimate and standard error with a z test, where simplydata gives the t test "
    "of lmtest::coeftest.",
    ("stuart2010", "iacus2012", "ho2011", "greifer2026"), "P3",
    "effect_for= must be given; refused with match_within= (no score) and show=\"propensity scores\"; a number "
    "column with more than 10 values is refused with advice to cut it into groups; values written the same way "
    "(1 and \"1\") are refused; no match at all stops with advice.", "published")
BASIS['table.compare_balanced_groups_of match_exactly_on='] = _b(
    "With test_method=\"matching\": nearest-neighbour matching on the propensity score only among rows with the same "
    "values of the named columns (R MatchIt exact = ~ ...), standard errors clustered on the pairs, as for matching.",
    "Leave it out to match on the score alone; test_method=\"matching on same values\" to match every column "
    "exactly.",
    "Exact matching on a few key columns and the score on the rest is a common combination (Stuart 2010; Ho et al. "
    "2011), for example to keep pairs within a subgroup for a later look at that subgroup.",
    ("stuart2010", "ho2011"), "P3",
    "Only with test_method=\"matching\"; the columns must be in allowing_for=; rows left without a partner with the "
    "same values are counted in a note.", "convention")
BASIS['table.compare_risks show="attributable fractions"'] = _b(
    "The attributable fraction among the exposed and in the whole population from R epiR::epi.2by2(method = "
    '"cohort.count"), with the interval epiR gives for one table among the exposed (from the score interval of the '
    "risk ratio); no interval for the population fraction, because epiR 3.0.3 makes it from the lower "
    "ends and the upper ends of the exact intervals of two risks, and we know of no proof that this keeps 95 %; for "
    "an exposure that goes with fewer events, the preventable fraction among the exposed (epiR's fraction with the "
    "roles of the groups swapped).",
    "compare_risks() without show= (the risk difference, the risk and odds ratios, the number needed to treat).",
    "These are the standard definitions (Rockhill et al. 1998; Rothman et al. 2008). The fractions here are crude: "
    "adjusting the population fraction for confounders needs a model, and a fraction from a crude risk ratio is "
    'biased when confounding is present (Rockhill et al. 1998), so the printout says "crude".',
    ("rockhill1998", "rothman2008"), "P5",
    "Two groups only; the printout says that the risks must come from a cohort or cross-sectional study and that "
    "the fractions are causal only if the exposure causes the events.", "convention")
BASIS["table.find_rate_of standard_population="] = _b(
    "Direct standardisation with R epiR::epi.directadj(): the rate each group would have with the standard "
    "population's make-up, with Fay & Feuer's gamma interval (the same numbers as epitools::ageadjust.direct()).",
    "standard_population=\"whole table\" (the pooled person-time) or a table of population sizes; "
    "compare_rates(..., standard_rates=) for indirect standardisation.",
    "Fay & Feuer's interval keeps its coverage when a few bands hold most of the weight, where the normal interval "
    "fails (Fay & Feuer 1997).",
    ("fay1997",), "P2",
    "Bands missing from the standard or the table are refused and named; a group with no person-time in a band is "
    "refused (pointing to indirect standardisation).")
BASIS["table.compare_rates standard_rates="] = _b(
    "Indirect standardisation with R epiR::epi.indirectadj(): the expected events from the standard rates (per per= "
    "units of time), observed / expected (SMR) with its exact Poisson interval, and the p-value of R "
    "poisson.test(observed, expected).",
    "find_rate_of(..., standard_population=) for directly standardised rates.",
    "The exact Poisson interval of the observed count, divided by the expected, is the standard interval of an SMR "
    "(Ulm 1990; Breslow & Day 1987). Indirect standardisation needs only the group's total events, so it works "
    "where some bands of a group are small.",
    ("ulm1990", "breslow1987"), "P2",
    "Bands without a standard rate are refused and named; groups without person-time are refused; the printout says "
    "that two groups' ratios are each against the standard, not against each other.")
BASIS["table.explain through="] = _b(
    "Causal mediation analysis with statsmodels Mediation (Imai, Keele & Tingley's quasi-Bayesian algorithm, 1000 "
    "simulations, with_seed=1, as R mediation::mediate()): the indirect effect, the direct effect, the total effect "
    "and the share that goes through, averaged over the two exposure levels.",
    "outcome=\"yes or no\" (logistic models); against= the starting value of the exposure; allowing_for= the "
    "columns taken into account in both models.",
    "The counterfactual definition of the indirect effect holds for any model and states its assumption (sequential "
    "ignorability), unlike the Baron-Kenny steps (Imai, Keele & Tingley 2010); the quasi-Bayesian simulation is the "
    "default of the authors' own package (Tingley et al. 2014). The mediator is kept apart from allowing_for=: in an "
    "ordinary model, allowing for a column the exposure changes takes part of the effect away (Schisterman et al. "
    "2009), and allowing for a column that both the exposure and the outcome change creates bias (Cole et al. 2010).",
    ("imai2010", "tingley2014", "schisterman2009", "cole2010"), "P2",
    "using= must be one column with two values; through= cannot be the exposure or a column of allowing_for=; the "
    "assumptions are printed every time; a share is said to mean little when the total effect is not clear.")
BASIS["table.compare_averages_of period="] = _b(
    "The EMA guideline's 2 x 2 crossover analysis with all effects fixed: statsmodels OLS of log(column) on sequence, "
    "subject, period and formulation; the ratio of the geometric means with its 90 % interval and the within-subject "
    "CV.",
    "same_within=[0.8, 1.25] (or 1.25) for the bioequivalence decision; against= the reference formulation.",
    "The 90 % interval on the log scale inside 80-125 % is the regulatory rule (EMA 2010), the same as two one-sided "
    "tests at 5 % (Schuirmann 1987). No test for carry-over comes first: the two-stage procedure biases the result "
    "(Freeman 1989); a long enough washout is the defence (Senn 2002). The model gives the published answers of "
    "the reference datasets (Schütz et al. 2014).",
    ("ema2010", "schuirmann1987", "freeman1989", "schutz2014", "senn2002"), "P1",
    "Two formulations in two periods only; subjects without both periods are left out and named; values of 0 or "
    "less are refused (the log scale); all subjects in one order is refused.")
BASIS['table.find_correlation_between empty_cells="multiple imputation"'] = _b(
    "The empty cells filled in 20 times by chained equations (statsmodels MICEData, predictive mean matching, as "
    "explain()), then Fisher's z of each table pooled with Rubin's rules and taken back to r by R "
    "miceadds::micombine.cor().",
    "empty_cells=\"leave out\" (the default: each pair on the rows where both columns have a number).",
    "Correlations are not normal near -1 and 1, so they are pooled on Fisher's z scale (van Buuren 2018, section "
    "5.2.3), with Rubin's rules (Rubin 1987).",
    ("vanbuuren2018", "rubin1987"), "P2",
    "test_method=\"pearson\" or \"spearman\" only; show=, sides=, p_value_by=, interval_by= and allowing_for= are refused "
    "with it; rows where every column is empty are left out with a note.")
BASIS['table.explain_survival empty_cells="multiple imputation"'] = _b(
    "The empty cells of the number columns of using= filled in 20 times (statsmodels MICEData) from the event, the "
    "Nelson-Aalen cumulative hazard (R mice::nelsonaalen()) and the other columns; R survival::coxph() on each "
    "filled-in table, pooled by R mice::pool() (Barnard-Rubin degrees of freedom).",
    "empty_cells=\"leave out\" (the default: rows with an empty cell are skipped).",
    "To fill in a covariate of a Cox model, the event and the cumulative hazard should be in the imputation model, "
    "not the time (White & Royston 2009); small-sample degrees of freedom follow Barnard & Rubin (1999).",
    ("white2009", "barnard1999", "rubin1987"), "P2",
    "A plain Cox model only (allowing_for=, followed_from=, competing_with=, distribution= and test_method=\"fine-gray\" "
    "are refused); empty cells in text columns, the time or the event leave those rows out.")

# ---- Planning and surveys (S3d-1)
BASIS["sdata.make_random_assignments"] = _b(
    "Permuted blocks from R blockrand::blockrand(): each block holds every group equally often, and without "
    "in_blocks_of= the block sizes are 2 and 3 times the number of groups, chosen at random block by block; R's "
    "generator is named in full (Mersenne-Twister, Inversion, Rejection) so that with_seed= repeats the list.",
    "in_blocks_of= (any multiples of the number of groups, one size or several); for_each_of= (one list per centre); "
    "groups= (names or a number).",
    "Blocks keep the groups about the same size all the way through, and random block sizes stop recruiters from "
    "guessing the last places of a block (Schulz & Grimes 2002a, 2002b; Efird 2011). The sizes 2 and 3 times the "
    "number of groups are simplydata's own starting value: we know of no study that compares such sizes.",
    ("schulz2002gen", "schulz2002conceal", "efird2011"), "P1",
    "Block sizes that are not a multiple of the number of groups are refused; the printout says the last block is "
    "completed and that the list must be kept from the people who recruit.")
BASIS["sdata.make_design_table"] = _b(
    "Every combination of the factors (a full factorial) in one random order (completely random), from R agricolae "
    "with R's own generator (kinds = \"Mersenne-Twister\", not agricolae's \"Super-Duper\"), and the standard order "
    "of R expand.grid().",
    "of_kind=\"randomised blocks\", \"latin square\" or \"split plot\" (with whole_plots=).",
    "Randomising the order of the plots spreads unknown differences evenly over the treatments, and true repeats of "
    "each combination are needed to measure the noise (Hurlbert 1984; Casler 2015). Completely random is the "
    "simplest layout; blocks are better when the plots differ in a known way, which the word cannot know, so it is "
    "offered, not chosen.",
    ("hurlbert1984", "casler2015"), "P2",
    "Factors need at least 2 levels and a name that is not one of the table's own columns; repeats= is required "
    "(at least 2 for blocks).")
BASIS['sdata.make_design_table of_kind="randomised blocks"'] = _b(
    "Each repeat is a block that holds every combination once, in its own random order (agricolae design.rcbd, or "
    "design.ab(design = \"rcbd\") for several factors).",
    "of_kind=\"completely random\" (the default), \"latin square\", \"split plot\".",
    "Blocks take known differences between groups of plots (benches, fields, days) out of the comparison (Casler "
    "2015).", ("casler2015",), "P2", "repeats= is the number of blocks and must be at least 2.")
BASIS['sdata.make_design_table of_kind="latin square"'] = _b(
    "One factor laid out in rows and columns so that each level is once in every row and every column (agricolae "
    "design.lsd).",
    "of_kind=\"randomised blocks\" when only one direction differs.",
    "A latin square removes differences in two directions at once (rows and columns of a field or a greenhouse) "
    "(Casler 2015).", ("casler2015",), "P2",
    "Exactly one factor with at least 3 levels; repeats= and whole_plots= are refused.")
BASIS['sdata.make_design_table of_kind="split plot"'] = _b(
    "Whole plots in randomised blocks get the factor named in whole_plots=, and each whole plot is split into parts "
    "for the other factor (agricolae design.split(design = \"rcbd\")).",
    "of_kind=\"randomised blocks\" when both factors can change plot by plot.",
    "A split plot is the layout for a factor that is hard to change on small plots, such as irrigation; it has two "
    "sizes of error, so it must be analysed as a split plot (Casler 2015).", ("casler2015",), "P2",
    "Exactly two factors, and whole_plots= naming one of them.")
BASIS["table.keep_random_rows for_each_group_in="] = _b(
    "The same number of random rows from each group (pandas groupby().sample(random_state=)), rows kept in table "
    "order; a group with that many rows or fewer is kept whole, with a note.",
    "percent= for the same share of each group; without for_each_group_in= the rows come from the whole table.",
    "A stratified random sample guarantees every group in the sample and is the usual design behind survey weights "
    "(Lumley 2010). Keeping a small group whole instead of stopping is simplydata's own choice, said in a note.",
    ("lumley2010",), "P5", "with_seed= must be a whole number; empty group cells form a group of their own.",
    "starting value")
BASIS["table.keep_random_rows percent="] = _b(
    "That share of each group, rounded by pandas (groupby().sample(frac=)), and at least 1 row of every group.",
    "A number of rows for each group.",
    "Proportional allocation keeps each group's share of the sample equal to its share of the table (Lumley 2010); "
    "at least one row per group keeps every stratum, simplydata's own choice.",
    ("lumley2010",), "P5", "percent= must be above 0 and up to 100; it cannot go with a number of rows.",
    "starting value")
BASIS['table.count_empty_cells_in show="patterns"'] = _b(
    "One row for each pattern of empty cells, with how many rows have it and how many cells it leaves empty (as R "
    "mice::md.pattern()), sorted by the number of empty cells, and the empty cells of each column printed below.",
    "Without show=, the empty cells of each column; chart.draw_map_of_empty_cells() draws every row.",
    "Which cells are empty together is the first step before choosing how to handle them: monotone patterns and "
    "rows with many empty cells call for different methods (van Buuren & Groothuis-Oudshoorn 2011).",
    ("vanbuuren2011",), "P5", "An empty cell is a missing value, NaN or text of only spaces, as everywhere in "
    "simplydata.")
BASIS["table.count_each columns=, in_order="] = _b(
    "For answers on a scale, the count of each answer and the median answer (the inverted CDF, R quantile(type = "
    "1)); in_percent=True adds the percent of each answer (of the answers given) and the percent in the top two "
    "answers; no averages.",
    "chart.draw_answer_bars() for the same counts as diverging bars.",
    "The steps between answers on a Likert scale need not be equal, so the median and the shares are the safe "
    "summaries (Jamieson 2004); averages of many items can work (Norman 2010), but simplydata leaves that choice to "
    "you and does not average single items.",
    ("jamieson2004", "norman2010"), "P2",
    "in_order= is required (at least 3 answers); answers not in it are refused and named; empty cells are left out "
    "with a note.")
BASIS["draw_answer_bars"] = _b(
    "Diverging stacked bars: the answers below the middle to the left of 0, those above it to the right, and the "
    "middle answer split across 0; two hues with grey in the middle.",
    "table.count_each(columns=, in_order=, in_percent=True) for the numbers.",
    "Diverging bars centred on the middle answer make agreement and disagreement comparable across questions "
    "(Heiberger & Robbins 2014).", ("heiberger2014",), "P2",
    "As table.count_each(columns=, in_order=); with an even number of answers the bars meet at 0 between the middle "
    "two.")
BASIS["table.use_survey_design"] = _b(
    "R survey::svydesign() with the columns given; options(survey.lonely.psu = \"adjust\") and nest = TRUE; from "
    "then on the survey words give design-based answers and the other statistics words refuse.",
    "table.use_survey_design() with no options turns it off.",
    "Analysing a complex sample as if it were a simple random sample gives standard errors that are too small "
    "(Lumley 2010; Korn & Graubard 1999). survey stops by default when a stratum has one cluster; \"adjust\" is the "
    "conservative option Lumley describes (Lumley 2010).",
    ("lumley2010", "korn1999", "lumley2004"), "P2",
    "Empty design cells and weights of 0 or less are refused; the printout says how the population sizes were read; "
    "a survey word refuses after rows were removed.")
_SURVEY_DF = ("A t interval on the design's degrees of freedom, not survey's own normal-curve confint(): with few "
              "clusters or strata the normal curve gives intervals that are too narrow (Korn & Graubard 1999).")
BASIS["table.find_average_of after use_survey_design()"] = _b(
    "The population average from R survey::svymean() (svyby() for groups), its standard error from the design, and "
    "a t interval on the design's degrees of freedom (degf).",
    "table.use_survey_design() off for the average of the rows.", _SURVEY_DF + " survey is Lumley's reference "
    "implementation (Lumley 2004).", ("lumley2004", "korn1999"), "P2",
    "Only column= and for_each_group_in= (one column) are taken; empty cells are left out as survey does.")
BASIS["table.find_total_of after use_survey_design()"] = _b(
    "The estimated population total from R survey::svytotal(), with a t interval on the design's degrees of freedom.",
    "table.use_survey_design() off for the total of the rows.", _SURVEY_DF, ("lumley2004", "korn1999"), "P2",
    "As find_average_of under a survey design.")
BASIS["table.find_median_of after use_survey_design()"] = _b(
    "The population median from R survey::svyquantile(qrule = \"math\") with Woodruff's interval on the design's "
    "degrees of freedom.",
    "find_percentile_of for other percents.",
    "Woodruff's method turns the interval of the distribution function into an interval for the quantile, which "
    "keeps the design (Woodruff 1952; Lumley 2010).", ("woodruff1952", "lumley2010"), "P3",
    "As find_average_of under a survey design.", "convention")
BASIS["table.find_percentile_of after use_survey_design()"] = _b(
    "As find_median_of under a survey design, at the percent given.", "test_method= and interval= are refused here.",
    "As table.find_median_of after use_survey_design().", ("woodruff1952", "lumley2010"), "P3",
    "As find_average_of under a survey design.", "convention")
BASIS["table.find_percent_of_rows_where after use_survey_design()"] = _b(
    "The population percent from R survey::svyciprop(method = \"logit\"), its interval worked out on the log-odds "
    "scale and on the design's degrees of freedom.",
    "table.use_survey_design() off for the exact interval of the rows.",
    "The logit interval stays between 0 and 100 % and keeps its coverage better than the plain Wald interval for "
    "survey proportions near 0 or 100 % (Korn & Graubard 1999; Lumley 2010).", ("korn1999", "lumley2010"), "P2",
    "One condition and for_each_group_in= are taken; shares of a total go to find_total_of.")
BASIS["table.count_rows after use_survey_design()"] = _b(
    "The estimated number in the population: R survey::svytotal() of a column of ones (the sum of the weights); with "
    "in_percent=True each group's share, svymean(~factor(group)).",
    "table.use_survey_design() off for the number of rows.",
    "Population counts and shares come from the weights and their design-based standard errors (Lumley 2010).",
    ("lumley2010",), "P3", "in_percent=True needs for_each_group_in=.", "convention")
BASIS["table.explain after use_survey_design()"] = _b(
    "A survey-weighted model from R survey::svyglm(): gaussian for numbers, quasibinomial for yes or no, "
    "quasipoisson for counts, with survey's t tests and intervals on the model's residual degrees of freedom.",
    "outcome= \"numbers\", \"yes or no\" or \"counts\".",
    "Design-based regression weights each row by its sampling weight and takes the standard errors from the design "
    "(Lumley 2010); the quasi families avoid the warnings that non-whole weights give in binomial and Poisson fits.",
    ("lumley2010",), "P3", "Only column=, using= and outcome= are taken; yes or no outcomes need yes/no, 1/0 or "
    "True/False.", "convention")
BASIS["table.compare_averages_of after use_survey_design()"] = _b(
    "The design-based t test of R survey::svyttest() for two groups.",
    "table.explain(column, using=[group]) for more than two groups.",
    "The difference and its standard error come from the design, so the test keeps its size under clustering and "
    "weighting (Lumley 2010).", ("lumley2010",), "P3", "Exactly two groups are needed.", "convention")
BASIS["table.compare_counts_of after use_survey_design()"] = _b(
    "Pearson's chi-square with the Rao-Scott correction, as an F test (R survey::svychisq(), statistic = \"F\").",
    "table.use_survey_design() off for the chi-square test of the rows.",
    "The plain chi-square test is too liberal on survey data; the Rao-Scott second-order correction keeps it close "
    "to its nominal size (Rao & Scott 1984).", ("rao1984",), "P2", "for_each_group_in= is required.")

# ---- Bayesian methods (S3d-3)
_BF_WHY = ("A Bayes factor says how much more likely the data are under one hypothesis than under the other, so it can "
           "also speak for no difference, which a p-value cannot (Rouder et al. 2009; Wagenmakers et al. 2018). The "
           "default prior widths are BayesFactor's (the field's reference software, also used by JASP for t tests); "
           "the Bayesian reporting guidelines ask for the prior to be stated and for its influence to be checked "
           "(Kruschke 2021), so the width is printed and prior_width= changes it. The interval comes from 10,000 "
           "posterior draws with a fixed seed, so it is the same on every run.")
_BF_CHECKS = ('the other options of the usual test are refused with test_method="bayesian"; prior_width= without '
    'test_method="bayesian" is refused; no p-value and no verdict words are printed.')
_BF_CHECKS_ALONE = _BF_CHECKS[0].upper() + _BF_CHECKS[1:]
BASIS["table.compare_averages_of test_method=\"bayesian\""] = _b(
    "The JZS Bayes factor t-test for two groups from R BayesFactor::ttestBF(), with a Cauchy prior of medium width "
    "(r = 0.707) on the effect size, and the 95 % credible interval of the difference from BayesFactor::posterior().",
    "prior_width=\"wide\" (1), \"ultrawide\" (1.414) or a number; leave out test_method= for Welch's t-test.",
    _BF_WHY + " A Bayes factor depends on the prior far more than the posterior does (Kass & Raftery 1995). Words "
    "such as \"moderate\" or \"strong\" for sizes of Bayes factor are conventions (the table of Lee & Wagenmakers "
    "2013, after Jeffreys), so simplydata prints the number and no such word.",
    ("rouder2009", "wagenmakers2018", "kruschke2021", "kass1995", "lee2013"), "P3", "Exactly two groups; " + _BF_CHECKS,
    "convention")
BASIS["table.compare_before_and_after test_method=\"bayesian\""] = _b(
    "The JZS Bayes factor paired t-test (R BayesFactor::ttestBF(after, before, paired = TRUE)), medium width, and the "
    "95 % credible interval of the average change.",
    "prior_width=\"wide\", \"ultrawide\" or a number; leave out test_method= for the paired t-test.",
    _BF_WHY, ("rouder2009", "wagenmakers2018", "kruschke2021"), "P3", "Both columns must hold numbers; " + _BF_CHECKS,
    "convention")
BASIS["table.compare_average_to test_method=\"bayesian\""] = _b(
    "The JZS Bayes factor one-sample t-test (R BayesFactor::ttestBF() on the values minus the number), medium width, "
    "and the 95 % credible interval of the average minus the number.",
    "prior_width=\"wide\", \"ultrawide\" or a number; leave out test_method= for the one-sample t-test.",
    _BF_WHY + " In BayesFactor 0.9.12-4.8 the draws of posterior() do not take the mu = of ttestBF() into account, "
    "so the number is taken away first; the Bayes factor is the same either way.",
    ("rouder2009", "wagenmakers2018", "kruschke2021"), "P3", _BF_CHECKS_ALONE,
    "convention")
BASIS["table.find_correlation_between test_method=\"bayesian\""] = _b(
    "The Bayes factor for a correlation from R BayesFactor::correlationBF(), with a stretched beta prior of medium "
    "width (1/3), and the 95 % credible interval of the correlation.",
    "prior_width=\"wide\" (0.577), \"ultrawide\" (1) or a number; leave out test_method= for Pearson's test.",
    _BF_WHY + " JASP's default width for correlations is 1, so its Bayes factors differ; the printout says so "
    "(Ly, Verhagen & Wagenmakers 2016).", ("ly2016", "wagenmakers2018", "kruschke2021", "rouder2009"), "P3",
    "Exactly two columns; " + _BF_CHECKS, "convention")
BASIS["table.compare_counts_of test_method=\"bayesian\""] = _b(
    "The Gunel-Dickey Bayes factor for a table of counts from R BayesFactor::contingencyTableBF(), with independent "
    "multinomial sampling and each group's total fixed (the groups are the rows), prior concentration 1, and each "
    "group's shares with 95 % credible intervals.",
    "leave out test_method= for the chi-square test.",
    "A Bayes factor for a table depends on how the data were collected; with groups chosen first (such as wards or "
    "exposure groups) each group's total is fixed, which is independent multinomial sampling (Gunel & Dickey 1974; "
    "Jamil et al. 2017). The printout names the sampling plan. Concentration 1 is BayesFactor's default; the "
    "Bayesian reporting guidelines ask for the prior to be stated (Kruschke 2021).",
    ("gunel1974", "jamil2017", "kruschke2021"), "P3", _BF_CHECKS_ALONE, "convention")
BASIS["table.explain test_method=\"bayesian\""] = _b(
    "A Bayesian regression from R rstanarm::stan_glm() (numbers, yes or no, counts) with rstanarm's default weakly "
    "informative priors scaled to the data, 4 chains of 2000 iterations and seed = with_seed; each effect as the "
    "posterior median with its central 95 % credible interval; rank-normalised R-hat and bulk and tail effective "
    "draws from the posterior package.",
    "grouped_by= for a mixed model (stan_glmer); leave out test_method= for the usual model.",
    "Weakly informative priors keep estimates stable without overruling the data (Gelman et al. 2008); the reporting "
    "guidelines ask for the priors, the convergence measures and the interval type to be stated (Kruschke 2021). "
    "The older R-hat misses some problems; the rank-normalised R-hat with the guide below 1.01 and at least 400 effective "
    "draws are the current recommendation (Vehtari et al. 2021). 4 chains of 2000 iterations are rstanarm's "
    "defaults.", ("gelman2008prior", "vehtari2021", "kruschke2021"), "P1",
    "Warnings come before any estimate when R-hat is not below 1.01, there are fewer than 400 effective draws or any "
    "divergent transition, each with what to do; options other than outcome=, grouped_by= and with_seed= are refused.")
BASIS["table.explain test_method=\"bayesian\", grouped_by="] = _b(
    "A Bayesian mixed model from R rstanarm::stan_glmer() with its own starting level for each group, (1 | group), "
    "and rstanarm's decov prior for the group spread; otherwise as explain(test_method=\"bayesian\").",
    "leave out test_method= for lme4.",
    "As explain(test_method=\"bayesian\"); every group's own level is checked for convergence too (Vehtari et al. "
    "2021), and the priors are printed (Kruschke 2021).",
    ("vehtari2021", "kruschke2021"), "P1", "One grouped_by= column.")
BASIS["table.check_model_of test_method=\"bayesian\""] = _b(
    "The posterior predictive check: the data against 50 sets made up by the fitted model (rstanarm "
    "posterior_predict()), as densities for numbers (R stats::density(), as bayesplot::ppc_dens_overlay) and as "
    "bars with the median and 90 % interval of the made-up counts for yes/no and counts (as bayesplot::ppc_bars).",
    "show=\"prior check\" for the prior predictive check (prior_PD = TRUE).",
    "Pictures of the data against data made up by the model show what a model misses better than one number, and the "
    "prior predictive check shows whether a prior allows impossible values (Gabry et al. 2019). 50 sets is what "
    "bayesplot's pp_check() draws by default. Posterior predictive checks are set out in Gelman et al. 2013 "
    "(chapter 6).", ("gabry2019", "gelman2013"), "P2",
    "The same convergence warnings as explain(test_method=\"bayesian\").")



# ---- Phase U1: the starting, table and number words that got an underneath entry (data handling, not methods)
BASIS["table.show_first_rows"] = _b(
    "Rows numbered from 0, as Python and pandas count; only the display changes.",
    "as_pandas() gives the table with pandas' own row labels (also from 0).",
    "Showing data, not a statistical method: numbering from 0 matches the positions the position words take "
    "(keep_rows_by_position, remove_rows_by_position) and Python's own counting.", (), "P5", "", "convention")
BASIS["table.describe_columns"] = _b(
    "Number columns get smallest, biggest and average; text columns the number of different values; empty cells "
    "(also blank text) are counted and left out; numbers are shown rounded to 2 decimals.",
    "find_summary_of() for more measures and full precision.",
    "A first look at the data, not a statistical method; the rounding is only for reading.", (), "P5", "",
    "starting value")
BASIS["table.sort_by"] = _b(
    "A stable sort (rows that tie keep their order), empty cells last in both directions.",
    "biggest_first=True; several columns for ties.",
    "Data preparation, not a statistical method: a stable sort makes the result the same every time, and empty "
    "cells last keeps them out of the way, as R order() does by default.", (), "P3", "", "convention")
BASIS["table.keep_rows_by_position"] = _b(
    "Positions counted from 0, as in Python; a run with to= keeps both ends; -1 is the last row.",
    "step= for every n-th row, a list for chosen rows, to=\"last\".",
    "Data preparation: Python, NumPy and pandas count from 0; one counting rule for simplydata and the Python around it avoids off-by-one errors where they meet. A run keeps both ends because \"rows 10 to 20\" means both, and to=\"last\" "
    "goes to the end.", (),
    "P5", "", "convention")
BASIS["table.fill_empty_cells_in"] = _b(
    "Fill with the value asked for: the average or median of the filled cells, the value above or below, or a "
    "line or curve between neighbours.",
    "with_value=, with_the=, sorted_by=, for_each_group_in=.",
    "simplydata never fills on its own: the user chooses how, and the sentence says how many cells were filled. "
    "Filling with one value makes the spread look smaller; multiple imputation (empty_cells=\"multiple "
    "imputation\" on the analysis words) keeps that uncertainty.", (), "P5", "", "starting value")
BASIS["table.turn_into_numbers"] = _b(
    "A comma between groups of three digits is a thousands mark, but not after a lone 0 (0,125); any other single comma "
    "is a decimal comma; cells "
    "that are not numbers become empty and are reported.",
    "sdata.table(..., decimal_mark=\",\", thousands_mark=\".\") when reading a file.",
    "Data preparation: the rule reads both English and European writing of numbers, and every cell that could not "
    "be read is reported, so nothing is lost silently.", (), "P4", "Cells that do not read as numbers are counted "
    "and up to 3 are shown.", "starting value")
BASIS["table.add_group_column"] = _b(
    "A value exactly on a cut goes into the higher group (a mark of 60 with cut_at=[40, 60, 80] is in the third "
    "group).",
    "rules= for groups by conditions.",
    "Data preparation: \"60 and above\" is how grade bands are usually written; pandas cut() and R cut() put the "
    "value in the lower group unless told right=FALSE.", (), "P5", "", "starting value")
BASIS["table.join_with"] = _b(
    'keep="matching rows" (an inner join, the default of pandas merge()); a column in both tables gets "_other" in '
    "the other table's copy.",
    "keep=\"all rows from this table\" or \"all rows from both\".",
    "Data preparation: the sentence says how many rows found a match and warns when a key is repeated in the other "
    "table, so rows are not doubled unnoticed. The \"_other\" is simplydata's own name.", (), "P4",
    "Keys of different kinds (text and numbers) are refused; repeated keys in the other table get a note.",
    "convention")
BASIS["table.save"] = _b(
    "The file holds only the columns, without row labels.",
    "The end of the file name chooses the type (.xlsx, .csv, .tsv, .parquet, .json).",
    "Data handling: row labels are pandas' own and not part of the data.", (), "P5", "", "convention")
BASIS["table.save in_sheet="] = _b(
    "The sheet is added to the Excel file and the other sheets are kept; a sheet of the same name is replaced; a "
    "file that does not exist is made with that one sheet.",
    "Without in_sheet=, the whole file is replaced by one sheet.",
    "Data handling: pandas' own append mode (ExcelWriter mode=\"a\", if_sheet_exists=\"replace\"); replacing the "
    "named sheet, not the file, keeps the other sheets, and simplydata says when it replaced one.", (), "P5",
    "Sheet names are checked with Excel's rules before the file is opened (at most 31 characters, none of "
    ": \\ / ? * [ ], no apostrophe at the start or end, not History, not the same name in other capitals), so a "
    "refused name leaves the file as it was.", "convention")
BASIS["table.add_missing_dates"] = _b(
    "Each group gets its own run of dates from its first to its last date; the table comes back sorted by the "
    "groups and the dates; rows with an empty group cell are a group of their own.",
    "between= to add dates before and after; every= the step.",
    "Data preparation: the new rows have empty cells, never made-up values, and the sentence says how many were "
    "added.", (), "P5", "Repeated dates and dates off the step are refused.", "starting value")
BASIS["table.add_rolling_column"] = _b(
    "A window of 3 rows (this row and the 2 just before it) unless window= says another length, in the order of "
    "sorted_by=, within each group; a window that is not full, or has an empty cell, gives an empty cell.",
    "window=, show=, centre=True, window=\"7 days\".",
    'As pandas rolling() and R zoo::rollapply(align = "right"): a trailing window uses only what is known at each '
    "row. Neither package has a default length; the 3 is simplydata's own starting "
    "value.", (), "P5", "", "starting value")
BASIS["nums.find_average"] = _b(
    "The mean, empty values skipped.",
    "remove_empty_numbers() first, to see how many there were.",
    "As R mean(na.rm = TRUE) and pandas: the sentence says how many numbers were used.", (), "P3", "",
    "convention")
BASIS["nums.keep_each_number_that"] = _b(
    "is_above= is strictly above; empty values match only is_empty=True.",
    "is_at_least=, is_between= (both ends included) and the other conditions.",
    "The same conditions as table.keep_rows_where, so one rule holds everywhere.", (), "P5", "", "starting value")
BASIS["dist.find_percentile"] = _b(
    "The value with that percent below it; for counts, the smallest count with at least that share at or below "
    "it.",
    "find_cut_off() and find_middle_range() for the other questions.",
    "As R's q functions (qnorm, qbinom ...): the answer is written with the same call in R.", (), "P3", "",
    "convention")
BASIS["sdata.table"] = _b(
    "The separator of a text file is guessed from the file.",
    "separator=, decimal_mark=, thousands_mark=, empty_values=, skip_rows=, encoding=.",
    "Reading data: files from other countries use ; or tabs; every guess can be set by hand.", (), "P5", "",
    "starting value")
BASIS["sdata.get_example"] = _b(
    "Date columns are read as dates.",
    "sdata.get_example() lists the tables.",
    "Practice data: dates read as dates let the date words work at once.", (), "P5", "", "starting value")
BASIS["sdata.number_list"] = _b(
    "With to=, the end is included; the count of steps allows a little room for rounding.",
    "step=, how_many= (evenly spaced, as np.linspace).",
    "Making numbers: \"1 to 10\" includes 10 in everyday speech and in R's seq(); NumPy's arange leaves the end "
    "out and can overshoot with a decimal step.", (), "P5", "", "convention")
BASIS["sdata.number_grid"] = _b(
    "A list is cut into rows, row after row.",
    "rows= or columns=; a list of rows for a grid as it is.",
    "As NumPy's reshape (order \"C\"), which reads a list the way text is read; R's matrix() fills by column "
    "unless byrow = TRUE.", (), "P3", "", "convention")
BASIS["sdata.distribution"] = _b(
    "Parameters with plain names (average=, standard_deviation=, tries=, chance=), turned into SciPy's.",
    "R's names (mean=, sd=, size=, prob=) work too; any SciPy distribution by its SciPy name.",
    "The parameters are R's, so the answers match R's d/p/q/r functions, which each sentence names. SciPy does "
    "the sums (Virtanen et al. 2020).", ("virtanen2020",), "P3", "",
    "convention")
BASIS["sdata.make_random_numbers"] = _b(
    "NumPy's random generator (default_rng) with the seed given; whole numbers include both ends.",
    "with_seed= for the same numbers every time.",
    "NumPy recommends its Generator over the old global seed; \"between 1 and 6\" includes 6, like a dice.", (),
    "P3", "", "convention")
# batch 32 (S1, approved by Manish 2026-11-28): spread-out points
BASIS["sdata.make_spread_out_points"] = _b(
    "Sobol' points scrambled, as SciPy stats.qmc.Sobol gives them by default (a random linear matrix scramble with a "
    "digital shift), with the seed given; the points lie in the unit square (or cube) unless between= gives ends.",
    "\"halton\", \"latin hypercube\", \"poisson disk\", \"normal\" or \"multinomial\"; with_seed= for the same "
    "points every time.",
    "SciPy's own default: scrambling keeps the evenness of Sobol' points and lets the seed give independent "
    "repetitions, which bare Sobol' points cannot; the points agree with SciPy's for the same seed.", (), "P3",
    "how_many= that is not a power of 2 gets a note (SciPy's warning: the points are a little less even).",
    "convention")
BASIS['sdata.make_spread_out_points kind="poisson disk"'] = _b(
    "No two points closer than 0.05 of the unit square or cube (SciPy PoissonDisk's own radius), before between= "
    "moves them.",
    "\"sobol\" or \"halton\" when every point asked for is needed.",
    "SciPy's own default radius; we know of no published rule for it. When the space is full SciPy gives fewer "
    "points, and simplydata says so.", (), "P5", "A note when fewer points fit than how_many= asked for.", "convention")
BASIS['sdata.make_spread_out_points kind="latin hypercube"'] = _b(
    "SciPy stats.qmc.LatinHypercube with the seed given: each direction is cut into how_many= equal slices, and each "
    "slice holds exactly one point.",
    "\"sobol\" or \"halton\" for points that are even in every direction together, not only one at a time.",
    "Latin hypercube sampling (McKay, Beckman & Conover 1979) spreads a few runs over the whole range of every "
    "input, which a plain random sample does not promise; SciPy's own settings are kept.", ("mckay1979",), "P3",
    "", "convention")
BASIS["sdata.make_run_of_dates"] = _b(
    "Month, quarter and year steps are counted from the first date, staying on its day or on the month's last "
    "day when the month is shorter.",
    "every=, to= or how_many=.",
    "As pandas DateOffset and Polars \"1mo\" counted from the start; R's seq(by = \"month\") runs over into the "
    "next month instead.", (), "P5", "", "convention")

# ---- Phase U batch 2: the chart words that got an underneath entry (how a chart looks, not a statistical method)
BASIS["save"] = _b(
    "300 dots per inch with the empty edges trimmed; a chart is 8 x 6 inches unless set_size() says otherwise; "
    ".tif files are packed without loss (LZW).",
    "quality=\"high\" (600 dots per inch), resolution= any value, set_size() for an exact size.",
    "Showing results, not a method: 300 dots per inch is the usual lowest sharpness journals ask for line art "
    "and photos, and lossless packing keeps every pixel.", (), "P5", "resolution= below 10 and pictures of 65,536 "
    "pixels or more on a side are refused.", "starting value")
BASIS["write_title_on_top"] = _b(
    "One chart: the title of its axes. Several panels: one bold title over the whole figure.",
    "label_x(), label_y() and write_caption_at_bottom() for the other words.",
    "Showing results: a title over several panels belongs to the figure, so it is not repeated on each panel.",
    (), "P5", "", "starting value")
BASIS["label_x"] = _b(
    "One chart: the label of its x-axis. Several panels: their own x labels are cleared and one bold label goes "
    "under them all.",
    "label_y() for the other axis.",
    "Showing results: one shared label is easier to read than the same words under every panel.", (), "P5", "",
    "starting value")
BASIS["label_y"] = _b(
    "One chart: the label of its y-axis. Several panels: their own y labels are cleared and one bold label goes "
    "beside them all.",
    "label_x() for the other axis.",
    "Showing results: one shared label is easier to read than the same words beside every panel.", (), "P5", "",
    "starting value")
BASIS["rotate_labels_x"] = _b(
    "45 degrees, each name lined up by the end nearest its tick and turned about that end.",
    "Any angle from -360 to 360, such as 90 to stand the names up.",
    "Showing results: lined up by its end, a turned name stays under its own bar; matplotlib's centred names "
    "drift sideways.", (), "P5", "", "starting value")
BASIS["write_caption_at_bottom"] = _b(
    "Under the x-axis label, in letters 0.8 of the text size and slightly faded.",
    "write_note() for words inside the chart.",
    "Showing results: smaller, softer letters mark the caption as a note, not a label, and hanging it from the "
    "label keeps it clear of turned tick names.", (), "P5", "", "starting value")
BASIS["use_font_size"] = _b(
    "Every size grows by the same share (the size asked for over the style's text size), so the title stays the "
    "biggest.",
    "use_style(\"presentation\") or \"school\" for bigger words and thicker lines together.",
    "Showing results: keeping the steps between title, labels and tick names keeps the order of importance.",
    (), "P5", "Sizes outside 4 to 60 are refused.", "starting value")
BASIS["use_colour"] = _b(
    "The exact colour asked for, for every chart type without groups.",
    "use_colours() for groups; colour= on one chart type.",
    "Showing results: seaborn dulls bar colours a little by default; simplydata draws the colour named.", (),
    "P5", "A misspelt colour name gets the closest known name as a suggestion.", "convention")
BASIS["put_legend_at_bottom"] = _b(
    "Outside the chart, below the x-axis label, in one row (up to 6 entries in a row).",
    "put_legend_at_top(), put_legend_on_left(), put_legend_on_right(), hide_legend().",
    "Showing results: outside the chart a legend covers no data; entries of every panel are gathered into one.",
    (), "P5", "", "starting value")
BASIS["put_legend_on_left"] = _b(
    "Outside the chart, beside the y-axis label.",
    "put_legend_at_bottom(), put_legend_at_top(), put_legend_on_right(), hide_legend().",
    "Showing results: outside the chart a legend covers no data.", (), "P5", "", "starting value")
BASIS["hide_legend"] = _b(
    "The legends of every panel and of a second y-axis are removed.",
    "show_legend() brings it back; write_names_on_dots() labels groups on the chart.",
    "Showing results: the user asks for it; colour is then no longer explained, so it suits charts whose groups "
    "are named in another way.", (), "P5", "", "starting value")
BASIS["order_x"] = _b(
    "The rows are put in the order named with a stable sort, so every chart type and later step follows it; "
    "groups not named come after.",
    "biggest_first=True or False; month and weekday names come in calendar order without asking.",
    "Showing results: ordering the rows, not one chart call, keeps bars, colours, lines and dots in the same "
    "order, and a stable sort changes nothing else.", (), "P5", "Names that are not in the column are refused.",
    "starting value")
BASIS["use_style"] = _b(
    "\"paper\": 12-point text, no top and right lines, light grid lines across, Okabe-Ito colours.",
    "\"school\", \"presentation\" (bigger words, thicker lines) and \"dark\".",
    "Showing results: the style is a set of matplotlib settings used only while the chart is drawn and saved, so "
    "other charts are never changed.", (), "P5", "", "convention")
BASIS["draw_lines"] = _b(
    "Each point is the average of its rows, with no band unless error= asks for one; straight lines between the "
    "points.",
    "show= for another summary, error= for a band, joined_by= for curves or steps, with_dots=True.",
    "As for bars: no interval is drawn that was not asked for (seaborn's own default is a bootstrap interval that "
    "changes from run to run), and a printed line names the band that is drawn.", (), "P5",
    "error= works only with show=\"average\".", "starting value")
BASIS["write_numbers_on_bars"] = _b(
    "Each value just past the end of its bar (past its error bar), no decimals and a comma for thousands; stacked "
    "bars get the number in the middle of each piece.",
    "with_decimals= from 0 to 6.",
    "Showing results: whole numbers keep the chart readable, and a little room is added so the numbers stay "
    "inside it.", (), "P5", "", "starting value")
BASIS["set_range_y"] = _b(
    "The y-axis runs from low to high; None keeps that end where matplotlib put it, and a flipped axis stays "
    "flipped.",
    "set_range_x(); flip_y().",
    "Showing results: the user chooses the range; a range below 0 on a log scale is refused.", (), "P5",
    "An empty range, or low above high, is refused with the right order written out.", "convention")
BASIS["draw_line_at_y"] = _b(
    "A grey dashed line 1.5 points wide, above bars and below dots; its label just outside the right edge.",
    "dashed=False, colour=, thickness=, labelled=.",
    "Showing results: a quiet line marks a reference value without hiding the data, and a label outside the "
    "chart covers nothing.", (), "P5", "", "starting value")
BASIS["draw_line_at_x"] = _b(
    "A grey dashed line 1.5 points wide; its label standing up along the line, near the top.",
    "dashed=False, colour=, thickness=, labelled=.",
    "Showing results: a quiet line marks a reference value without hiding the data.", (), "P5", "",
    "starting value")
BASIS["shade_between_y"] = _b(
    "A light grey band (20 % solid) behind everything else on the chart.",
    "colour=; shade_between_x() for a band across.",
    "Showing results: a pale band behind the data marks a range without hiding any dot or line.", (), "P5", "",
    "starting value")
BASIS["use_log_scale_y"] = _b(
    "The log scale is set before drawing, so ranges and ticks are worked out on it.",
    "use_log_scale_x().",
    "Showing results: setting it first stops matplotlib from undoing later ranges and ticks; zero and negative "
    "values, which a log scale cannot show, are refused with the count of them.", (), "P5", "", "convention")
BASIS["write_ticks_y_as"] = _b(
    "\"percent\" treats the numbers as out of 100; decimals chosen by matplotlib unless with_decimals= says.",
    "out_of=1 for shares, \"thousands\", \"scientific\", \"plain\", or how a date should look.",
    "Showing results: the user names the format; only the tick words change, never the data.", (), "P5",
    "A number format on a date axis, or on group names, is refused.", "convention")
BASIS["set_size"] = _b(
    "Inches, as matplotlib measures; centimetres and millimetres are turned into inches; a saved file is exactly "
    "that size.",
    "unit=\"cm\", \"mm\" or \"pixels\".",
    "Showing results: journals give sizes in centimetres or millimetres, so they are taken as written.", (), "P5",
    "", "convention")
BASIS["write_note"] = _b(
    "Just above the place, on a soft background in the chart's own colour; with_arrow=True moves it 40 points "
    "towards the middle with an arrow.",
    "with_arrow=True; on bar charts x can be the name under a bar.",
    "Showing results: the soft background keeps the words readable over lines and bars.", (), "P5", "",
    "starting value")
BASIS["draw_one_chart_for_each_group_in"] = _b(
    "Up to 3 small charts in a row, about 4 x 3.3 inches each, sharing their axis ranges, named by their group; "
    "their axis names and titles lined up across the rows and columns (matplotlib Figure.align_labels and "
    "align_titles), and the room between them chosen by constrained layout.",
    "per_row=, down= and across=, same_x=False, same_y=False, gap= the room between them in points.",
    "Showing results: small charts on the same scale can be compared at a glance; their own ranges would hide "
    "differences in size. Names that line up read as one figure, whatever the width of each chart's numbers.",
    (), "P5", "", "starting value")
# matplotlib gaps (2026-12-05): the new defaults of batches 3 and 5
BASIS["draw_one_chart_for_each_group_in same_z="] = _b(
    "same_z=True: the small 3D charts share their height range (matplotlib Axes3D sharez), as same_x=True and "
    "same_y=True share x and y.",
    "same_z=False lets each small 3D chart choose its own height range.",
    "Showing results: small charts on the same scale can be compared at a glance, the reason same_x and same_y are "
    "on; the height of a 3D chart is its main value.", (), "P5", "Only on 3D charts; same_z=False on flat charts "
    "stops.", "starting value")
BASIS["draw_border_round_page"] = _b(
    "A grey line 1 point wide round the whole page (matplotlib Figure.patch edge colour and line width).",
    "colour= any colour, thickness= any width in points.",
    "Showing results: a thin grey line marks the edge of the page without drawing the eye from the chart.", (), "P5",
    "", "starting value")
BASIS["draw_oval"] = _b(
    "angle=0: the oval's width along the x-axis and its height along the y-axis, as matplotlib patches.Ellipse.",
    "angle= in degrees turns it anticlockwise.",
    "Matching the package: matplotlib's Ellipse starts unturned.", (), "P3", "width= and height= above 0.",
    "convention")
BASIS["sdata.put_side_by_side"] = _b(
    "Each chart in a part of the figure of its own, at 3/4 of its size, with its own ranges.",
    "same_x=True, same_y=True, with_letters=True.",
    "Showing results: a part of its own keeps each chart's title, labels and legend with it.", (), "P5", "",
    "starting value")
BASIS["sdata.put_one_above_other"] = _b(
    "Each chart in a part of the figure of its own, at 3/4 of its size, with its own ranges.",
    "same_x=True (suits time series), same_y=True, with_letters=True.",
    "Showing results: a part of its own keeps each chart's title, labels and legend with it.", (), "P5", "",
    "starting value")
BASIS["sdata.put_in_rows_and_columns"] = _b(
    "2 charts in a row, each in a part of the figure of its own at 3/4 of its size; a page title adds half an "
    "inch.",
    "per_row=, same_x=True, same_y=True, with_letters=True.",
    "Showing results: a part of its own keeps each chart's title, labels and legend with it.", (), "P5", "",
    "starting value")
BASIS["add_second_y"] = _b(
    "A second y-axis on the right in the first colour the chart does not use yet; one value per x (the average "
    "of its rows); the first chart kept in front.",
    "drawn_as=\"lines\", \"bars\" or \"dots\"; colour=; labelled=.",
    "Showing results: two y-axes are easy to misread, so the second axis, its label and its tick numbers are all "
    "written in the colour of its data, and one legend holds both.", (), "P5",
    "Sideways bars are refused: they have no y numbers to share.", "starting value")
BASIS["animate"] = _b(
    "One picture for each value, smallest first, 0.8 seconds each, every picture with the axis ranges of the "
    "whole data; saved as .gif at 100 dots per inch.",
    "seconds_per_frame=, build_up=True.",
    "Showing results: fixed ranges keep the bars and dots from jumping about, so the change between pictures is "
    "the change in the data.", (), "P5", "A column with fewer than 2 values is refused.", "starting value")

# ---- Phase U3, batch 6: statistics and distribution words
BASIS["table.compare_shapes_of two groups"] = _b(
    "Two groups: the two-sample Kolmogorov-Smirnov test, exact while the groups make fewer than 10000 pairs of "
    "values; with tied values the exact p-value comes from R ks.test(), which allows for the ties.",
    "Three or more groups get the k-sample Anderson-Darling test; the groups can be cut down to two with "
    "keep_rows_where().",
    "Kolmogorov-Smirnov is the standard test of two whole distributions (Smirnov 1948; Massey 1951). SciPy's exact "
    "p-value "
    "assumes no ties, so with ties the p-value of R, which counts them, is used: the field's standard software "
    "decides.",
    ("smirnov1948", "massey1951"), "P3", "The printout says when the p-value came from R because of tied values.",
    "convention")
BASIS["table.compare_to_truth a column of numbers"] = _b(
    "Higher scores count as positive, said before the ROC curve is made (pROC direction = \"<\"); the AUC with "
    "DeLong's interval; the best cut-off by Youden's index.",
    "positive_when=\"lower\"; cut_off= for a chosen cut-off.",
    "DeLong's interval needs no assumption about the shape of the scores (DeLong et al. 1988). Fixing the "
    "direction first keeps a score that works the wrong way round from looking good, as pROC's own guess would "
    "make it; Youden's index is the usual summary of a cut-off (Youden 1950). The AUC is the chance that a person "
    "with the condition scores higher than one without (Hanley & McNeil 1982).",
    ("delong1988", "youden1950", "hanley1982"), "P5", "An AUC below 0.5 gets a note that suggests positive_when=.")
BASIS["table.find_agreement_between columns of numbers"] = _b(
    "The intraclass correlation from R psych::ICC(lmer = FALSE): two-way, absolute agreement, one rater (ICC(A,1), "
    "Shrout and "
    "Fleiss' ICC(2,1)).",
    "raters=\"these only\" or \"different per row\"; checking_for=\"consistency\"; of=\"average of raters\"; "
    "test_method=\"lin\".",
    "The ICC form must be chosen and named; ICC(A,1) is the form for raters who are a sample of possible raters "
    "when single ratings will be used (Shrout & Fleiss 1979; McGraw & Wong 1996; Koo & Li 2016). The one-way model, "
    "the default of R irr::icc(), would ignore that the same raters scored every row.",
    ("shrout1979", "mcgraw1996", "koo2016"), "P1", "The form is always printed beside the value.")
BASIS["dist.find_density_at"] = _b(
    "The height of the SciPy density (pdf) at the value, with the parameters under R's names (shape, rate) turned "
    "into SciPy's (a, scale = 1 / rate).",
    "A list of values; distribution.find_chance_that_value() for a chance.",
    "R's names are the ones most textbooks and papers use; turning them into SciPy's is bookkeeping, not a "
    "statistical choice.", (), "P3", "Count distributions are refused: they have no density.", "convention")
BASIS["dist.find_cut_off"] = _b(
    "The value with a chance above it is SciPy's inverse survival function isf(), not ppf(1 - chance); the value "
    "with a chance below it is ppf().",
    "with_chance_below=; a list of chances.",
    "1 - chance loses digits when the chance is tiny; isf() keeps them. This is numerical care, not a statistical "
    "choice.", (), "P3", "Chances outside 0 to 1 are refused, with find_percentile() offered for percents.",
    "convention")
BASIS["dist.find_middle_range"] = _b(
    "The middle percent with equal tails: half of the rest is cut off at each end (ppf() of it for the lower end, "
    "the same share from the top for the upper end).",
    "Any percent above 0 and below 100.",
    "Equal tails are the usual way to give a middle range (R qnorm(c(0.025, 0.975)) gives the same); the shortest "
    "range would differ for skewed distributions.", (), "P3",
    "A percent of 0, 100 or outside them is refused.", "convention")
BASIS["dist.find_average"] = _b(
    "The mean of the SciPy distribution, with R's parameter names turned into SciPy's.",
    "distribution.show_summary() for every summary at once.",
    "The average of a distribution is a fact of the distribution; only the names need care.", (), "P3",
    "A distribution with no finite average (heavy tails) gets a sentence that says so.", "convention")
BASIS["dist.find_median"] = _b(
    "The median of the SciPy distribution (its 50 % point), with R's parameter names turned into SciPy's.",
    "distribution.find_percentile(50) gives the same.",
    "A fact of the distribution; only the names need care.", (), "P3", "", "convention")
BASIS["dist.find_standard_deviation"] = _b(
    "The standard deviation of the SciPy distribution itself (no sample, so no n - 1), with R's parameter names "
    "turned into SciPy's.",
    "distribution.find_variance() for its square.",
    "A fact of the distribution; only the names need care.", (), "P3",
    "A distribution with no finite spread gets a sentence that says so.", "convention")
BASIS["dist.find_variance"] = _b(
    "The variance of the SciPy distribution, with R's parameter names turned into SciPy's.",
    "distribution.find_standard_deviation() for its square root.",
    "A fact of the distribution; only the names need care.", (), "P3",
    "A distribution with no finite variance gets a sentence that says so.", "convention")
BASIS["dist.show_summary"] = _b(
    "One row: average, median, standard deviation, variance, skewness, excess kurtosis (0 for the normal "
    "distribution), entropy in nats and the lowest and highest possible values, all from SciPy.",
    "The single distribution words for one number each.",
    "Excess kurtosis is the form SciPy and most software give, so 0 means as heavy-tailed as the normal "
    "distribution. Forbes et al. 2010 list these properties for the common families.", ("forbes2010",), "P3",
    "An entropy SciPy cannot work out is left empty.", "convention")
BASIS["dist.make_random_numbers"] = _b(
    "NumPy's generator (PCG64) with no seed, so every call draws new numbers, as SciPy's rvs() and R's rnorm().",
    "with_seed= any whole number for the same numbers every time; rows= and columns= for a grid.",
    "A fixed default seed made every draw the same, so a loop of draws silently reused one sample; the printout says "
    "whether a seed was used, and that R's generator "
    "differs, so R's numbers will not match. The generator is NumPy's (Harris et al. 2020); learning about a "
    "distribution from numbers drawn at random is the Monte Carlo method (Metropolis & Ulam 1949).",
    ("harris2020", "metropolis1949"), "P3", "", "starting value")
BASIS["dist.draw_chart"] = _b(
    "The density curve from the 0.1 % to the 99.9 % point at 200 evenly spaced places; bars of each chance for "
    "count distributions.",
    "show=\"cumulative\"; between= for another range.",
    "Showing results: the middle 99.8 % holds the whole visible curve without long flat tails.", (), "P5", "",
    "starting value")
BASIS["dist.turn_into_table"] = _b(
    "One row: the distribution's name and its parameters under their plain names; parameters not given are "
    "left out; a fitted distribution adds its standard errors, log-likelihood, AIC and BIC.",
    "distribution.show_parameters() for a dictionary.",
    "Bookkeeping, not a method: the plain names are the ones the user typed.", (), "P5", "", "starting value")
# ---- Phase U3, batch 7: time series, cycles, waves and systems
BASIS["nums.find_each_dip_that"] = _b(
    "Every local minimum: SciPy signal.find_peaks on minus the numbers (as R pracma::findpeaks(-x) for dips without "
    "flat bottoms); positions from 0, as SciPy gives them, widths halfway down each dip.",
    "is_at_most=, apart=, stands_out_by=, wide_at_least=, time_step=.",
    "A dip is a peak turned upside down, so the same neutral start as find_each_peak_that: no threshold unless you "
    "give one. These are SciPy's definitions.", (), "P3", "", "convention")
BASIS["table.find_each_dip_that"] = _b(
    "Every local minimum, as numbers.find_each_dip_that; apart= and wide_at_least= in units of sorted_by, turned into "
    "readings rounded to 9 decimals.",
    "is_at_most=, apart=, stands_out_by=, wide_at_least=, for_each_group_in=.",
    "As table.find_each_peak_that. Rounding the number of readings keeps floating point from making SciPy's distance "
    "one reading longer.", (), "P3", "Empty cells are never dips; apart= and wide_at_least= need even spacing.",
    "convention")
BASIS["table.add_envelope_column"] = _b(
    "The envelope: the size of the analytic signal from the Hilbert transform (SciPy signal.hilbert, as R "
    "gsignal::hilbert), in order of sorted_by=.",
    "show=\"phase\" (degrees, unwrapped) or \"frequency\"; for_each_group_in=.",
    "The analytic signal is the standard way to read the size of a wave at each moment; it is SciPy's and R "
    "gsignal's definition.", (), "P3", "The readings must be evenly spaced and filled in.", "convention")
BASIS["nums.take_fourier_transform"] = _b(
    "The half spectrum (SciPy rfft, frequency 0 up to the highest the readings can show), sizes and phases in degrees.",
    "show=\"all\" (SciPy fft, negative frequencies too); time_step=.",
    "For real numbers the negative frequencies mirror the positive ones, so the half spectrum holds everything. "
    "Degrees are easier to read than radians.", (), "P3", "Empty values are refused.", "convention")
BASIS["sdata.find_inverse_fourier_transform"] = _b(
    "SciPy irfft with the number of readings remembered from the transform (ifft for a full spectrum).",
    "None: the table says which transform it came from.",
    "An odd number of readings cannot be told from the half spectrum, so the count travels with the table and a "
    "round trip gives the numbers back.", (), "P3", "A table that did not come from take_fourier_transform is refused.",
    "convention")
BASIS["nums.convolve_with"] = _b(
    "Every overlap (keep=\"all\": n + m - 1 numbers), SciPy signal.convolve(mode=\"full\").",
    "keep=\"same\" (the middle n) or \"overlap\" (only full overlaps).",
    "The full convolution loses nothing; it is SciPy's and NumPy's default and R convolve(type = \"open\").", (), "P3",
    "", "convention")
BASIS["nums.change_time_step"] = _b(
    "Fourier resampling (SciPy signal.resample) to the number of readings that fills the same time.",
    "test_method=\"polyphase\" (resample_poly) or \"filter then keep\" (decimate).",
    "Fourier resampling keeps every frequency the new time step can show; it treats the recording as repeating, so "
    "the other methods are offered for recordings whose ends differ.", (), "P5",
    "A new step that would leave no readings is refused; a step that cannot be exact is said.", "convention")
BASIS["sdata.make_wave"] = _b(
    "Times from 0 in steps of time_step=; a square wave high for half of each cycle; SciPy signal's wave shapes.",
    "shape=\"sine\", \"sawtooth\", \"chirp\", \"pulse\", \"impulse\"; high_share=, rising_share=, sweep=.",
    "Half high is the usual square wave (SciPy's duty=0.5 default); starting at time 0 is SciPy's and R gsignal's "
    "convention.", (), "P3", "how_many= and frequency= must be above 0.", "convention")
BASIS["sdata.make_window_shape"] = _b(
    "The symmetric window (SciPy get_window(fftbins=False)), as R gsignal::hann and NumPy hanning.",
    "periodic=True (the version used inside spectra, SciPy's own default).",
    "A window you look at or use as a filter is normally symmetric; the periodic one is for spectra, where SciPy "
    "uses it on its own.", (), "P3", "An unknown window name is refused with a list of common ones.", "convention")
BASIS["sdata.system"] = _b(
    "The transfer function with the bottom's first coefficient scaled to 1, as SciPy's TransferFunction keeps it.",
    "numerator=/denominator=, poles=/zeros=/gain=, a=/b=/c=/d=; time_step= for a system in steps.",
    "Scaling the first coefficient to 1 gives every system one way to be written, so the same system always prints "
    "the same.", (), "P3", "An improper formula (top of higher power than the bottom) is refused.", "convention")
BASIS["system.find_step_response"] = _b(
    "200 evenly spaced times from 0 to until= (SciPy chooses the end from the poles when until= is left out).",
    "until=, how_many=, time_points=.",
    "200 points draw a smooth curve for most systems; SciPy's own choice of end time follows the slowest pole.", (),
    "P5", "time_points= must start at 0 and be evenly spaced.", "starting value")
BASIS["system.find_impulse_response"] = _b(
    "200 evenly spaced times from 0 to until=, as find_step_response.", "until=, how_many=, time_points=.",
    "As system.find_step_response.", (), "P5", "As system.find_step_response.", "starting value")
BASIS["system.find_response_to"] = _b(
    "The system starts at rest and each input holds until the next time (zero order hold, SciPy lsim(interp=False)); "
    "the times from the step the inputs remember.",
    "time_points=.",
    "A zero order hold is what a computer that reads and acts in steps does, and R control::lsim does the same; "
    "SciPy's own default joins the inputs by straight lines.", (), "P3",
    "Inputs whose time step differs from a system in steps are refused, with the line that fixes it.", "convention")
BASIS["system.find_frequency_response"] = _b(
    "200 frequencies evenly spaced on a log scale, in radians per second (cycles per unit of time for a filter); the "
    "phase unwrapped.",
    "between=, how_many=, unit=\"cycles per second\".",
    "Radians per second is the unit of R control, SciPy and MATLAB; an unwrapped phase shows the delay growing "
    "instead of jumping by 360 degrees.", (), "P3", "Frequencies above what a system in steps can show are refused.",
    "convention")
BASIS["system.find_poles"] = _b(
    "Each pole with its distance from 0, damping ratio and natural frequency, as R control::damp.",
    "None.",
    "The damping ratio and natural frequency say how a pole moves the output; R control::damp's definitions are the "
    "textbook ones.", (), "P3", "", "convention")
BASIS["system.check_if_stable"] = _b(
    "Stable only when every pole lies strictly inside: a real part below 0 (inside the unit circle in steps).",
    "None.",
    "A pole on the edge gives an output that never settles, so it does not count as stable (bounded-input, "
    "bounded-output stability).", (), "P3", "", "convention")
BASIS["system.find_steady_gain"] = _b(
    "The formula at s = 0 (z = 1 in steps), as R control::dcgain.", "None.",
    "Where the output settles for a constant input of 1 is the formula at zero frequency; simplydata says when the "
    "output never settles there.", (), "P3", "A pole at s = 0 gives a gain without limit, and a system that is not "
    "stable is named.", "convention")
BASIS["system.turn_into_steps"] = _b(
    "Zero order hold (the input stays constant between steps), as R control::c2d.",
    "test_method=\"bilinear\", \"forward difference\", \"backward difference\".",
    "The zero order hold matches what a computer that acts in steps does, and it is R control's and MATLAB's c2d "
    "default.", (), "P3", "A system already in steps is refused.", "convention")
BASIS["system.feed_into"] = _b(
    "In series the formulas multiply, as R control::series.", "add() for side by side, add_feedback() for a loop.",
    "That is what joining two systems in series means; there is no other choice.", (), "P3",
    "Systems of different kinds (continuous and in steps) are refused.", "convention")
BASIS["system.add"] = _b(
    "Side by side the formulas add over a common bottom, as R control::parallel.", "feed_into() for in series.",
    "That is what joining two systems in parallel means.", (), "P3",
    "Systems of different kinds (continuous and in steps) are refused.", "convention")
BASIS["system.add_feedback"] = _b(
    "Negative feedback through 1 (the output itself): G / (1 + G H) with H = 1, as R control::feedback.",
    "through= another system; sign=\"positive\".",
    "Negative unity feedback is the usual control loop and R control's default.", (), "P3",
    "Systems of different kinds are refused.", "convention")
BASIS["system.turn_into_table"] = _b(
    "The transfer function: one row per power, highest first, the top padded with zeros.",
    "form=\"state space\" (SciPy tf2ss, as R control::tf2ss) or \"poles and zeros\".",
    "Highest power first is how SciPy, R control and MATLAB write the coefficients; padding puts the top and bottom "
    "of each power on one row.", (), "P3", "", "convention")
BASIS["draw_lag_dots"] = _b(
    "Each value against the value rows_back=1 earlier, in the order of sorted_by=, with a dashed 1:1 line from the "
    "smallest to the biggest value.",
    "rows_back= a number or a list (one colour each), transparency=.",
    "As R lag.plot: dots near the 1:1 line show values like the ones before them. One row back is R's default.", (),
    "P3", "rows_back= must be whole numbers of 1 or more.", "convention")
BASIS["system.draw_chart"] = _b(
    "The Bode chart: gain in decibels and the unwrapped phase in degrees against frequency on a log scale, 200 "
    "frequencies SciPy picks from the poles and zeros, in two panels.",
    "show=\"step\", \"impulse\", \"poles and zeros\", \"nyquist\"; between=, until=, unit=.",
    "The Bode chart is the usual first look at a system, as R control::bode and MATLAB bode draw it.", (),
    "P3",
    "Options that do not go with the chosen show= are refused.", "convention")
# ---- Families for 100 %, batches 17-18 (plan 2.7, approved by Manish 2026-11-28): scipy.signal's filter design,
# system forms, spectra over time, waves and phase locking. SciPy's own defaults unless the entry says otherwise.
BASIS['nums.keep_each_frequency_that test_method="fir"'] = _b(
    "SciPy firwin: 101 weights and a Hamming window, run both ways.",
    "how_many_weights=, window_shape=; test_method=\"fir least squares\", \"fir equiripple\", \"fir frequency "
    "sampling\"; find_steepness_for= picks the length by the Kaiser rule.",
    "The window method is SciPy's and MATLAB's first FIR design; the Hamming window is firwin's default. 101 weights "
    "is a starting length, not a published rule; find_steepness_for= works it out from the losses asked.",
    (), "P3", "An even number of weights is refused (an odd one works for every kind of band).", "starting value")
BASIS['nums.keep_each_frequency_that test_method="fir least squares"'] = _b(
    "SciPy firls with the cutoff in the middle of transition_width=, equal weight in each band.",
    "transition_width=, how_many_weights=.",
    "SciPy firls with its default weights, as R gsignal::firls; the cutoff in the middle of the change follows "
    "SciPy kaiserord's documentation.",
    (), "P3", "transition_width= is needed, and bands that would overlap or leave 0 to half the readings per unit "
    "of time are refused.", "convention")
BASIS['nums.keep_each_frequency_that test_method="fir equiripple"'] = _b(
    "SciPy remez (Parks-McClellan) with the band edges of \"fir least squares\", equal weight in each band.",
    "transition_width=, how_many_weights=.",
    "SciPy remez with its defaults, as R signal::remez (the same numbers).", (), "P3",
    "As \"fir least squares\".", "convention")
BASIS['nums.keep_each_frequency_that test_method="fir frequency sampling"'] = _b(
    "SciPy firwin2 with a jump at the cutoff (or the change of transition_width=), SciPy's frequency grid and a "
    "Hamming window.",
    "transition_width=, window_shape=, how_many_weights=.",
    "SciPy firwin2's defaults; R gsignal::fir2 uses a finer grid (512 points) by default, so its weights differ "
    "slightly unless the grids are the same.", (), "P3", "As \"fir least squares\".", "convention")
BASIS['nums.keep_each_frequency_that test_method="gammatone"'] = _b(
    "SciPy gammatone(f, \"iir\"): its width is fixed by the frequency (Slaney's design), as in models of hearing.",
    "is_equal_to= with the other designs: a peak filter of width=.",
    "SciPy's only gammatone design; width= does not apply.", (), "P3",
    "Only with keep_each_frequency_that(is_equal_to=).", "convention")
BASIS["nums.keep_each_frequency_that find_steepness_for="] = _b(
    "The smallest steepness that loses at most ripple= dB (0.5) where it keeps and removes at least removed_by= dB "
    "(40) from \"loss_at\" on: SciPy buttord, cheb1ord, cheb2ord, ellipord (kaiserord for \"fir\").",
    "steepness= instead; ripple= and removed_by= for other losses.",
    "SciPy's order selection, as R gsignal::buttord and the others (the same numbers); 0.5 dB and 40 dB are "
    "simplydata's starting values for ripple= and removed_by=.", (), "P5",
    "\"loss_at\" on the wrong side of the cutoff, a design with no order rule (bessel) and more than steepness 20 "
    "are refused.", "starting value")
BASIS['nums.keep_each_frequency_that start_from="first value"'] = _b(
    "Forwards only, starting in the steady state for the first reading: SciPy sosfilt_zi (lfilter_zi) times it.",
    "start_from=\"rest\" (the default), both_ways=True.",
    "What SciPy's documentation shows for a filter that should not swing up from 0 at the start, as R "
    "gsignal::filter_zi.", (), "P3", "Only with both_ways=False.", "convention")
BASIS["nums.keep_each_frequency_that with_least_delay="] = _b(
    "SciPy minimum_phase(method=\"homomorphic\", half=False): the same gain, the least delay.",
    "both_ways=True for no delay at all.",
    "half=False keeps the gain at every frequency (SciPy's default half=True takes its square root).", (), "P5",
    "Only for FIR designs run forwards (both_ways=False).", "starting value")
BASIS["sdata.frequency_filter continuous_time="] = _b(
    "SciPy's design with analog=True at 2 pi x the cutoff: the prototype (buttap ...) moved to the cutoff by lp2lp, "
    "lp2hp, lp2bp or lp2bs.",
    "test_method=, steepness=, find_steepness_for=.",
    "SciPy's analog design, as R gsignal::butter(..., \"s\"); cutoffs stay in cycles per unit of time like the "
    "filter words.", (), "P3", "time_step= and remove_at= are refused with continuous_time=True.", "convention")
BASIS["sdata.frequency_filter find_steepness_for="] = _b(
    "As numbers.keep_each_frequency_that(find_steepness_for=).", "steepness=.",
    "As numbers.keep_each_frequency_that(find_steepness_for=).", (), "P5",
    "As numbers.keep_each_frequency_that(find_steepness_for=).", "starting value")
BASIS['system.turn_into_table form="sections"'] = _b(
    "The filter's own sections for sdata.frequency_filter; SciPy tf2sos for any other system.",
    "form=\"transfer function\", \"state space\", \"poles and zeros\", \"partial fractions\".",
    "SciPy's own sections are more exact than sections made again from the formula.", (), "P3", "", "convention")
BASIS['system.turn_into_table form="partial fractions"'] = _b(
    "SciPy residue (residuez for a system in steps), its default tolerance for repeated poles.",
    "sdata.system(residues=, poles=) adds them up again.",
    "SciPy's partial fractions, as R gsignal::residue.", (), "P3", "", "convention")
BASIS["system.move_poles_to"] = _b(
    "SciPy place_poles (Tits and Yang's method) on the controller form of SciPy tf2ss.",
    "There is no other method here; SciPy's other one (KNV0) cannot place complex poles.",
    "SciPy's default method; R control::place gives other gains for the same request, with a warning, so it is not "
    "the reference.", (), "P3", "The number of poles must match; complex poles must come in pairs.", "convention")
BASIS["system.find_frequency_response with_delay="] = _b(
    "SciPy group_delay in steps, times the time step.",
    "with_delay=False (the default).",
    "SciPy's group delay, as R gsignal::grpdelay (the same numbers, in steps).", (), "P3",
    "Only for systems in steps.", "convention")
BASIS["nums.take_fourier_transform over_time="] = _b(
    "SciPy ShortTimeFFT without scaling (scale_to=None): the plain Fourier transform of each weighted piece of "
    "min(256, n) readings, half overlap, periodic Hann weights, the pieces at the ends padded with zeros.",
    "window=, window_shape=.",
    "The piece length, overlap and window are those of SciPy's legacy stft, but the sizes are not divided by the sum "
    "of the weights as stft does: they are the sizes of the plain transform, as take_fourier_transform gives for the "
    "whole series. The padding lets istft give every reading back.", (),
    "P3", "window= from 4 to n.", "convention")
BASIS["nums.take_fourier_transform between="] = _b(
    "SciPy zoom_fft at how_many=100 frequencies from low to high, both ends included.",
    "how_many=.",
    "endpoint=True so both ends asked for are shown; 100 frequencies is a starting value.", (), "P5",
    "between= must lie within 0 and half the readings per unit of time.", "starting value")
BASIS["nums.find_spectrum over_time="] = _b(
    "As chart.draw_spectrum_over_time: SciPy spectrogram, pieces of min(256, n) readings, half overlap, Hann "
    "weights, each piece's mean removed.",
    "window=, window_shape=, show=\"decibels\".", "As chart.draw_spectrum_over_time.", ("welch1967",), "P3",
    "", "convention")
BASIS['sdata.make_wave shape="maximum length sequence"'] = _b(
    "SciPy max_len_seq with the fewest bits whose run is at least how_many= long, SciPy's taps and start.",
    "how_many=.", "SciPy's own taps and start, so the run can be made again exactly.", (), "P3", "", "convention")
BASIS['sdata.make_wave sweep="polynomial"'] = _b(
    "SciPy sweep_poly with frequency= as the polynomial of the frequency in time, highest power first, phase 0.",
    "sweep=\"linear\" and the others with frequency=[start, end].",
    "Highest power first, as NumPy poly1d and SciPy sweep_poly.", (), "P3", "", "convention")
BASIS['nums.change_time_step test_method="cubic spline"'] = _b(
    "SciPy cspline1d (no smoothing, ends mirrored) read at the new times by cspline1d_eval, from the first reading "
    "to the last.",
    "test_method=\"quadratic spline\", \"fourier\", \"polyphase\", \"filter then keep\".",
    "SciPy's defaults (lamb=0: the spline goes through every reading); no filter, so it is for making the step "
    "smaller or for smooth readings.", (), "P3", "", "convention")
# ---- Phase U3, batch 5: chart words
BASIS["draw_area"] = _b(
    "Rows at the same x averaged; the space under each line filled down to 0 in its colour, see-through (alpha "
    "0.35).",
    "colour= for one area per group, stacked=True to pile them up, transparency=, thickness=.",
    "Showing results: the average follows draw_lines(), and see-through areas let groups show through each other.",
    (), "P5", "stacked=True needs colour= groups; y must hold numbers.", "starting value")
BASIS["draw_pie"] = _b(
    "One slice per label (the total of its values, or its number of rows), in the order the labels appear, from "
    "12 o'clock going clockwise, each with its share in whole percents.",
    "values= for totals instead of counts; order_legend() for another order; transparency=.",
    "Showing results: a pie read like a clock starts at the top and goes clockwise; whole percents are as precise "
    "as a slice can be read.", (), "P5", "Values below 0, or all 0, are refused.", "starting value")
BASIS["draw_polar"] = _b(
    "Angles in degrees; a compass (0 at the top, clockwise) when the column is named like a direction or full_turn= "
    "is given, otherwise from the right, anticlockwise; the legend outside the circle.",
    "full_turn=360, 24, 12 or \"radians\"; degrees=False (the old way of saying radians).",
    "Showing results: wind and current directions are read on a compass, and maths angles from the right; the "
    "column's name tells which one is meant.", (), "P5", "angle= and distance= must hold numbers.", "starting value")
BASIS["draw_contour"] = _b(
    "A full grid drawn as it is (scattered points joined onto a 100 x 100 grid by straight-line interpolation); about "
    "10 filled bands in viridis with thin solid white lines between them.",
    "filled=False for lines with their heights written on them; use_colour_scale() for the colours and the bands.",
    "Showing results: viridis reads evenly and with colour blindness (as in use_colour_scale); straight-line "
    "interpolation invents no hills between the points.", (), "P5",
    "At least 2 different x and y values; scattered points need 3 not on one line.", "starting value")
BASIS["draw_surface"] = _b(
    "A full grid drawn as it is (scattered points joined onto a 100 x 100 grid by straight-line interpolation), "
    "coloured with viridis from the lowest to the highest point.",
    "use_colour_scale() for the colours; transparency=.",
    "Showing results: straight-line interpolation invents no hills between the points.", (), "P5",
    "At least 2 different x and y values.", "starting value")
BASIS["draw_dots_3d"] = _b(
    "One colour per group for words or a number column with 8 values or fewer; a colour scale for more.",
    "use_colour_scale() for the scale; transparency=.",
    "Showing results: more than about 8 colours cannot be told apart, so many values get a scale instead.", (),
    "P5", "", "starting value")
BASIS["draw_band"] = _b(
    "One light band (alpha 0.25) per group in its colour, no edge line, named in the legend; empty cells leave a "
    "gap.",
    "colour= one colour, labelled= the legend name, transparency=.",
    "Showing results: a light band keeps lines drawn on it readable, and a gap is more honest than a made-up "
    "edge.", (), "P5", "The low edge must not be above the high edge; one row per x in each group.",
    "starting value")
BASIS["draw_map_of_empty_cells"] = _b(
    "Every column, one line per row from the top; an empty cell (missing or only spaces) in vermilion on light "
    "grey, with the number of empty cells under each column.",
    "columns= for some columns only.",
    "Showing results: the same rule for an empty cell as the table words; the Okabe-Ito vermilion stands out for "
    "readers with colour blindness.", (), "P5", "", "starting value")
BASIS["draw_sticks"] = _b(
    "A stick 1.5 points wide from 0 to each value with a small dot on top, and a thin line at 0.",
    "colour= for groups, thickness=.",
    "Showing results: a stick from 0 shows each value at its own place without joining places that are apart.",
    (), "P5", "", "starting value")
BASIS["draw_curve"] = _b(
    "The curve over the x range of what is drawn, at 200 points; over a histogram scaled to its bars.",
    "between=, steps=, show=\"cumulative\", dashed=, colour=, labelled=, thickness=.",
    "Showing results: 200 points draw a smooth curve; scaling to the bars puts the curve on the same scale as "
    "the histogram, and a note says how.", (), "P5", "", "starting value")
BASIS["draw_count_bars"] = _b(
    "One bar per group counting its rows, in simplydata's exact colours.",
    "colour= to split the bars, sideways=True, transparency=, show=\"percent\" (of the whole table).",
    "Showing results: exact colours keep the legend and the bars the same shade.", (), "P5", "", "starting value")
BASIS["draw_cumulative_share"] = _b(
    "Each group's share of values at or below each x, from 0 to 1, with the y-axis named in words.",
    "colour= for groups, thickness=, transparency=.",
    "Showing results: the cumulative share shows every value, needs no bins and compares groups of any size.",
    (), "P5", "x must hold numbers.", "starting value")
BASIS["draw_line_with_slope"] = _b(
    "Through 0, 0, right across the chart: grey, dashed, 1.5 points wide, between bars and dots.",
    "through=, intercept=, dashed=False, colour=, labelled=, thickness=.",
    "Showing results: the 1:1 line of observed against predicted values goes through 0, 0; a grey dashed line "
    "reads as a guide, not as data.", (), "P5", "Ordinary axes only; through= and intercept= not both.",
    "starting value")
BASIS["shade_between_x"] = _b(
    "A light grey band (alpha 0.2) from the bottom to the top of the chart, behind everything.",
    "colour=; shade_between_y() for a band across.",
    "Showing results: a light band behind the data marks a span without hiding anything.", (), "P5",
    "The two ends must differ.", "starting value")
BASIS["write_names_on_dots"] = _b(
    "Each name right of its dot, else left, above, below or in a corner, wherever it covers no other name or dot; "
    "a name with no free place is left out and counted.",
    "colour=; a bigger chart (set_size()) makes room.",
    "Showing results: names that cover each other cannot be read, so a crowded name is left out and a line says "
    "how many.", (), "P5",
    "Only after draw_dots(), draw_sticks() or draw_lines(with_dots=True).", "starting value")
BASIS["use_font"] = _b(
    "The font for every word of the chart, used while it is drawn and saved.",
    "Any installed font, or \"serif\", \"sans-serif\", \"monospace\".",
    "Showing results: a setting used only while drawing keeps your other charts as they were.", (), "P5",
    "A font that is not installed is refused, with close names.", "starting value")
BASIS["set_range_x"] = _b(
    "Both ends as given; None keeps that end where matplotlib put it; a flipped axis stays flipped.",
    "set_range_y() for the other axis.",
    "Showing results: fixing one end (often 0) and letting the other choose itself is the common case.", (),
    "P5", "The low end must be below the high end; not 0 or below on a log scale.", "convention")
BASIS["put_ticks_x"] = _b(
    "Ticks at the places given; a name is looked up among the names under the bars and keeps its name.",
    "labels=, every=, how_many=, whole_numbers=.",
    "Showing results: on bar charts the names are what people know, not the places 0, 1, 2 behind them.", (),
    "P5", "", "starting value")
BASIS["rotate_labels_y"] = _b(
    "45 degrees, each name turned about its end next to the axis.",
    "Any angle from -360 to 360.",
    "Showing results: turned about its end, a name stays beside its own bar.", (), "P5", "", "starting value")
BASIS["write_ticks_x_as"] = _b(
    "\"thousands\": a comma between thousands and no decimals unless with_decimals= asks.",
    "\"percent\" (out_of=), \"scientific\", \"plain\", with_decimals=, or how a date should look.",
    "Showing results: 12,500 is read faster than 12500.0.", (), "P5",
    "A number format on a date axis, or on names, is refused.", "starting value")
BASIS["show_grid"] = _b(
    "Grid lines in both directions (the paper look draws only the lines across).",
    "hide_grid() for none.",
    "Showing results: lines across help to read values off bars and lines; lines both ways help on dots.", (),
    "P5", "", "starting value")
BASIS["put_legend_at_top"] = _b(
    "One row (up to 6 entries) above the chart, outside it; the chart's title becomes the legend's heading.",
    "put_legend_at_bottom(), put_legend_on_left(), put_legend_on_right(), hide_legend().",
    "Showing results: outside the chart a legend covers no data, and the title as its heading keeps the two from "
    "sitting on top of each other.", (), "P5", "", "starting value")
BASIS["put_legend_on_right"] = _b(
    "Outside the chart on the right, entries of every panel gathered in one legend.",
    "put_legend_at_top(), put_legend_at_bottom(), put_legend_on_left(), hide_legend().",
    "Showing results: outside the chart a legend covers no data.", (), "P5", "", "starting value")
BASIS["label_legend"] = _b(
    "The name above every legend of the chart (panels and second y-axis too).",
    "label_legend(\"\") for no name.",
    "Showing results: without it the legend is named after the colour= column.", (), "P5",
    "A chart with no legend is refused.", "starting value")
BASIS["order_y"] = _b(
    "The groups in the order named, the first at the top, by a stable sort of the rows; others after them.",
    "biggest_first=True or False.",
    "Showing results: read from the top, the first group is the one named first.", (), "P5", "", "starting value")
BASIS["order_legend"] = _b(
    "The colour groups in the order named, by a stable sort of the rows; the first gets the first colour.",
    "Groups left out come after the ones named.",
    "Showing results: one order for the legend, the colours and the bars side by side.", (), "P5", "",
    "starting value")
BASIS["add_zoom_box"] = _b(
    "A box in the top right corner, 0.39 x 0.4 of the chart, showing the chart's own drawing again, with lines to "
    "the part it shows.",
    "where=\"top left\", \"bottom right\" or \"bottom left\".",
    "Showing results: drawing the same steps again keeps the box exactly like the chart.", (), "P5",
    "Flat charts only; the two ends of each span must differ.", "starting value")
# ---- Phase U3, batch 4: number and grid words
BASIS["nums.show"] = _b(
    "Every number, with commas between them, however many there are.",
    "show_first_numbers() and show_last_numbers() for the ends only.",
    "Showing results, not a method: a word called show hides nothing, and commas make the list read like the one "
    "you typed. NumPy's print shortens long arrays to their ends.", (), "P5", "", "starting value")
BASIS["nums.show_first_numbers"] = _b(
    "The first 5 numbers, with commas, none hidden.", "how_many= any whole number.",
    "Showing results: the same look as show().", (), "P5", "how_many= must be a whole number.", "starting value")
BASIS["nums.show_last_numbers"] = _b(
    "The last 5 numbers, with commas, none hidden.", "how_many= any whole number.",
    "Showing results: the same look as show(); 0 shows none.", (), "P5", "how_many= must be a whole number.",
    "starting value")
BASIS["nums.get_number_at"] = _b(
    "Positions count from 0, as in Python; -1 and \"last\" are the last number.",
    "numbers[0], numbers[-1] and numbers[1:3] work as on a Python list.",
    "Python, NumPy and pandas count from 0; one counting rule for simplydata and the Python around it avoids off-by-one errors where they meet.", (), "P5",
    "A position outside -count to count - 1 stops with an IndexError that gives the count.", "convention")
BASIS["nums.count"] = _b(
    "How many places there are, empty values included.",
    "count() minus count_empty_numbers() for the filled ones.",
    "The same as len() in Python and length() in R; the empty values are counted on their own.", (), "P3", "",
    "convention")
BASIS["nums.divide_by"] = _b(
    "Dividing by 0 gives an empty value (nan) and a note saying how many, not inf.",
    "None; fill the empty values afterwards if a number is wanted there.",
    "There is no answer to dividing by 0. An empty value is skipped by the summary words, while inf would make a "
    "total or an average inf.", (), "P4", "The note counts the numbers that became empty.", "starting value")
BASIS["nums.raise_to_power"] = _b(
    "Whole numbers to a minus power are worked out as decimals; 0 to a minus power and a negative number to a "
    "power with decimals become empty, with a note.",
    "None.",
    "Neither has an answer among ordinary numbers; NumPy stops with an error for whole numbers to a minus power "
    "and gives inf for 0 to a minus power.", (), "P4", "The note says how many numbers became empty and why.",
    "starting value")
BASIS["nums.round_to"] = _b(
    "A number exactly halfway goes to the even neighbour (0.5 to 0, 2.5 to 2).",
    "None; with_decimals= sets the places (negative rounds to tens, hundreds).",
    "The same as NumPy, pandas and R round(): halves do not all go up, so a total of rounded numbers is not "
    "pushed up. Excel rounds halves away from 0.", (), "P3", "with_decimals= must be a whole number.",
    "convention")
BASIS["nums.take_log"] = _b(
    "The natural log; 0 and negative numbers become empty, with a note.",
    "base=10, base=2 or any number above 0 but not 1.",
    "The log only exists above 0; an empty value is skipped by later summaries, while -inf would spoil them.",
    (), "P4", "The note says how many numbers became empty.", "starting value")
BASIS["nums.turn_into_running_total"] = _b(
    "An empty value stays empty and is skipped in the total.",
    "fill_empty_numbers() first to count it as a number.",
    "The same as pandas cumsum(): one empty value does not empty every total after it, and its place stays "
    "visible.", (), "P3", "", "convention")
BASIS["nums.remove_each_number_that"] = _b(
    "is_below= is strictly below; an empty value matches no condition, so it stays.",
    "is_at_most= for <=; is_empty=True removes the empty values.",
    "The same rule as table.remove_rows_where: a condition on a number says nothing about a missing number.", (),
    "P5", "One condition at a time.", "starting value")
BASIS["nums.keep_random_numbers"] = _b(
    "NumPy's default_rng with the seed given, picking without repeats; the numbers kept stay in their order.",
    "with_seed= any whole number; leave it out for a new pick each time.",
    "default_rng is the generator NumPy recommends; keeping the order keeps a series a series.", (), "P3",
    "Asking for more numbers than there are keeps them all, with a note.", "convention")
BASIS["nums.remove_duplicate_numbers"] = _b(
    "Each number once, in its first place; empty values count as one value.",
    "sort() afterwards for the numbers in order.",
    "The same as pandas duplicated(keep=\"first\"): the order of the list is kept, where np.unique sorts.", (),
    "P3", "", "convention")
BASIS["nums.keep_numbers_by_position"] = _b(
    "Positions count from 0, as in Python, and a run with to= keeps both ends.", "to=, step= or a list of positions.",
    "Python, NumPy and pandas count from 0; one counting rule for simplydata and the Python around it avoids off-by-one errors where they meet. A run keeps both ends because people say \"2 to 4\" for three numbers.", (), "P5",
    "Positions outside the list stop with a message; to= past the end is cut, with a note.", "convention")
BASIS["nums.remove_numbers_by_position"] = _b(
    "Positions count from 0, as in Python, and both ends of a run go.", "to=, step=, a list of positions or \"last\".",
    "The same positions as keep_numbers_by_position.", (), "P5", "Removing every number is refused.",
    "convention")
BASIS["nums.replace_each_number_that"] = _b(
    "is_above= is strictly above; an empty value matches no condition, so it stays empty.",
    "is_empty=True to replace the empty values; with_value=None makes numbers empty.",
    "The same rule as the other condition words: a condition on a number says nothing about a missing number.",
    (), "P5", "One condition, or one old value, at a time.", "starting value")
BASIS["nums.fill_empty_numbers"] = _b(
    "with_the=\"line between neighbours\" fills each gap on the straight line between its neighbours, spaced by "
    "position; empty values at the start or end stay empty, with a note.",
    "with_value=, or with_the=\"average\", \"median\", \"value above\" or \"value below\".",
    "The same as pandas interpolate(limit_area=\"inside\"): a value outside the filled ones would be a guess "
    "beyond the data.", (), "P3", "Exactly one of with_value= and with_the=.", "convention")
BASIS["nums.sort"] = _b(
    "Smallest first; empty values last, also with biggest_first=True.", "biggest_first=True.",
    "The same as pandas sort_values(na_position=\"last\") and R sort(na.last = TRUE): the numbers come first "
    "either way.", (), "P3", "", "convention")
BASIS["nums.find_total"] = _b(
    "Empty values skipped (np.nansum), with a note saying how many.",
    "remove_empty_numbers() first if you want them gone for later steps too.",
    "pandas and R's sum(na.rm = TRUE) skip empty values too; simplydata also says how many.", (), "P3", "",
    "convention")
BASIS["nums.find_smallest"] = _b(
    "Empty values skipped (np.nanmin), with a note saying how many.",
    "remove_empty_numbers() first if you want them gone for later steps too.",
    "pandas and R's min(na.rm = TRUE) skip empty values too; simplydata also says how many.", (), "P3", "",
    "convention")
BASIS["nums.find_biggest"] = _b(
    "Empty values skipped (np.nanmax), with a note saying how many.",
    "remove_empty_numbers() first if you want them gone for later steps too.",
    "pandas and R's max(na.rm = TRUE) skip empty values too; simplydata also says how many.", (), "P3", "",
    "convention")
BASIS["nums.count_each"] = _b(
    "Empty values counted as a value of their own; percents out of all numbers, rounded to 1 decimal; biggest "
    "count first, equal counts smallest number first, empty last.",
    "remove_empty_numbers() first to leave the empty values out.",
    "Showing results: every number is accounted for, so the percents add up to 100 before rounding, and the order is the same "
    "every time.", (), "P5", "", "starting value")
BASIS["nums.make_number_grid"] = _b(
    "Filled row after row (NumPy's order \"C\").", "rows= or columns= (or both).",
    "Rows are read the way text is read; it is NumPy's own order. R's matrix() fills column by column unless "
    "byrow = TRUE.", (), "P3", "The numbers must fill the grid exactly.", "convention")
BASIS["grid.show_first_rows"] = _b(
    "The first 5 rows, with commas, none hidden.", "how_many= any whole number.",
    "Showing results: the same look as show().", (), "P5", "how_many= must be a whole number.", "starting value")
BASIS["grid.show_last_rows"] = _b(
    "The last 5 rows, with commas, none hidden.", "how_many= any whole number.",
    "Showing results: the same look as show().", (), "P5", "how_many= must be a whole number.", "starting value")
BASIS["grid.get_number_at"] = _b(
    "Rows and columns count from 0, as in Python and NumPy; -1 and \"last\" are the last one.",
    "grid[0, 1] works as NumPy's indexing.",
    "As numbers.get_number_at: Python, NumPy and pandas count from 0; one counting rule for simplydata and the Python around it avoids off-by-one errors where they meet.", (), "P5",
    "A row or column outside the grid stops with a message.", "convention")
BASIS["grid.get_row"] = _b(
    "Rows count from 0, as in Python; the row comes back as new numbers (a copy).", "-1 or \"last\" for the bottom row.",
    "As numbers.get_number_at; a copy means a later step on the row never changes the grid.", (), "P5",
    "A row outside the grid stops with a message.", "convention")
BASIS["grid.get_column"] = _b(
    "Columns count from 0 at the left, as in Python; the column comes back as new numbers (a copy).",
    "\"last\" for the right-hand column.",
    "As grid.get_row.", (), "P5", "A column outside the grid stops with a message.", "convention")
BASIS["grid.get_all_numbers"] = _b(
    "Row by row (NumPy's order \"C\").", "swap_rows_and_columns() first for column by column.",
    "The same order as make_number_grid fills, so the two undo each other.", (), "P3", "", "convention")
BASIS["grid.keep_rows_by_position"] = _b(
    "Rows count from 0 and a run keeps both ends; the result stays a grid.", "to=, step= or a list of rows.",
    "As numbers.keep_numbers_by_position.", (), "P5", "Value conditions are refused: rows are chosen by place.",
    "starting value")
BASIS["grid.keep_columns_by_position"] = _b(
    "Columns count from 0 at the left and a run keeps both ends.", "to=, step= or a list of columns.",
    "As numbers.keep_numbers_by_position.", (), "P5", "Value conditions are refused: columns are chosen by place.",
    "starting value")
BASIS["grid.remove_rows_by_position"] = _b(
    "Rows count from 0.", "to=, step= or a list of rows.", "As grid.keep_rows_by_position.", (), "P5",
    "Removing every row is refused.", "starting value")
BASIS["grid.remove_columns_by_position"] = _b(
    "Columns count from 0 at the left.", "to=, step= or a list of columns.", "As grid.keep_columns_by_position.",
    (), "P5", "Removing every column is refused.", "starting value")
BASIS["grid.replace_each_number_that"] = _b(
    "Numbers are changed where they are, so the grid keeps its rows and columns; an empty value matches no "
    "condition.",
    "is_empty=True for the empty values; with_value=None makes numbers empty.",
    "A grid cannot lose single numbers (its rows would differ in length), so the numbers are replaced, never "
    "dropped.", (), "P5", "One condition at a time; keep_each_number_that is refused on a grid, with what to use.",
    "starting value")
BASIS["nums.turn_into_table"] = _b(
    "One column called \"value\".", "name= any column name.",
    "A plain name that says what the column holds when nothing else is known.", (), "P5",
    "name= must be text.", "starting value")
BASIS["nums.start_chart"] = _b(
    "The numbers become a table with one column called \"value\" (a grid: columns \"0\", \"1\" ... and rows "
    "numbered from 0, as pandas DataFrame(grid)).", "turn_into_table(name=) first, then sdata.chart(), for another column name.",
    "The chart words name columns, so the numbers need a column name; the same as turn_into_table().", (), "P5",
    "", "starting value")
BASIS["nums.save"] = _b(
    "One column called \"value\", without row numbers.", "turn_into_table(name=), then the table's own save word, for another name; "
    ".wav with time_step= and bits=.",
    "A file without pandas' row labels reads back as it was with pandas read_csv or R read.csv; "
    "simplydata's own reader needs separator=\",\" for a file of one column (a current limitation).", (), "P5",
    "time_step= and bits= only go with a .wav file.", "convention")
BASIS["nums.as_numpy"] = _b(
    "A copy of the numbers as they are now.", "None.",
    "A copy means changing the array never changes the simplydata numbers or their steps.", (), "P5", "",
    "starting value")
# ---- Phase U3, batch 3: table words
BASIS["table.show_last_rows"] = _b(
    "Each row numbered with its place in the whole table, counted from 0 as in Python; only the display changes.",
    "show_first_rows(), show(rows=).",
    "Showing data, not a statistical method: the numbers are the ones keep_rows_by_position() and "
    "remove_rows_by_position() take.", (), "P5", "", "convention")
BASIS["table.show"] = _b(
    "Every row and column (up to 1,000 rows), numbered from 0.",
    "rows= for the first rows only.",
    "Showing data: pandas hides the middle of a long table behind \"...\"; a beginner who asks to see the table "
    "wants to see it. The limit keeps a huge table from flooding the screen, and a line says how to see more.",
    (), "P5", "A table of more than 1,000 rows shows its first 1,000 and says so.", "starting value")
BASIS["table.get_row"] = _b(
    "Rows counted from 0, as in Python; empty cells become None, the same on both engines.",
    "get_row(\"last\").",
    "Data handling: counting from 0 is Python's own counting, and None is Python's own word for "
    "nothing, where pandas would give nan.", (), "P5", "", "convention")
BASIS["table.get_cell_at"] = _b(
    "Rows counted from 0, as in Python, the column by name; an empty cell gives None with a note.",
    "row=\"last\".",
    "Data handling: Python, NumPy and pandas count from 0; one counting rule for simplydata and the Python around it avoids off-by-one errors where they meet.", (), "P5", "", "convention")
BASIS["table.get_cell_where"] = _b(
    "Exactly one row must meet the condition; an empty cell gives None with a note.",
    "keep_rows_where(...).get_column(...) for all the rows that meet it.",
    "Data handling: pandas .item() and Polars .item() ask for exactly one value, so a condition that picks no row "
    "or several rows stops with the count instead of silently taking the first one.", (), "P5",
    "No row or several rows stop with a sentence that gives the code for all of them.", "convention")
BASIS["table.keep_columns_by_position"] = _b(
    "Columns counted from 0 at the left, as in Python; a run keeps both ends.",
    "\"last\", step=, a list of positions.",
    "Data preparation: Python, NumPy and pandas count from 0; one counting rule for simplydata and the Python around it avoids off-by-one errors where they meet. \"columns 0 to 2\" means three columns.", (), "P5",
    "simplydata names the columns it kept.", "convention")
BASIS["table.remove_columns_by_position"] = _b(
    "Columns counted from 0 at the left, both ends of a run removed.",
    "\"last\", step=, a list of positions.",
    "Data preparation: the same counting as keep_columns_by_position().", (), "P5",
    "Removing every column is refused; the removed columns are named.", "starting value")
BASIS["table.remove_rows_where"] = _b(
    "A row whose cell is empty is never removed by a comparison on that cell.",
    "is_empty=True removes the empty rows; the same conditions as keep_rows_where().",
    "Data preparation: an empty cell is not known to be below or above anything, so a comparison never removes "
    "it; pandas behaves so, and Polars is made to agree.", (), "P3",
    "The sentence says how many rows were removed.", "convention")
BASIS["table.remove_rows_by_position"] = _b(
    "Rows counted from 0, as in Python; a run keeps both ends.",
    "step=, to=, a list of positions.",
    "Data preparation: the numbers are the ones show_first_rows() and show_rows_with_outliers() print.", (),
    "P5", "Removing every row is refused.", "convention")
BASIS["table.remove_duplicate_rows"] = _b(
    "The first of the repeated rows is kept, and the rows keep their order.",
    "columns= to look only at some columns.",
    "Data preparation: keeping the first, in order, gives the same table every time (Polars' own default "
    "keeps any one of them).", (), "P3", "The sentence says how many rows were removed.", "convention")
BASIS["table.keep_biggest_rows"] = _b(
    "Exactly n rows; on a tie at the cut the rows higher up in the table are kept; empty cells never kept; "
    "groups in order, biggest first.",
    "for_each_group_in=; keep_smallest_rows().",
    "Data preparation: a fixed number of rows and the table's own order for ties make the result repeat; a note "
    "says when tied rows were left out, so nothing is hidden.", (), "P5",
    "Notes for rows left out on a tie and for empty cells.", "starting value")
BASIS["table.keep_smallest_rows"] = _b(
    "Exactly n rows; on a tie at the cut the rows higher up in the table are kept; empty cells never kept; "
    "groups in order, smallest first.",
    "for_each_group_in=; keep_biggest_rows().",
    "Data preparation: as keep_biggest_rows().", (), "P5",
    "Notes for rows left out on a tie and for empty cells.", "starting value")
BASIS["table.remove_rows_with_empty_cells_in"] = _b(
    "Missing cells, NaN and cells of only spaces all count as empty.",
    "A column name, a list of them, or none for every column.",
    "Data preparation: a blank text cell holds no value, so it is treated like a missing one everywhere in "
    "simplydata.", (), "P5", "The sentence says how many rows were removed.", "starting value")
BASIS["table.add_is_empty_column"] = _b(
    "True where the cell is missing, NaN or blank text.",
    "Use it before fill_empty_cells_in().",
    "Data preparation: the same meaning of empty as every other simplydata word; marking filled cells lets a "
    "report say which values were filled in.", (), "P5", "The sentence says how many rows are True.",
    "starting value")
BASIS["table.turn_into_text"] = _b(
    "Dates as year-month-day (with the time only when some date has one); True/False as \"True\"/\"False\"; "
    "empty cells stay empty.",
    "turn_into_numbers(), turn_into_dates().",
    "Data preparation: ISO 8601 dates sort in time order as text, and an empty cell should not become the word "
    "\"nan\".", (), "P5", "A column that is already text is left as it is.", "starting value")
BASIS["table.turn_into_dates"] = _b(
    "26 ways of writing a date tried in order, day first before month first (03/04/2026 is 3 April); a cell "
    "that fits none becomes empty; whole years become 1 January.",
    "order=\"day month year\", \"month day year\" or \"year month day\" so nothing is guessed.",
    "Data preparation: day first is how most of the world writes dates; month first (the reading pandas tries first) "
    "is used only when day first cannot work, and order= removes the guess. The cells that could not be read are "
    "counted and shown.",
    (), "P4", "Decimal numbers and true/false columns are refused.", "starting value")
BASIS["table.add_column_with_part_of_date"] = _b(
    "Weekdays and weeks follow ISO 8601: 1 is Monday ... 7 is Sunday; the week is the ISO week.",
    "part= year, quarter, month, month name, week, day, weekday, weekday name, day of year, hour, minute.",
    "Data preparation: ISO 8601 is the international standard for dates; pandas counts Monday as 0.", (), "P5",
    "A column that is not dates, or an hour asked of dates without times, is refused.", "convention")
BASIS["table.add_column_with_part_of_text"] = _b(
    "before= and after= look for the first mark; the part is trimmed of spaces, and a cell without the mark "
    "gives an empty cell.",
    "first_characters=, last_characters=, characters=, matches_pattern=.",
    "Data preparation: an empty cell where the mark is missing says plainly that there was no part, and the "
    "sentence counts those cells.", (), "P5", "", "starting value")
BASIS["table.split_column"] = _b(
    "At most as many pieces as new names; the last keeps the rest; missing pieces are empty; the new columns "
    "take the old one's place.",
    "separator=, into=.",
    "Data preparation: no text is lost (the rest stays in the last column), and the sentence counts the cells "
    "with too few or too many pieces.", (), "P5", "Names already in the table are refused.", "starting value")
BASIS["table.replace_text_in"] = _b(
    "The old text is plain text (not a pattern), as pandas str.replace() takes it, replaced everywhere it appears; "
    "capitals matter.",
    "matches_pattern= for a regular expression.",
    "Data preparation: plain text does what a beginner expects (a full stop is a full stop); patterns are one "
    "option away.", (), "P5", "The sentence says in how many cells the text was replaced.", "convention")
BASIS["table.add_previous_value_column"] = _b(
    "The row before in the order of sorted_by=, within each group; the rows keep their place; the first row of "
    "each group is empty.",
    "rows_back=, for_each_group_in=, sorted_by=.",
    "Data preparation: the order of the calculation and the order of the table are kept apart, so a later sort "
    "never mixes them up.", (), "P5", "", "starting value")
BASIS["table.add_change_column"] = _b(
    "This value minus the one before (in the order of sorted_by=, within each group); in_percent=True divides by "
    "the previous value, and a previous 0 gives an empty cell.",
    "in_percent=, rows_back=, for_each_group_in=, sorted_by=.",
    "Data preparation: a change from 0 has no percent, so an empty cell is more honest than infinity.", (),
    "P5", "", "starting value")
BASIS["table.find_smallest_of"] = _b(
    "Empty cells skipped; one row for each group, groups sorted.",
    "every=, across=; find_biggest_of().",
    "A summary, not a test: skipping empty cells is what pandas, Polars and R min(na.rm = TRUE) do; sorted "
    "groups make the table easy to read.", (), "P3", "A column that is not numbers is refused.", "convention")
BASIS["table.count_different_values_in"] = _b(
    "Empty cells not counted (a note says how many); capitals matter; groups sorted.",
    "for_each_group_in=, every=.",
    "A count: an empty cell is not a value, as pandas nunique() and R length(unique(na.omit(x))) see it.", (),
    "P3", "The note gives the number of empty cells.", "convention")
BASIS["table.find_most_common_of"] = _b(
    "The value that turns up most often; on a tie the smallest (first in order) is given and a note names the "
    "others; empty cells skipped.",
    "for_each_group_in= gives the count, percent and number of tied values for each group.",
    "A summary: one value has to be given back, so the smallest makes it repeat (as pandas mode() sorts), and "
    "the note keeps the tie in view.", (), "P5", "A column with every cell empty is refused.", "convention")
BASIS["table.add_rows_from"] = _b(
    "Columns matched by their names, as pandas concat() does; the new rows go under.",
    "join_with() to add columns instead of rows.",
    "Data preparation: matching by name stops values landing in the wrong column when two files list them in "
    "another order.", (), "P4",
    "A column that only one of the tables has is kept, with empty cells in the other rows, and a note names it; a "
    "column that would mix numbers, text, dates or true/false values stops with advice on how to make them the same "
    "kind.",
    "convention")
BASIS["table.gather_into_rows"] = _b(
    "The other columns stay beside each value; the new columns are called \"column\" and \"value\".",
    "names_to=, values_to=.",
    "Data preparation: a long table is what charts and models take; plain names say what each new column "
    "holds.", (), "P5", "Mixing text and number columns, or a name already in the table, is refused.",
    "starting value")
BASIS["table.spread_into_columns"] = _b(
    "Rows and new columns stay in the order they first appear; all the other columns say which row is which.",
    "names_from=, values_from=.",
    "Data preparation: keeping the table's own order (pandas would sort) and refusing to choose between two "
    "values for one cell keep the result honest.", (), "P4",
    "When two rows would fill one cell simplydata stops and suggests an average first; when another column differs "
    "between rows that would merge, so that the new columns get empty cells, a note names that column.", "convention")
# ---- 2026-11-23 (PR user-study-fixes): the whole table flipped
BASIS["table.swap_rows_and_columns"] = _b(
    "The first column names the new columns when it holds text with no repeat and no empty cell (pandas "
    "set_index(first).T); otherwise the new columns are numbered \"1\", \"2\" ... and the old column names go in "
    "\"column\".",
    "Keep or reorder the columns first (keep_columns) to choose which column names the rows.",
    "Data preparation: a table read with its measurements as rows becomes one row per thing measured; using the "
    "first text column as names keeps the row labels, as in pandas and R t() on a data frame with row names.",
    (), "P5", "A table with no rows or no columns is refused; a first column that cannot name columns gives a note.",
    "convention")
# ---- 2026-11-23 (PR new-user-code): a copy word, and empty cells of the columns named
BASIS["table.make_copy"] = _b(
    "An independent copy that keeps the steps so far (backup.undo() and backup.show_steps() work on it); steps on "
    "one table never change the other. pandas df.copy() (free until one changes under copy-on-write), Polars "
    "df.clone().",
    "sdata.table(table) starts a new table from this one without its steps; table.start_again() goes back to the "
    "table as it was read.",
    "A learner who writes backup = table expects a copy and gets a second name for the same table (Python's normal "
    "behaviour); a word that says copy makes the difference visible, as pandas copy() and Polars clone() do.",
    (), "P5", "copy.copy(table) and copy.deepcopy(table) give the same copy.", "convention")
BASIS["table.count_empty_cells_in columns="] = _b(
    "Counts the empty cells of the columns named, in the order named; an empty cell is a missing value, NaN or text "
    "of only spaces, as for every column.",
    "table.count_empty_cells_in() for every column; show=\"patterns\" for which columns are empty together.",
    "A learner who wants the empty cells of one column names it, as in pandas df[\"OD600\"].isna().sum(); spaces-only "
    "text counts as empty because a spreadsheet shows it as an empty cell.",
    (), "P5", "A column not in the table is refused with the nearest name.", "convention")
# ---- 2026-11-21 (PR words-and-fixes): options that give back the numbers as a table, and R's datasets
BASIS["table.check_model_of show=\"numbers\""] = _b(
    "The numbers check_model_of prints, as a table: variance inflation factors, Koenker's Breusch-Pagan test and "
    "White's test (least squares), the Brier score and the Hosmer-Lemeshow test (yes or no), the number of rows with "
    "a Cook's distance above 0.5; with test_method=\"bayesian\" R-hat, effective draws and the posterior predictive check.",
    "leave out show= for the pictures; show=\"prior check\" with test_method=\"bayesian\".",
    "The same calls as the printout (statsmodels het_breuschpagan(robust=True), het_white, variance_inflation_factor; "
    "R car::vif, performance::performance_hosmer, posterior::summarise_draws), so the table and the printed numbers "
    "agree. Koenker's form does not assume bell-shaped errors (Koenker 1981); the Hosmer-Lemeshow test and its "
    "rivals are compared in Hosmer et al. 1997, and no single test sees every fault of a model, so look at the pictures "
    "too. R-hat and the effective draws are those of Vehtari et al. 2021. For a group column with 3 groups or more, car::vif gives the generalised VIF (Fox "
    "& Monette 1992). The further checks include the Durbin-Watson statistic (Durbin & Watson 1950) and the RESET "
    "test (Ramsey 1969), and the Lagrange multiplier test of a straight line (Godfrey 1988).",
    ("koenker1981", "white1980", "hosmer1997", "vehtari2021", "fox1992", "durbin1950", "ramsey1969", "godfrey1988"),
    "P5",
    "A mixed model (grouped_by=) is refused: its check is pictures only.")
BASIS["table.find_correlation_between show=\"result table\""] = _b(
    "With two columns, one row: r, its 95 % interval (Fisher's z for Pearson, SciPy pearsonr; R DescTools for "
    "Spearman and Kendall), the p-value, which directions were tested, the rows used and the strength in words.",
    "p_value_by=\"shuffling\" and interval_by=\"bootstrap\" fill the row with those (and say so); with three or more "
    "columns it is show=\"each pair\".",
    "The same calls as the printed sentence, so the table and the sentence agree; Fisher's z interval is the one R "
    "cor.test and SciPy give (Fisher 1915).", ("fisher1915",), "P3",
    "Somers' d and gamma are refused with show=\"result table\".", "convention")
BASIS["table.find_correlation_between allowing_for=, show=\"result table\""] = _b(
    "With allowing_for= one row of R ppcor::pcor.test()'s numbers: the partial r, its statistic (t on n - 3 degrees "
    "of freedom for Pearson and Spearman, z for Kendall), the two-sided p-value and the rows; no interval, as ppcor "
    "gives none.",
    "leave out show= for the number r alone; leave out allowing_for= for the plain correlation with its interval.",
    "The same call as the printed sentence, so the table and the sentence agree; every number is ppcor's own, "
    "nothing is worked out again. The partial correlation is the correlation of what is left of the two columns "
    "after the third is taken out (Fisher 1915 for the distribution of r); ppcor computes it and its test (Kim "
    "2015).", ("fisher1915", "kim2015"), "P3",
    "Exactly two columns and one to allow for; sides=, p_value_by= and interval_by= are refused.", "convention")
BASIS["draw_trade_off_curve get_numbers_drawn()"] = _b(
    "The row of the marked dot holds the best cut-off by Youden's index in its value column (R pROC::coords(roc, "
    "\"best\", best.method = \"youden\") threshold), the sensitivity there as y and the false alarms (1 - "
    "specificity) as x, as drawn.",
    "table.compare_to_truth gives the same cut-off with its sensitivity and specificity as a result table.",
    "The number written next to the dot is pROC's threshold, given back unchanged. Youden's index is the usual "
    "summary of a cut-off (Youden 1950), though other criteria choose other points (Perkins & Schisterman 2006).",
    ("youden1950", "perkins2006"), "P3", "Needs R pROC; one marked dot per curve.", "convention")
BASIS["sdata.get_example from_r_package="] = _b(
    "R itself loads the dataset of an installed R package (utils::data, from the data file that holds it); groups "
    "(factors) become categories in the order of R's levels (so R's first level is the baseline), R's NA empty "
    "cells, and row names that carry information a first column \"row name\".",
    "Leave out from_r_package= for simplydata's own practice tables.",
    "A dataset is used as the R package ships it, so results can be compared with the package's help page; nothing "
    "is downloaded or installed, so data never leave the computer (simplydata's privacy promise).", (), "P5",
    "A missing package or dataset is refused with the nearest name and the install line (never run by simplydata).",
    "starting value")

# ---- 2026-11-25 (PR tables-1): tables phase, batch 1 (approved by Manish 2026-11-25)
BASIS["table.keep_rows_found_in"] = _b(
    "A semi join: the rows whose key is in the other table stay, in their order; no column comes in and no row is "
    "repeated (pandas isin, Polars join(how=\"semi\")).",
    "join_with() to bring the other table's columns in; remove_rows_found_in() for the rows that are not there.",
    "Data preparation: learners who only want to keep the matching rows reach for a join and get repeated rows when "
    "a key appears twice; a word that cannot repeat a row keeps the count of rows honest.", (), "P4",
    "Keys of different kinds (text and numbers) are refused with the step that fixes them; an empty key is never "
    "found, and a note says how many rows had one.", "convention")
BASIS["table.remove_rows_found_in"] = _b(
    "An anti join: the rows whose key is not in the other table stay, in their order (pandas ~isin, Polars "
    "join(how=\"anti\")).",
    "keep_rows_found_in() for the opposite.",
    "Data preparation: finding what one table lacks (samples with no lab result) is the usual check before a join.",
    (), "P4", "Keys of different kinds are refused; a row with an empty key is never found, so it stays, and a note "
    "says so.", "convention")
BASIS["table.clean_column_names"] = _b(
    "R janitor::clean_names(): % becomes percent and # number, letters become plain ASCII, every run of other "
    "signs one \"_\", small letters, an x before a leading digit, _2 for a repeated name; pH becomes ph (janitor "
    "would split the capital: p_h).",
    "rename_column() for one name of your own.",
    "Data preparation: a fixed published rule (the janitor package, widely used in R) gives the same names every "
    "time and on every computer; not splitting capitals inside a word keeps unit and chemistry names (pH, OD600) "
    "readable.", (), "P3", "Each change is printed, old -> new; nothing changes when the names are already clean.",
    "convention")
BASIS["table.remove_rows_that_are_all_empty"] = _b(
    "A row goes only when every cell is empty; an empty cell is a missing value or text of only spaces (pandas "
    "dropna(how=\"all\"), Polars all_horizontal(is_null)).",
    "remove_rows_with_empty_cells_in() removes a row for one empty cell.",
    "Data preparation: spreadsheet exports leave blank rows between blocks of data; text of only spaces looks empty "
    "in a spreadsheet, so it counts as empty here as everywhere in simplydata (pandas and Polars count it as "
    "filled).", (), "P5", "The sentence says how many rows went.", "starting value")
BASIS["table.remove_columns_that_are_all_empty"] = _b(
    "A column goes only when every cell is empty (a missing value or text of only spaces).",
    "remove_columns() to remove columns by name.",
    "Data preparation: a column nobody filled in carries no information; the same definition of an empty cell as "
    "everywhere in simplydata.", (), "P5",
    "A table whose every cell is empty is refused; the sentence names the columns that went.", "starting value")
BASIS["table.show_duplicate_rows"] = _b(
    "Every copy is shown, the first one too (pandas duplicated(keep=False), Polars is_duplicated()), with its row "
    "number counted from 0; two empty cells count as the same; the table does not change.",
    "columns= to compare only some columns; remove_duplicate_rows(keep=) to remove them.",
    "Data preparation: looking at the repeats before removing them shows whether they are true repeats (pasted "
    "twice) or different measurements that share a key.", (), "P5",
    "The sentence says how many rows repeat and how many extra copies there are.", "convention")
BASIS["table.add_row_summary_column"] = _b(
    "Empty cells are left out of each row's summary (pandas skipna, Polars *_horizontal); a row with every cell "
    "empty gets an empty cell, also for the total (pandas sum(min_count=1)).",
    "show= \"average\", \"total\", \"median\", \"smallest\", \"biggest\", \"standard deviation\" or \"count\".",
    "Data preparation: an all-empty row has no total, so 0 (Polars' own sum_horizontal) would invent a value; "
    "pandas and Polars both skip single empty cells.", (), "P4",
    "Only number columns (any column for count); the sentence says how many rows had an empty cell.", "convention")
BASIS["table.turn_into_categories"] = _b(
    "The values in the order of in_order= (pandas Categorical(ordered=True), Polars Enum); a value not in the list "
    "stops the word with its name; without in_order= the order in which the values first appear.",
    "in_order= for your own order.",
    "Data preparation: pandas Categorical turns a value it does not know into an empty cell without a word, which "
    "hides typing mistakes (\"Severe\" for \"severe\"); Polars Enum refuses it, and simplydata does the same on both "
    "engines.", (), "P4", "Text columns only; values of only spaces become empty cells, with a note.", "convention")
BASIS["table.split_into_rows"] = _b(
    "The separator is plain text, not a pattern; a cell without it stays one row and an empty cell one empty row "
    "(pandas str.split + explode, Polars str.split + explode).",
    "split_column() to split into columns instead; a column of lists needs no separator=.",
    "Data preparation: one value per cell is what counts, joins and charts need (tidy data); a plain-text separator "
    "cannot be misread as a pattern (\";\" and \"|\" mean other things in patterns).", (), "P5",
    "A note says when new cells start or end with a space.", "convention")
BASIS["table.add_running_column"] = _b(
    "The running summary follows sorted_by= while the rows keep their place; an empty cell stays empty and is left "
    "out of the rows after it (pandas cumsum, Polars cum_sum).",
    "show= \"total\", \"average\", \"smallest\", \"biggest\", \"count\" or \"product\"; for_each_group_in=.",
    "Data preparation: pandas' expanding().mean() would carry the average on through an empty cell while its cumsum "
    "leaves the cell empty; simplydata treats every show= the same way.", (), "P5",
    "Number columns only (any column for count).", "convention")
BASIS["table.add_row_number_column"] = _b(
    "Numbers start at 0, as Python's enumerate and table.show() count, in the order of sorted_by=, while the rows "
    "keep their place (pandas cumcount(), Polars int_range(0, len).over()).",
    "for_each_group_in= to start again in each group.",
    "Python, NumPy and pandas count from 0; one counting rule for simplydata and the Python around it avoids off-by-one errors where they meet.", (), "P5", "", "convention")
BASIS["table.keep_groups_where"] = _b(
    "Whole groups stay or go, in their places; empty cells are left out of each summary; a group whose summary "
    "cannot be worked out is left out (pandas groupby().filter(), Polars filter(... .over())).",
    "count() for the rows of a group; summaries joined with and / or.",
    "Data preparation: a condition on single rows is refused here (keep_rows_where is the word for it), so a "
    "group condition cannot be confused with a row condition.", (), "P4",
    "The sentence says how many groups and rows stayed.", "convention")
BASIS["table.remove_groups_where"] = _b(
    "Whole groups go, the others stay in their places; a group whose summary cannot be worked out is never "
    "removed.",
    "keep_groups_where() for the opposite.",
    "The same rule as keep_groups_where, turned round: a group is removed only when the condition is surely true.",
    (), "P4", "The sentence says how many groups and rows went.", "starting value")
BASIS["table.join_with using="] = _b(
    "using={\"name\": \"student\"} pairs this table's column with the other table's; the key keeps this table's name "
    "only; check_that= runs pandas' and Polars' own validate= before anything is joined.",
    "check_that= \"each row has one match\", \"each key appears once in both\" or \"each key appears once here\"; "
    "keep=\"all rows from the other table\"; with_match_column=True.",
    "Data preparation: a key that repeats by mistake multiplies rows without a word; a check that names the "
    "repeated values stops it before the table changes.", (), "P4",
    "A failed check names the repeated values and the table they are in; keys of different kinds are refused.",
    "convention")
BASIS["table.spread_into_columns show="] = _b(
    "Rows and new columns stay in the order they first appear; a pair that never appears stays an empty cell for "
    "every show= (pandas pivot_table(aggfunc=), Polars pivot(aggregate_function=)).",
    "show= \"average\", \"total\", \"median\", \"smallest\", \"biggest\" or \"count\".",
    "Data preparation: Polars gives 0 for a total of no rows, which reads as a measurement; an empty cell keeps "
    "\"not measured\" apart from \"measured zero\".", (), "P4",
    "Without show=, repeated pairs stop the word with their names, so nothing is combined without your word.",
    "convention")
BASIS["table.change_column in_rows_where="] = _b(
    "The condition is read on the values before the change; a row it cannot check (an empty cell) keeps its value "
    "(pandas df.loc[mask, column] = value, Polars when/then/otherwise).",
    "replace_values_in(in_rows_where=) and fill_empty_cells_in(in_rows_where=) work the same way.",
    "Data preparation: pandas' chained assignment can fail without a word; one written condition, the same as "
    "keep_rows_where's, avoids it.", (), "P5",
    "A new value of another kind than the column is refused; a note says how many rows could not be checked.",
    "convention")
BASIS["table.keep_first_rows for_each_group_in="] = _b(
    "The first rows of each group in the table's present order; the rows keep their places (pandas "
    "groupby().head(), Polars int_range().over()); an empty group cell is a group of its own.",
    "sort_by() first to choose which rows come first; keep_last_rows and keep_rows_by_position take "
    "for_each_group_in= too.",
    "Polars group_by().head() would put each group's rows together; keeping the order makes the result easy to "
    "check against the table.", (), "P5", "", "convention")

# ---- 2026-11-25 (tables-2): tables phase, batch 2 (approved by Manish 2026-11-25)
BASIS["table.fill_empty_cells_from"] = _b(
    "Only empty cells take the other table's value (a missing value or text of only spaces); a filled cell never "
    "changes (pandas combine_first, Polars join + coalesce).",
    "join_with() to bring the other table's columns in; fill_empty_cells_in(from_column=) to fill from a column of "
    "the same row.",
    "Data preparation: pandas update() would overwrite filled cells, which loses data typed by hand; a key that is in "
    "the other table twice is refused, so it is never unclear which row fills.", (), "P4",
    "Keys of different kinds and columns of different kinds are refused; the sentence counts the cells filled in "
    "each column.", "convention")
BASIS["table.round_dates_in to_the="] = _b(
    "A time exactly half way goes up (10:30 to the hour is 11:00), as Polars dt.round(); pandas is made to agree "
    "with dt.floor() of the time plus half a step.",
    "down_to= (the start of the unit, pandas dt.floor / Polars dt.truncate) and up_to= (pandas dt.ceil).",
    "Data preparation: pandas dt.round() sends half way to the even unit, Polars up; one rule on both engines keeps "
    "the same table on both; a month or a year has no one length, so to_the= refuses them.", (), "P5",
    "Dates without a time of day are refused for hours, minutes and seconds.", "convention")
BASIS["table.change_time_zone_in"] = _b(
    "A clock time that never happened (summer time starts) or happened twice (it ends) becomes an empty cell, with a "
    "note (pandas tz_localize(nonexistent=\"NaT\", ambiguous=\"NaT\"), Polars replace_time_zone(non_existent="
    "\"null\", ambiguous=\"null\")).",
    "recorded_in= for clock times without a zone; to= for the clock to change to.",
    "Data preparation: the parents' default stops the whole column at one such time, and shifting it would invent a "
    "time; an empty cell keeps every other time and says what happened. Clock times without a zone are never "
    "assumed to be UTC.", (), "P4",
    "Zone names are checked against the IANA list with a did-you-mean; a column that has a zone refuses recorded_in=.",
    "convention")
BASIS["table.add_missing_combinations_of"] = _b(
    "Every combination of the values found in the columns gets a row; the rows come out sorted by those columns, a "
    "combination that is there twice keeps both rows, and a row with an empty key stays, at the end.",
    "add_missing_dates() for a run of dates.",
    "Data preparation: pandas reindex refuses repeated keys and R tidyr::complete() keeps them; keeping every row "
    "already there means the word only ever adds rows.", (), "P5",
    "The sentence says how many rows were added and how many combinations there are.", "convention")
BASIS["table.spread_into_yes_no_columns"] = _b(
    "One True/False column for each value, named \"column: value\", A to Z, after the other columns; the column "
    "itself stays; empty cells get a column of their own, \"column: (empty)\", last, named as the cross tables of "
    "count_rows name them (pandas get_dummies, Polars to_dummies).",
    "separator= for cells that hold several values (pandas str.get_dummies).",
    "Data preparation: pandas names the column of empty cells \"nan\" and Polars \"null\"; one plain name on both "
    "engines keeps the same table on both.", (), "P5",
    "Text columns only; a column that holds the value \"(empty)\" next to empty cells is refused, with the "
    "fill_empty_cells_in line that fixes it; a new name that already exists is refused.", "convention")
BASIS["table.add_column counted_in="] = _b(
    "Whole units counted towards zero, as for days: 1 hour 59 minutes is 1 hour (Polars total_hours(); pandas "
    "(end - start) / pd.Timedelta(hours=1), truncated).",
    "counted_in= \"days\" (the default), \"hours\", \"minutes\" or \"weeks\".",
    "Data preparation: the same rule as the whole days simplydata already counts, so a unit never changes how the "
    "count is cut.", (), "P5", "Two date columns only.", "convention")
BASIS["table.add_group_column into_equal_groups="] = _b(
    "Groups numbered 0 (the smallest values) to n - 1 (pandas labels=False), cut at the percentiles of the data (pandas qcut, Polars qcut); a "
    "value on a cut goes into the lower group; the cut points are printed.",
    "names= for names of your own; cut_at= for cut points of your own.",
    "Groups count from 0, as pandas qcut(labels=False) and every position in simplydata do.", (),
    "P5", "Too many equal values for n groups is refused with a plain sentence.", "convention")
BASIS["table.turn_into_text written_like="] = _b(
    "An example date is turned into strftime codes by a fixed table of its parts: the four-digit year, the number "
    "above 12 as the day, the other number as the month, month and weekday names, and a time joined by \":\".",
    "% codes may be given directly; turn_into_dates(written_like=) reads the same way.",
    "Data preparation: an example is easier to write than % codes, but 03/04/2026 cannot say which number is the day, "
    "so an example whose day is 12 or less is refused rather than guessed.", (), "P4",
    "A date that does not exist (31.02.2026) and a two-digit year are refused.", "starting value")
BASIS["table.count_rows with_totals="] = _b(
    "A \"(total)\" row and a \"(total)\" column (named like \"(empty)\"), each worked out from the rows "
    "themselves (pandas crosstab(margins=True), pivot_table(margins=True)); rows with an empty group or across= "
    "value stay in the table as \"(empty)\" and count in the totals; the same on find_total_of and "
    "find_average_of.",
    "across= is needed; with_totals= does not go with every= or in_percent=True.",
    "Data preparation: pandas margins give the total (or average) of all the rows in a row or column, not of the "
    "cells, but leave out rows with an empty key; simplydata cross tables keep them, so the totals do too. Polars "
    "has no margins, so simplydata works each total out with group_by().agg() on both engines.", (),
    "P5", "A table that already holds the value \"(total)\" is refused, with the replace_values_in line that "
    "renames it.", "convention")

# ---- 2026-11-25 (PR tables-3): tables phase, batch 3 (approved by Manish 2026-11-25)
BASIS["table.add_zeros_in_front_of"] = _b(
    "Zeros in front until the text has to_length= characters (pandas and Polars str.zfill); a longer text is never "
    "cut, a minus or plus sign stays in front, and an empty cell stays empty.",
    "turn_into_text() first for a column of numbers; other filling characters in pandas str.pad.",
    "Data preparation: IDs typed as 7 in one file and 007 in another never match in a join; padding the shorter ones "
    "is the usual fix, and cutting a longer one would change an ID without a word.", (), "P4",
    "A column that is not text is refused with the step that makes it text; the sentence says how many values were "
    "already longer.", "convention")
BASIS["table.show_rows_with_empty_cells_in"] = _b(
    "A row is shown when any of its cells (or of the columns= named) is empty, with its row number; text of only "
    "spaces counts as empty.",
    "columns= for some columns only; remove_rows_with_empty_cells_in() or fill_empty_cells_in() afterwards.",
    "Data preparation: looking at the rows with a hole before removing them shows whether they are spread over the "
    "table or all from one place or time (this cannot prove that they are missing at "
    "random).", (), "P4", "", "starting value")
BASIS["table.show_differences_from"] = _b(
    "Rows compared in order, two empty cells the same (pandas compare); differing cells listed as row, column, "
    "this, other.",
    "check_if_same_as() for a plain same or not.",
    "Data preparation: after cleaning, the cells a step changed should be the ones meant; listing only those makes "
    "the check quick.", (), "P4",
    "Tables with other columns or another number of rows are not compared cell by cell: simplydata says how they "
    "differ.", "convention")
BASIS["table.check_if_same_as"] = _b(
    "The same columns in the same order, the same rows, the same values and the same kinds (pandas and Polars "
    "equals); two empty cells count as the same.",
    "show_differences_from() lists every differing cell.",
    "Data preparation: a strict check (kinds too) catches a column that turned from whole numbers into decimals or "
    "text; the sentence names the first difference.", (), "P4", "", "convention")
BASIS["table.run_sql"] = _b(
    "DuckDB, with the table called data; no extensions loaded or installed on their own, no files, the settings "
    "locked, and one SELECT only. Without DuckDB the word stops with the install line.",
    "sdata.run_sql() for queries on files; the table words for the same jobs without SQL.",
    "Privacy: simplydata is used on sensitive data, so a query must never fetch from or send to the web, open a "
    "file, install anything or write a file; DuckDB's own settings and its own parser's statement type enforce it. "
    "Polars SQL is not used as a stand-in: its read_csv and read_parquet table functions can open any file.", (),
    "P4",
    "A query with a web or cloud address, more than one statement, or anything but a SELECT is refused before it "
    "runs.", "starting value")
BASIS["sdata.run_sql"] = _b(
    "DuckDB on the files of this computer; no extensions loaded or installed on their own, the settings locked, and "
    "one SELECT only.",
    "table.run_sql() on a table already read; sdata.table() to read a file whole.",
    "Privacy: the query reads local files only, so data never leave the computer; DuckDB reads only the rows and "
    "columns a query needs, which keeps big files quick.", (), "P4",
    "An address such as https:// or s3:// is refused before DuckDB sees it; so are statements that are not a "
    "SELECT.", "starting value")
BASIS["table.make_one_table_for_each_group_in"] = _b(
    "Groups in the order they are first seen, rows in their order, an empty value a group of its own; one column's "
    "tables are found by the value itself.",
    "for_each_group_in= on most words works group by group without splitting the table.",
    "Data preparation: pandas groupby sorts the groups and drops empty keys by default, and Polars partition_by "
    "keeps them; one rule for both keeps every row.", (), "P3", "", "convention")
BASIS["table.find_summary_of show="] = _b(
    "\"first\" and \"last\": the first and last filled value in the order of the rows (empty cells left out, as "
    "pandas groupby first() and last()).",
    "sort_by() first for another order; every= for one row per period (open, high, low, close).",
    "Data preparation: every other measure leaves empty cells out, so first and last do too; pandas does this by "
    "default and Polars after drop_nulls().", (), "P3", "", "convention")
BASIS["table.sort_by biggest_first="] = _b(
    "A list gives each column its own direction; rows that tie keep their order.",
    "biggest_first=True or False for every column at once.",
    "Data preparation: sorting by class A to Z and marks best first is a common need; pandas ascending= means the "
    "opposite, so it points to biggest_first= instead of running.", (), "P3",
    "A list of the wrong length, or with anything but True and False, is refused.", "convention")
BASIS["table.gather_into_rows starts_with="] = _b(
    "starts_with=, ends_with= and matches_pattern= choose the columns by their names as keep_columns does, in table "
    "order (capital letters matter).",
    "A list of columns; one way at a time.",
    "Data preparation: wide files name repeated measures with a shared start (pain_week_0, pain_week_4); choosing "
    "them by it avoids typing every name.", (), "P5", "No match is refused with the column names there are.",
    "starting value")
BASIS["table.join_with match="] = _b(
    "\"nearest before\" (pandas merge_asof direction=\"backward\"), both tables sorted by the date first and the "
    "rows put back in order; within= as a time such as \"2 days\".",
    "\"nearest after\", \"nearest\"; keep=\"all rows from this table\" keeps rows with nothing near enough.",
    "Data preparation: measurements at different times (a river and a rain gauge) are matched to the last reading "
    "before each one, which is what was known then; a limit stops a match to a reading weeks away.", (), "P4",
    "Empty dates are refused, and dates or numbers are needed in both tables.", "convention")
BASIS["table.save in_table="] = _b(
    "Replace that one table and keep the other tables of the database file (pandas to_sql(if_exists=\"replace\"), "
    "no row labels); DuckDB files through DuckDB with no extensions.",
    "in_sheet= for Excel; sdata.table(table_name=) to read it back.",
    "Data preparation: mirrors in_sheet=, so several tables go into one file and saving again never removes the "
    "others.", (), "P4", "A database file without in_table= is refused with an example.", "convention")

# ---------------------------------------------------------------- charts phase, batch 2 (approved by Manish 2026-11-25)
BASIS["draw_wind_rose"] = _b(
    "A compass (north at the top, clockwise); bars every 30 degrees centred on their direction, counted by NumPy "
    "histogram2d; about five speed bands at round numbers (matplotlib MaxNLocator), stacked slowest first.",
    "every= for the width of the bars; without speed= one count per direction.",
    "Showing results: wind and current roses are read as compasses; a bar centred on north holds the winds from "
    "345 to 15 degrees, as in meteorology.", (), "P5", "every= must go into 360 evenly; directions are degrees.",
    "convention")
BASIS["draw_arrow"] = _b(
    "A plain arrow 1.5 points wide from start to end, in the text colour; words from labelled= centred on the "
    "start.",
    "colour=, thickness=, labelled=.",
    "Showing results: an arrow that starts and ends exactly at the places given points at what it means to.",
    (), "P5", "start= and end= must be two different [x, y] places.", "starting value")
BASIS["put_chart_inside"] = _b(
    "The other chart in the top-left corner, 0.4 of this chart's size, 0.03 in from the edges, with small text.",
    "where= another corner; size= from 0.1 to 0.6.",
    "Showing results: a small overview or close-up in a corner keeps the main chart readable.", (), "P5",
    "Only a flat chart with one panel goes inside; a chart cannot go inside itself.", "starting value")
BASIS["draw_histogram y="] = _b(
    "10 bins along each axis, coloured with viridis as heatmaps are, with a colour bar named after what is counted.",
    "with_bins= one number; show=\"percent\" or \"density\"; use_colour_scale().",
    "Showing results: viridis is readable in grey and by readers with colour blindness.", (), "P5",
    "stacked=, cumulative=, bin_width= and drawn_as= do not go with y=.", "starting value")
BASIS["draw_violins in_halves="] = _b(
    "seaborn violinplot(split=True): the two groups of colour= as the two halves, cut at the smallest and largest "
    "value, with a small gap.",
    "in_halves=False for two whole violins side by side.",
    "Showing results: two halves put two shapes face to face, so they are easy to compare.", (), "P5",
    "Needs colour= a column.", "convention")
BASIS["draw_dots show="] = _b(
    "seaborn pointplot with no line between the dots; caps on error bars; colour groups side by side.",
    "show= as on bars; error=\"standard deviation\", \"standard error\" or \"confidence interval\".",
    "Showing results: a line between groups would suggest a trend that groups do not have; side by side, error "
    "bars do not cover each other.", (), "P5", "show=\"count\" is refused (use draw_count_bars).", "starting value")
BASIS["draw_bars stacked="] = _b(
    "stacked=\"percent\": each group's total as a percent of the stack's total (pandas div and sum), with the axis "
    "named \"percent of total\" the column; a group with no rows at an x counts as 0, with a note.",
    "show=\"average\" for shares of averages (with a note); stacked=True for the values themselves; also on "
    "draw_area.",
    "Showing results: shares are compared better when every stack has the same height, and a share means a part of "
    "a total, so totals are the normal.", (), "P5",
    "Needs colour= a column to stack; values below 0 are refused; a stack whose total is 0 is drawn empty, with a "
    "note.", "convention")
BASIS["draw_pie hole="] = _b(
    "A ring whose width is 1 - hole of the radius (matplotlib wedgeprops width), the percents in the middle of "
    "the ring.",
    "No hole for a full pie.",
    "Showing results: percents inside the ring stay readable whatever the hole.", (), "P5",
    "hole= between 0 and 0.9.", "starting value")
BASIS["draw_surface with_height_lines="] = _b(
    "Ten height lines on the floor of the box (at the lowest height), in the surface's colours (matplotlib "
    "contour with zdir=\"z\").",
    "as_wires=True for a wire frame instead of a filled surface.",
    "Showing results: lines on the floor show the shape without hiding any part of the surface.", (), "P5", "",
    "starting value")
BASIS["draw_line_at_y between="] = _b(
    "From the low to the high value only (matplotlib hlines), grey, dashed and 1.5 points wide as the full line.",
    "between= on draw_line_at_x too (vlines).",
    "Showing results: a target that holds for part of the range is drawn only there.", (), "P5",
    "The low end must come first.", "convention")
BASIS["use_font_size title="] = _b(
    "title= and ticks= replace only those sizes; the other sizes follow the first number.",
    "use_font_size(12) alone scales every size together.",
    "Showing results: journals often ask for one size for tick words and another for titles.", (), "P5",
    "Sizes from 4 to 60.", "starting value")

# ---------------------------------------------------------------- charts phase, batch 3 (approved by Manish 2026-11-25)
BASIS["break_between_y"] = _b(
    "The matplotlib gallery's broken axis: the chart drawn twice on two panels of equal height that share x, the "
    "lower one up to the first number and the upper one from the second, with short slanted lines at the break.",
    "Leave the break out and use use_log_scale_y() or a second chart when the values are far apart.",
    "Showing results: a broken axis hides how far apart the two parts are, so simplydata prints a note to say in the "
    "caption what is left out, and a web page refuses it.", (), "P5",
    "Both numbers inside the drawn range: something must be drawn below the first and above the second.",
    "convention")
BASIS["draw_hexagon_bins"] = _b(
    "About 20 hexagons across the x range (matplotlib hexbin gridsize=20); hexagons with no rows left out "
    "(mincnt=1); viridis, with a colour bar named \"count\".",
    "with_bins= another number of hexagons across; use_colour_scale() for other colours.",
    "Showing results: viridis is readable in grey and by readers with colour blindness, as on heat maps; empty "
    "hexagons drawn in the lowest colour would look like a count of 1.", (), "P5",
    "with_bins= a whole number from 3 to 200.", "starting value")
BASIS["draw_side_histograms drawn_as="] = _b(
    "drawn_as=\"density\": seaborn's density curve (kdeplot: Gaussian kernel, Scott's bandwidth) on each edge, "
    "filled; with colour groups one outline per group, each with an area of 1.",
    "drawn_as=\"bars\" (normal) for histograms.",
    "Showing results: each group's own curve shows its shape whatever its size, as draw_density() does.", (), "P5",
    "drawn_as= is \"bars\" or \"density\".", "convention")
BASIS["draw_time_bars"] = _b(
    "Bars 0.8 of a row high, the first row of the table at the top, one colour (or one per group of colour=).",
    "colour= a column for groups; label_x / label_y for the axis names.",
    "Showing results: a plan is read from the top down, in the order the rows were written.", (), "P5",
    "start= and end= both dates or both numbers; no row may end before it starts.", "starting value")
BASIS["draw_rectangle"] = _b(
    "Filled with a quarter of the colour (see-through), with a solid edge 1.5 points wide, in the first colour.",
    "hollow=True for the outline only; colour= and transparency= for another look.",
    "Showing results: a see-through fill marks an area without hiding the marks inside it.", (), "P5",
    "x_between= and y_between= each two numbers (or dates), the low end first.", "starting value")
BASIS["draw_residual_dots"] = _b(
    "seaborn residplot (a straight line by least squares, a dotted line at 0), with the y-axis named \"residual "
    "of\" the column.",
    "fit_line() on the dots themselves to see the line.",
    "Showing results: the axis name says the dots are what is left after the line, not the column itself.", (),
    "P5", "x= and y= columns of numbers.", "convention")
BASIS["draw_event_lines"] = _b(
    "One row of lines for each group of y=, in the order they first appear; lines 0.8 of a row long and 1.5 points "
    "wide (matplotlib eventplot).",
    "Without y= all lines on one row; thickness= for the width.",
    "Showing results: rows in the table's order keep the groups where the reader expects them.", (), "P5",
    "colour= is the column of y= or one colour.", "starting value")
BASIS["draw_bars_3d"] = _b(
    "One bar per row, standing on 0, 0.8 of the smallest gap between two places wide and deep; names along an axis "
    "at 0, 1, 2 ... in the order they first appear; a note that a heat map is often clearer.",
    "draw_heatmap() for the same numbers in two dimensions.",
    "Showing results: 3D bars hide each other and their heights are hard to read, so simplydata says so once.", (),
    "P5", "Each place (x and y) needs one row.", "starting value")

# ---- NumPy + SciPy phase, batch 1 (approved by Manish 2026-11-25)
BASIS["nums.turn_into_yes_or_no"] = _b(
    "An empty number is no; the numbers themselves do not change (new yes or no values come back).",
    "is_empty=True for yes where the numbers are empty; & | ~ to join tests.",
    "As NumPy, where nan > 20 is False, so the answer matches the NumPy line; keeping the numbers lets the same "
    "values make several tests.", (), "P3", "One condition at a time, as keep_each_number_that.", "convention")
BASIS["nums.check_if_all_numbers"] = _b(
    "Empty numbers are skipped, and the sentence says how many were skipped.",
    "count_empty_numbers() and replace_each_number_that(is_empty=True, with_value=...) first, to decide them yourself.",
    "The same rule as every simplydata summary (empty values are skipped, with a note); NumPy's np.all would say "
    "False for any nan.", (), "P5", "One condition at a time.", "starting value")
BASIS["nums.take_sin"] = _b(
    "Angles in radians, as NumPy; full_turn=360 (or \"degrees\") for degrees.",
    "full_turn=360, or 24 for hours; change_angles_to(\"degrees\") or (\"radians\") to change the numbers themselves.",
    "Radians keep the printed NumPy line exactly the same as the word; the sentence "
    "says which unit was used every time.", (), "P3", "full_turn= is a number above 0, \"degrees\" or "
    "\"radians\".", "convention")
BASIS["nums.find_where_biggest"] = _b(
    "The position counted from 0, NumPy's own index; empty values skipped (np.nanargmax); on a tie, the first.",
    "over= for one position along a direction of a grid or block.",
    "Positions count from 0 everywhere in simplydata, as in Python and NumPy, so "
    "numbers[position] is the number found.", (), "P5", "All-empty numbers are refused.", "convention")
BASIS["block.find_average"] = _b(
    "over= names the directions that go and in_each= the ones kept; empty values are skipped (np.nanmean).",
    "over=[...] for several; no option for one number for the whole block.",
    "Named directions remove NumPy's axis numbers and keepdims=True: the result keeps its names and lines up with "
    "the block by name.", (), "P5", "Unknown names are refused with the names "
    "the block has.", "starting value")
BASIS["block.keep_where"] = _b(
    "The range is taken in either order, and turned round when the labels run downward (xarray sel).",
    "is_one_of= for exact labels; keep_by_position_in for positions.",
    "Many ocean and climate files store latitude from north to south; xarray then gives nothing for a range written "
    "low to high, with no error. Turning it round removes that trap.", (), "P4",
    "A direction without labels is refused, with the position word to use.", "starting value")
BASIS["block.change_shape_to"] = _b(
    "The numbers are read row by row (NumPy's C order), and one_row_per= must be the first direction.",
    "move_direction() first, to put another direction first; fill=\"repeat\" for a new size (np.resize).",
    "NumPy's own order, so the result equals reshape; a reshape that would mix directions is refused instead of "
    "scrambling them silently.", (), "P4", "The sizes must multiply to the count of numbers.",
    "convention")

# ---- NumPy + SciPy phase, batch 2 (approved by Manish 2026-11-25)
BASIS["block.save"] = _b(
    "A .nc file is written as netCDF-4 with the h5netcdf engine, every variable compressed (zlib, level 4), with the "
    "directions' names and labels.",
    "Another ending (.csv, .xlsx, .parquet ...) writes the block's long table instead.",
    "netCDF-4 is the usual file of ocean and climate grids and keeps names, labels and units with the numbers; "
    "compression loses nothing (the numbers come back exactly) and level 4 is the middle of zlib's range.", (), "P5",
    "Web addresses are refused: simplydata opens only the file you name; it never downloads or sends anything.",
    "starting value")
# batch 32 (S4, approved by Manish 2026-11-28): MATLAB files
BASIS["sdata.number_block values= (a MATLAB file)"] = _b(
    "A .mat file is read with SciPy io.loadmat, keeping MATLAB's own size: a MATLAB column of 5 numbers is a block "
    "of 5 x 1; values= picks the variable, and the variables are listed when there are several.",
    "values=[\"a\", \"b\"] stacks variables of the same size as a new direction \"variable\"; "
    "block.remove_directions_of_size_one() drops the directions of size 1 afterwards.",
    "Keeping the size means a block saved back gives the same MATLAB array, and a row and a column are never mixed "
    "up. MATLAB 7.3 files are HDF5, which SciPy does not read: they are refused with the way to save them as "
    "version 7.",
    (), "P5", "Only arrays of numbers; text, cells and structs are refused. Web addresses are refused.", "convention")
BASIS['block.save "out.mat"'] = _b(
    "A .mat file is written by SciPy io.savemat with one compressed variable, named as in the file the block came "
    "from (or \"values\").",
    ".nc keeps the directions' names and labels too.",
    "MATLAB arrays have no direction names or labels, so the numbers alone go in; compression loses nothing.", (),
    "P5", "Web addresses are refused: simplydata writes only the file you name.", "convention")
BASIS["sdata.number_block keep_on_disk="] = _b(
    "Off: the numbers of a file are read at once. keep_on_disk=True leaves them in the file; keep_where, "
    "keep_by_position_in and get_numbers_nearest_to cut it there (xarray isel), and any other word reads them once, "
    "with a note.",
    "keep_on_disk=True for a file bigger than memory; cut it before the word that reads it.",
    "Reading at once is what a beginner expects (every word works at once); xarray's lazy opening is kept for big files "
    "without needing dask.", (), "P5", "Several files (a pattern) are read at once; keep_on_disk= takes one file.",
    "starting value")
# ---- NumPy gaps (2026-12-06, under the owner's standing approval): options a sibling has, NumPy's own files
BASIS["nums.find_average weights="] = _b(
    "Each number counts as much as its weight (NumPy np.average(x, weights=w)); a number or a weight that is empty "
    "is left out, and the sentence says how many.",
    "Leave out weights= for the plain average; table.find_average_of(weights=) for weights in a column.",
    "The same meaning as table.find_average_of(weights=) (R weighted.mean()), so a list and a column give one answer; "
    "leaving out the empty ones is what find_average does with them, said out loud rather than guessed.", (), "P3",
    "A weight below 0, weights that add up to 0, or a different number of weights stop with advice.", "convention")
BASIS["nums.turn_into_yes_or_no within="] = _b(
    "Yes where the difference is at most within= (NumPy np.isclose with rtol=0 and atol=within); an empty number "
    "is no.",
    "Leave out within= for exact equality; numbers.check_if_same_as(other, within=) for one answer for all.",
    "The same rule as check_if_same_as(within=) (np.allclose(rtol=0)): one difference you choose, with no hidden "
    "relative part, so the answer does not change with the size of the numbers.", (), "P5",
    "within= goes with is_equal_to= alone; it needs a number from 0 up.", "convention")
BASIS["nums.check_if_all_numbers is_="] = _b(
    "With is_= every number is tested, the empty ones too (an empty number is not finite), as np.asarray_chkfinite "
    "checks.",
    "The other conditions (is_above= ...) skip empty numbers; numbers.count_empty_numbers() counts them.",
    "Asking whether all numbers are finite is asking about the empty ones too, so they cannot be skipped.", (), "P5",
    "is_= goes alone, without the other conditions.", "starting value")
BASIS['nums.save ".npy"'] = _b(
    "NumPy files are read with allow_pickle=False: a file that holds Python objects is refused.",
    "Save numbers only (numbers.save(\"x.npy\")); other files: .csv, .parquet, .xlsx.",
    "Reading a pickled array can run code, which is unsafe for sensitive data; NumPy itself made allow_pickle=False "
    "its default for that reason.", (), "P4",
    "A file of another shape stops with the word that reads it (number_list, number_grid or number_block). Web "
    "addresses are refused.", "convention")
BASIS['block.save ".npz"'] = _b(
    "A .npz file is written compressed (np.savez_compressed) with one array, named as in the file the block came "
    "from (or \"values\").",
    ".npy writes the one array without the archive (np.save).",
    "Compression loses nothing, and np.load reads compressed and plain .npz files the same way.", (), "P5",
    "Web addresses are refused: simplydata writes only the file you name.", "starting value")
BASIS["sdata.number_block keep_on_disk= (a .npy file)"] = _b(
    "Off: the numbers are read at once. keep_on_disk=True maps the .npy file read-only (np.load(mmap_mode=\"r\")) "
    "and copies the numbers the first time a word needs them.",
    "keep_on_disk=True for a file bigger than memory.",
    "As for a netCDF file kept on disk: reading at once is what a beginner expects; mapping read-only means the file "
    "itself is never written.", (), "P5", "A .npz file is read whole, one array at a time (values=).",
    "starting value")
BASIS["block.find_dot_product_with"] = _b(
    "Directions are matched by name; without over=, every direction both blocks have is totalled (NumPy tensordot "
    "over all of them, through einsum with one letter for each name).",
    "over= names the directions to total; a direction both have that over= leaves out is multiplied place by place.",
    "Matching by name cannot mix up two directions of the same size, which matching by position can; the sentence "
    "shows the einsum letters, so the NumPy call is visible.", (), "P5",
    "Directions of different sizes stop with block.show_how_it_lines_up_with(other) as the advice; empty values stop.",
    "starting value")
BASIS["block.find_summary by_running="] = _b(
    "One number for each line along the directions over= names (NumPy apply_along_axis); empty numbers go to your "
    "function as they are (NaN).",
    "in_each= names the directions kept instead; numbers.find_summary(by_running=) gives one number.",
    "Which empty numbers to drop is the function's business, so none are dropped without being asked, and the "
    "sentence says how many there were.", (), "P5",
    "A function giving several numbers or text stops with the advice to use np.apply_along_axis on as_numpy().",
    "starting value")
BASIS["nums.turn_into_whole_numbers"] = _b(
    "64-bit whole numbers (NumPy int64); a part after the point, an empty or an infinite number stops with the word "
    "that deals with it first.",
    "numbers.round_to(), round_down(), round_up() or take_whole_part() first; "
    "replace_each_number_that(is_empty=True, with_value=0) for the empty ones.",
    "Which way to round is a choice only you can make: NumPy astype cuts the part after the point off without a word, "
    "an error passing silently (refuse to guess). Smaller whole numbers (int8 ... int32) wrap round on overflow "
    "(127 + 1 = -128), so simplydata keeps 64 bits.", (), "P4",
    "Numbers beyond the 64-bit range stay decimal numbers, with a sentence.", "starting value")
BASIS["block.find_values_at"] = _b(
    "Straight lines between the neighbouring labels (test_method=\"linear\"), along each direction named; places "
    "outside the labels are empty.",
    "test_method=\"nearest\" or \"cubic\".",
    "The same rule as table.find_values_at and xarray interp (SciPy interpn underneath), so the numbers agree with "
    "both; nothing is extended beyond the data without being asked.", (), "P3",
    "Text labels are refused; the labels must run steadily up or down.", "convention")
BASIS["block.smooth"] = _b(
    "A moving average of window=5 places along each direction named; the edges without a full window are empty "
    "(ends=\"empty\"), as numbers.smooth.",
    "ends=\"reflect\" or \"mirror\" (SciPy's modes of those names); test_method=\"gaussian\" (width=2) or "
    "\"median\".",
    "The same starting values as numbers.smooth (R stats::filter leaves the ends empty), so a block smoothed along one "
    "direction gives what each list of numbers would give.", (), "P3",
    "window= is odd, so it is centred; empty values are refused.", "convention")
BASIS["grid.smooth"] = _b(
    "The moving average of window=5 cells along the rows and the columns together (a picture blurred, SciPy ndimage "
    "uniform_filter); the edges without a full window are empty (ends=\"empty\"). For \"gaussian\" (width=2) and "
    "\"median\" the edge number is repeated (SciPy mode \"reflect\"), and the bell curve is cut at 4 standard "
    "deviations.",
    "test_method=\"gaussian\", \"median\" and more; over=\"row\" or \"column\" for one direction; window=, width=; "
    "ends=\"reflect\" or \"mirror\" (SciPy's modes of those names).",
    "The window and the empty edges are simplydata's own choice, the same as numbers.smooth: an average of fewer real "
    "cells is not shown as if it were a full one. SciPy's uniform_filter takes 3 cells and repeats the edge number. "
    "\"gaussian\" and \"median\" treat the edges as SciPy's gaussian_filter and median_filter do.", (), "P5",
    "Empty values are refused.", "starting value")
BASIS["grid.smooth test_method=\"gaussian\""] = _b(
    "Along the rows and the columns together; the edge number is repeated (SciPy mode \"reflect\") and the bell curve "
    "is cut at 4 standard deviations.",
    "over=\"row\" or \"column\" for one direction; width=; ends=\"mirror\" (SciPy mode \"mirror\").",
    "SciPy ndimage's own defaults, so the grid equals gaussian_filter in scipy.ndimage.", (), "P3",
    "Empty values are refused.", "convention")
BASIS["block.change_size_to"] = _b(
    "Straight lines between the numbers (SciPy ndimage.zoom, order 1); number labels are filled in the same way.",
    "test_method=\"nearest\" (order 0) or \"cubic\" (order 3).",
    "Linear filling in makes no new highs or lows (cubic can overshoot), so the new numbers stay within the old "
    "ones.", (), "P5", "Empty values are refused; sizes are whole numbers.", "starting value")
BASIS["block.rotate by_degrees="] = _b(
    "The size and labels are kept (reshape=False) and the corners that come from outside are empty; straight lines "
    "fill in between the numbers.",
    "test_method=\"nearest\" or \"cubic\"; by_quarter_turns= for quarter turns without filling in.",
    "An empty corner is honest about places with no data, where SciPy's default would put 0, a number that was never "
    "measured.", (), "P4", "Empty values are refused.", "starting value")
BASIS["nums.make_random_picks"] = _b(
    "Each pick is put back (putting_back=True), each number equally likely; with_chances= must add up to 1.",
    "putting_back=False; with_chances=[...]; with_seed= to repeat the picks.",
    "Putting back is NumPy's choice default and what a bootstrap sample needs. Chances that do not add up to 1 are "
    "refused rather than divided by their total, so no weight is changed silently.", (), "P3",
    "Without putting back, at most as many picks as numbers.", "convention")
BASIS["nums.turn_into_log_odds"] = _b(
    "0, 1 and numbers outside 0 to 1 become empty, with a note.",
    "replace_each_number_that first, to move 0 and 1 a little inside, if your field does that.",
    "SciPy gives -inf and inf for 0 and 1; simplydata's rule for a sum with no answer is an empty value and a note, "
    "never infinity (the same as take_log).", (), "P5", "The note counts the numbers that became empty.",
    "starting value")

# ---------------------------------------------------------------- numbers phase, batch 3 (approved by Manish 2026-11-25)
REFERENCES.update({
    "piessens1983": _ref("Piessens et al. 1983", "Piessens R, de Doncker-Kapenga E, Überhuber CW, Kahaner DK (1983). QUADPACK: A Subroutine Package for Automatic Integration. Springer Series in Computational Mathematics 1. Springer, Berlin.", doi="10.1007/978-3-642-61786-7"),
    "dormand1980": _ref("Dormand & Prince 1980", "Dormand JR, Prince PJ (1980). A family of embedded Runge-Kutta formulae. Journal of Computational and Applied Mathematics 6:19-26.", doi="10.1016/0771-050X(80)90013-3"),
    "soetaert2010": _ref("Soetaert et al. 2010", "Soetaert K, Petzoldt T, Setzer RW (2010). Solving Differential Equations in R: Package deSolve. Journal of Statistical Software 33(9):1-25.", doi="10.18637/jss.v033.i09"),
    "almohy2009": _ref("Al-Mohy & Higham 2009", "Al-Mohy AH, Higham NJ (2009). A New Scaling and Squaring Algorithm for the Matrix Exponential. SIAM Journal on Matrix Analysis and Applications 31:970-989.", doi="10.1137/09074721X"),
    "barber1996": _ref("Barber et al. 1996", "Barber CB, Dobkin DP, Huhdanpaa H (1996). The quickhull algorithm for convex hulls. ACM Transactions on Mathematical Software 22(4):469-483.", doi="10.1145/235815.235821"),
    "ahmed1974": _ref("Ahmed et al. 1974", "Ahmed N, Natarajan T, Rao KR (1974). Discrete Cosine Transform. IEEE Transactions on Computers C-23:90-93.", doi="10.1109/T-C.1974.223784"),
    "meurer2017": _ref("Meurer et al. 2017", "Meurer A, Smith CP, Paprocki M et al. (2017). SymPy: symbolic computing in Python. PeerJ Computer Science 3:e103.", doi="10.7717/peerj-cs.103"),
})

BASIS["sdata.formula"] = _b(
    "Every letter of the formula is handed to SymPy as a plain Symbol of its own (no assumptions such as positive or "
    "real), so E, I, N, S and beta stay letters.",
    "letters_are= gives a letter SymPy's assumptions (positive, zero or more, negative, real, whole number); write "
    "pi for 3.14159... and exp(1) for e.",
    "SymPy's parser alone reads E as the number e, I as the imaginary unit and N, S, beta as its own functions, which "
    "would change a researcher's formula without a word (Meurer et al. 2017 describe the parser).", ("meurer2017",),
    "P4", "The text is checked with Python's ast first: numbers, letters, + - * / ** ^, brackets and the functions "
    "of fit_formula only; an equation (=) is refused with a pointer to sdata.solve(exactly=True).", "convention")
BASIS["f.find_value_at"] = _b(
    "One value: a decimal is put in as the fraction it stands for (SymPy nsimplify) and the answer is worked out "
    "exactly before it becomes a decimal (subs, then evalf). Many values: SymPy lambdify with NumPy and SciPy.",
    "None; for exact answers use put_in(x=...) and keep the formula.",
    "Exact arithmetic first loses no digits on the way; lambdify is SymPy's own route to fast numbers.",
    ("meurer2017",), "P3", "Every letter needs a value; a value that is not an ordinary number is refused.",
    "convention")
BASIS["f.find_limit_as"] = _b(
    "At a number, the limit from both sides (SymPy limit(dir=\"+-\")); at infinity, from below.",
    "from_side=\"above\" or \"below\" for one side only (SymPy dir=\"+\" or \"-\"); when the two sides differ, "
    "simplydata says so and gives the value from each.",
    "A limit in school maths and in most textbooks is two-sided; SymPy's own default (from above only) would give a "
    "value where the limit does not exist, such as 1/x at 0.", ("meurer2017",), "P4",
    "goes_to= is a number, \"infinity\" or \"-infinity\".", "starting value")
BASIS["f.find_taylor_series"] = _b(
    "Around 0, up to the power 4 (SymPy series with n = up_to_power + 1, the rest left out with removeO).",
    "around= another point; up_to_power= more or fewer powers.",
    "A few powers show the shape near the point; the option names the highest power kept, not SymPy's order of the "
    "left-out term, which learners misread.", (), "P5", "up_to_power= a whole number, 0 or more.",
    "starting value")
BASIS["sdata.find_area_under"] = _b(
    "SciPy integrate.quad (QUADPACK's adaptive Gauss-Kronrod rules, as R integrate()), with SciPy's own tolerances "
    "(1.49e-8).",
    "test_method=\"gauss\" (fixed_quad, 5 points); exactly=True (SymPy integrate).",
    "QUADPACK (Piessens et al. 1983) is the standard library for one-dimensional integrals in SciPy and R; R "
    "integrate() calls the same routines with a looser tolerance (about 1.2e-4).", ("piessens1983",), "P3",
    "The formula has one letter (known= fixes others); SciPy's warnings are passed on as notes.", "convention")
BASIS["sdata.find_area_under test_method="] = _b(
    "test_method=\"gauss\": Gauss-Legendre with 5 points (SciPy fixed_quad's own default), exact for polynomials up "
    "to the power 9.",
    "test_method=\"quad\" (the default) for an error estimate and infinite ends.",
    "The fixed rule needs no stopping rule; SciPy's default number of points is kept.", (), "P3",
    "Both ends must be numbers.", "convention")
BASIS["sdata.find_volume_under"] = _b(
    "SciPy integrate.dblquad (two letters), tplquad (three) or nquad (more), QUADPACK in each direction; the first "
    "letter of between= is the outer one.",
    "None: the order of between= sets the order of the letters.",
    "Nested QUADPACK integrals are SciPy's standard for constant limits (Piessens et al. 1983).", ("piessens1983",),
    "P3", "A range for every letter and no other.", "convention")
BASIS["sdata.find_path_over_time"] = _b(
    "SciPy integrate.solve_ivp with RK45 (Dormand-Prince), relative and absolute tolerance 1e-6 as R deSolve; the "
    "table holds the times of time_step= (else the solver's own steps).",
    "test_method=\"LSODA\" (R deSolve's default), \"stiff\" (Radau), \"BDF\", \"DOP853\", \"RK23\"; exactly=True "
    "(SymPy dsolve).",
    "RK45 is SciPy's and MATLAB's (ode45) default for problems that are not stiff (Dormand & Prince 1980); SciPy's "
    "own relative tolerance (1e-3; its absolute one is 1e-6) is looser than R deSolve's (1e-6 for both; Soetaert et "
    "al. 2010), which is used so that both agree.",
    ("dormand1980", "soetaert2010"), "P3",
    "Every value that changes has a start; letters that do not change need known=; the solver's failure is said.",
    "convention")
BASIS["sdata.find_path_over_time exactly="] = _b(
    "SymPy dsolve with the start as its initial condition, the answer written as simply as SymPy can (simplify).",
    "Without exactly=True: the path in numbers (solve_ivp).",
    "dsolve is SymPy's own solver of differential equations (Meurer et al. 2017).", ("meurer2017",), "P3",
    "One equation only; an answer SymPy can give only as an equation (not a formula) is refused, with a sentence.",
    "convention")
BASIS["nums.turn_into_running_area"] = _b(
    "The trapezoid rule (SciPy cumulative_trapezoid) with the first value 0, so the result is as long as the "
    "readings; time step 1 unless given or remembered.",
    "test_method=\"simpson\" (cumulative_simpson); time_step= or sampling_rate=.",
    "The trapezoid rule assumes nothing about the curve between readings; it is SciPy's, MATLAB's (cumtrapz) and "
    "R pracma's (cumtrapz) standard.", (), "P3", "Empty values are refused.", "convention")
BASIS["nums.find_coherence_with"] = _b(
    "Welch's method (SciPy signal.coherence: Hann window, half-overlapping segments of 256 readings); a recording "
    "shorter than 1152 readings is cut into eight half-overlapping segments (as MATLAB mscohere).",
    "time_step= or sampling_rate= for the frequencies.",
    "Coherence is an average over segments (Welch 1967): with one segment it is 1 at every frequency, so short "
    "recordings take MATLAB's default of eight segments instead of SciPy's fixed 256 readings.", ("welch1967",),
    "P4", "The two recordings must have the same length, at least 16 readings and no empty values.", "convention")
BASIS["nums.take_cosine_transform"] = _b(
    "The type-2 discrete cosine transform with orthonormal scaling (SciPy fft.dct(type=2, norm=\"ortho\")).",
    "None; SciPy's other types and scalings stay in SciPy (the manual shows the call).",
    "Type 2 is the DCT of Ahmed et al. (1974) and of image and sound compression; the orthonormal scaling keeps the "
    "sum of squares, so the sizes can be compared with the numbers.", ("ahmed1974",), "P3",
    "Empty values are refused.", "convention")
BASIS["grid.get_numbers_at_pairs"] = _b(
    "Positions count from 0, as everywhere in simplydata and in NumPy's indexing.",
    "keep_rows_by_position then keep_columns_by_position for the rectangle of the rows and columns.",
    "One way of counting in every word, the same as NumPy's.", (), "P5",
    "Whole numbers inside the grid, as many rows as columns.", "convention")
BASIS["grid.get_numbers_from_each_row_at"] = _b(
    "Positions count from 0, as everywhere in simplydata and in NumPy's take_along_axis.",
    "A list (one position for each row) or a grid (several).",
    "One way of counting in every word.", (), "P5", "Whole numbers inside the grid, one row of positions for each "
    "row.", "convention")
BASIS["grid.find_each_patch_that"] = _b(
    "Cells that share a side touch (SciPy ndimage.label's own default); the centre of a patch counts each cell the "
    "same, from 0.",
    "touching=\"corners\" lets a shared corner count too.",
    "Side-touching (4-connectivity) is the default of SciPy label; MATLAB bwlabel and scikit-image label count corners "
    "too, so they can find fewer patches. An unweighted centre is "
    "where the patch lies, whatever its values.", (), "P3", "Empty cells are never in a patch.", "convention")
BASIS["grid.change_size_to"] = _b(
    "Straight lines between neighbouring cells (SciPy ndimage.zoom, order=1).",
    "test_method=\"nearest\" or \"cubic\" (SciPy's own default, order=3).",
    "Linear interpolation stays between the neighbouring values; a cubic spline can overshoot them (for example "
    "below 0 next to a 0), which is easy to miss in a map of concentrations.", (), "P5", "Empty cells are refused.",
    "starting value")
BASIS["grid.rotate"] = _b(
    "The grid keeps its size; straight lines between neighbouring cells (order=1); cells from outside the old grid "
    "are empty (SciPy ndimage.rotate, reshape=False, cval=nan).",
    "test_method=\"nearest\" or \"cubic\".",
    "SciPy fills the outside with 0, which would read as a measured 0; empty says nothing was there.", (), "P4",
    "Empty cells are refused; the sentence says how many became empty.", "starting value")
BASIS["grid.take_matrix_exp"] = _b(
    "SciPy linalg.expm (scaling and squaring with a Pade approximation).",
    "None: R Matrix::expm gives the same answer.",
    "The method of Al-Mohy & Higham (2009) is the standard in SciPy and MATLAB.", ("almohy2009",), "P3",
    "A square grid without empty cells.", "convention")
BASIS["table.find_nearest_rows_to"] = _b(
    "The straight-line (Euclidean) distance in the columns given, nearest first (SciPy spatial.KDTree).",
    "within= for every row up to a distance; how_many= for more rows.",
    "Straight-line distance is what \"nearest\" means on a map in metres; columns in other units should be put on "
    "one scale first. The k-d tree (Bentley 1975) finds the nearest rows without measuring every distance.",
    ("bentley1975",), "P5", "Rows with an empty cell in the columns used are left out, with a note.",
    "convention")
BASIS["table.find_distances_to_rows_of"] = _b(
    "The straight-line (Euclidean) distance (SciPy spatial.distance.cdist, metric=\"euclidean\").",
    'test_method="manhattan", "chebyshev", "bray-curtis", "canberra" or "cosine"; "hausdorff" for the distance '
    "between the two sets of rows as wholes (Huttenlocher et al. 1993).",
    "Straight-line distance is cdist's own default and the meaning of distance on a map.", ("huttenlocher1993",),
    "P3",
    "Rows with an empty cell in the columns used are left out, with a note.", "convention")
BASIS["table.find_fence_around"] = _b(
    "The convex hull from Qhull (SciPy spatial.ConvexHull), its corners in Qhull's order (anticlockwise).",
    "None: R chull() gives the same corners, clockwise.",
    "Quickhull (Barber et al. 1996) is the standard convex-hull algorithm in SciPy, MATLAB and R geometry.",
    ("barber1996",), "P3", "At least 3 points that are not on one line.", "convention")

# ---------------------------------------------------------------- numbers phase, batch 4 (approved by Manish 2026-11-26)
REFERENCES.update({
    "anderson1999": _ref("Anderson et al. 1999", "Anderson E, Bai Z, Bischof C et al. (1999). LAPACK Users' Guide (3rd ed.). Society for Industrial and Applied Mathematics, Philadelphia.", doi="10.1137/1.9780898719604"),
})

BASIS["f.group_by_powers_of"] = _b(
    "The formula is multiplied out first (SymPy expand), then the terms are gathered by the powers of the letter "
    "(collect).",
    "None: formula.turn_into_product() or formula.make_simpler() write it in other ways; formula.undo() takes the "
    "step back.",
    "SymPy collect gathers only the terms it can see, so (a + x)*(b + x) would stay as it is; expanding first gives "
    "the grouping a reader expects from the name, as in textbooks.", ("meurer2017",), "P5",
    "The letter must be a letter of the formula; a sum with letters raised to a whole power above 100 is refused "
    "before it is multiplied out.", "convention")
BASIS["sdata.solve exactly=True with a rule"] = _b(
    "Rules (<, >, <=, >=) are solved over the real numbers (SymPy solveset with domain S.Reals; reduce_inequalities "
    "for several rules in one letter).",
    "None: equations (=) give every solution, complex ones too.",
    "< and > compare real numbers only; SymPy solveset's own default domain is the complex numbers, where a rule has "
    "no meaning.", ("meurer2017",), "P4",
    "One letter only; equations and rules are not mixed; the answer is written as ranges with their ends.",
    "starting value")
BASIS["sdata.find_sum_of_series"] = _b(
    "The letter that counts is a whole number (a SymPy Symbol with integer=True), summed with SymPy summation; with "
    "no closed form, Sum.is_convergent decides whether it settles, and the decimal is bounded: the first terms "
    "added by evalf, the rest between two integrals (the integral test, with the trapezoid and midpoint rules when "
    "the terms bend upwards), and only the digits both bounds round to are printed.",
    "for_letter= says which letter counts; known= fixes the others; between= may end at a letter for the formula "
    "of the partial sum.",
    "A series counts in whole numbers, and SymPy can simplify terms such as (-1)**(2*k) only when it knows that; "
    "the convergence test says plainly when a sum does not settle instead of giving a meaningless decimal.",
    ("meurer2017",), "P4",
    "A finite sum with no closed form and more than 10,000 terms is refused rather than added term by term.",
    "convention")
BASIS["sdata.find_volume_under exactly="] = _b(
    "SymPy integrate over each letter in turn, the inner letter (the last of between=) first, as without "
    "exactly=True.",
    "Without exactly=True: the volume in numbers (SciPy dblquad, tplquad, nquad).",
    "The same order of letters as the numeric word, so the two agree; integrate is SymPy's exact integrator.",
    ("meurer2017",), "P5", "An answer that is infinite, does not converge or cannot be found exactly is refused, "
    "with a sentence.", "convention")
BASIS['sdata.find_path_over_time equations="d2x/dt2 = ..."'] = _b(
    "A second-order equation becomes two first-order ones, with the speed dx/dt as a second changing value, solved "
    "by SciPy solve_ivp (RK45, tolerances 1e-6 as R deSolve).",
    "exactly=True: SymPy dsolve; test_method= as for first-order equations.",
    "Writing an equation of order n as n first-order equations is the standard route of every initial-value solver "
    "(Soetaert et al. 2010 for R deSolve; SciPy solve_ivp takes first-order systems only). RK45 is the method of "
    "Dormand & Prince 1980.",
    ("soetaert2010", "dormand1980"), "P3", "One second-order equation on its own; at_start= needs x and dx/dt.",
    "convention")
BASIS["grid.find_determinant exactly="] = _b(
    "Each number of the grid becomes the simplest fraction whose decimal is exactly that number (SymPy nsimplify, "
    "rational=True: 0.2 is 1/5); a number no short fraction gives back exactly (4 + 1e-15) keeps its exact binary "
    "value instead of being rounded to 15 digits. Then "
    "SymPy Matrix.det works exactly.",
    "Without exactly=True: SciPy linalg.det (LU decomposition, LAPACK).",
    "A decimal such as 0.2 cannot be held exactly by a float; the fraction it was typed as is what the reader "
    "means. Rounding every number to 15 digits first would change a number such as 4 + 1e-15 and could turn a grid "
    "with an inverse into one without, so such a number is kept exactly as stored.", ("meurer2017",), "P5",
    "Grids up to 12 x 12 with a number in every cell.", "starting value")
BASIS["grid.take_inverse exactly="] = _b(
    "The exact inverse from SymPy (the numbers as fractions) is printed as fractions; the grid keeps their "
    "decimals, so the other grid words work on it.",
    "Without exactly=True: SciPy linalg.inv (LAPACK).",
    "A grid holds numbers, so the fractions are shown for reading and the decimals kept for working on.",
    ("meurer2017",), "P5", "A grid whose determinant is exactly 0 is refused; grids up to 12 x 12.", "convention")
BASIS["grid.find_eigenvalues"] = _b(
    "A grid symmetric to within R isSymmetric's tolerance (100 x machine epsilon) uses SciPy linalg.eigvalsh (real "
    "eigenvalues always), biggest first; any other grid linalg.eigvals, biggest size (modulus) first: the order of "
    "R eigen().",
    "exactly=True: SymPy eigenvals, for grids up to 6 x 6.",
    "LAPACK's symmetric eigensolver (Anderson et al. 1999) is faster and more accurate for symmetric grids and never "
    "gives a tiny imaginary part by rounding; biggest first matches R and the order readers expect.",
    ("anderson1999",), "P3", "A square grid with no empty cells.", "convention")
BASIS["grid.find_eigenvalues exactly="] = _b(
    "SymPy Matrix.eigenvals on the numbers as exact fractions, in the order of R eigen() (as without exactly=True), "
    "with how many times each comes; a real eigenvalue has no imaginary part, not a rounding remainder.",
    "Without exactly=True: SciPy linalg.eigvalsh or eigvals.",
    "SymPy gives the eigenvalues as a dict without an order; biggest first is the order of the numeric word and "
    "R eigen().", ("meurer2017",), "P5",
    "Grids up to 6 x 6: the roots of a polynomial of higher degree seldom have an exact formula.", "convention")
BASIS["grid.find_null_space exactly="] = _b(
    "SymPy Matrix.nullspace on the numbers as fractions; each direction is one column of the new grid, as without "
    "exactly=True.",
    "Without exactly=True: SciPy linalg.null_space (columns of length 1 at right angles).",
    "SymPy's directions are its simplest whole numbers and fractions, easy to read; the sentence says they are not "
    "of length 1, so they are not mistaken for SciPy's.", ("meurer2017",), "P5",
    "Grids up to 12 x 12 with a number in every cell.", "convention")
# --------------------------------------------------------------- numbers finishing (P41, approved by Manish 2026-11-25)
# ---------------------------------------------------------------- numbers finishing (P41, approved by Manish 2026-11-25)
REFERENCES.update({
    "lawson1995": _ref("Lawson & Hanson 1995", "Lawson CL, Hanson RJ (1995). Solving Least Squares Problems. Society "
                       "for Industrial and Applied Mathematics, Philadelphia (first published 1974).",
                       doi="10.1137/1.9781611971217"),
})

BASIS["grid.solve_for"] = _b(
    "A square grid: SciPy linalg.solve (the LU decomposition, LAPACK gesv). A grid that is not square: least squares, "
    "SciPy linalg.lstsq (LAPACK gelsd), the shortest answer when the columns depend on each other; the sentence says "
    "which.",
    "with_best_fit=True for least squares on a square grid too; between= for limits; exactly=True for SymPy's exact "
    "answer.",
    "LAPACK's LU solver is what R solve(), MATLAB a \\ b and NumPy use (Anderson et al. 1999); a grid with more rows "
    "than columns usually has no exact answer, and least squares is the standard best fit (Lawson & Hanson 1995), as "
    "MATLAB a \\ b gives for a grid that is not square.", ("anderson1999", "lawson1995"), "P3",
    "A grid with no empty cells; b needs one number per row; a square grid with determinant 0 is refused with "
    "with_best_fit=True named.", "convention")
BASIS["grid.solve_for between="] = _b(
    "between=[0, None]: non-negative least squares, SciPy optimize.nnls (the active-set method of Lawson & Hanson). "
    "Other limits: SciPy optimize.lsq_linear with method=\"bvls\" (bounded-variable least squares).",
    "Without between=: least squares with no limits (linalg.lstsq).",
    "The active-set methods find which limits x touches one at a time and end after a limited number of steps, at the "
    "best answer up to rounding, as R nnls and MATLAB lsqnonneg (Lawson & Hanson 1995).", ("lawson1995",), "P3",
    "Two values, each a number or None, the low one first; one right side only; not with exactly=True.", "convention")
BASIS["grid.solve_for exactly="] = _b(
    "The numbers become the fractions they stand for (SymPy nsimplify, rational=True: 0.2 is 1/5), then SymPy LUsolve "
    "(a square grid) or solve_least_squares (a grid that is not square); x keeps the decimals of the exact answer.",
    "Without exactly=True: SciPy linalg.solve or linalg.lstsq.",
    "The same reading of typed decimals as find_determinant(exactly=True); the fractions are printed for reading and "
    "the decimals kept for working on.", ("meurer2017",), "P5",
    "Grids up to 12 x 12; a square grid with determinant exactly 0, or a grid whose columns depend on each other, is "
    "refused.", "convention")
BASIS["grid.break_down"] = _b(
    "The singular value decomposition (SciPy linalg.svd), in its short (economic) form: U has as many columns as the "
    "grid, as R svd().",
    "test_method=\"qr\", \"lu\", \"cholesky\", \"schur\", \"polar\", \"ldl\", \"hessenberg\" or \"qz\".",
    "Every grid, square or not, has a singular value decomposition, so the word works without a choice; the short "
    "form leaves out columns that multiply only zeros (Anderson et al. 1999).", ("anderson1999",), "P3",
    "A grid with no empty cells.", "convention")
BASIS["grid.break_down test_method="] = _b(
    "Each method is SciPy linalg's own call with its own defaults: lu gives grid = P L U, cholesky the upper triangle "
    "(as R chol() and MATLAB chol), schur the real form; qr is the short (economic) form, as R qr(); ldl's row order "
    "counts from 0, as every position in simplydata and SciPy.",
    "Without test_method=: the singular value decomposition.",
    "SciPy's defaults are LAPACK's (Anderson et al. 1999), which R and MATLAB also call, so the parts agree with "
    "theirs up to the signs of columns where a decomposition leaves them free.", ("anderson1999",), "P3",
    "cholesky and ldl need a symmetric grid; cholesky needs eigenvalues above 0; schur, polar, ldl, hessenberg and qz "
    "need a square grid.", "convention")

# ---- Families for 100 %, batches 19-21 (approved by Manish 2026-11-28, plan sections 2.8 and 2.9): matrices of
# scipy.linalg, grids as pictures (SciPy ndimage, scipy.signal's 2-D names) and points (SciPy spatial). Each choice is
# SciPy's own default or a plain reading of positions from 0; no study fixes them, so they are conventions. R is
# named only where validation/report.md compares the word with R (tests/test_method_basis_claims.py).
_SCIPY_OWN = "SciPy's own default, so the numbers agree with SciPy."
_SCIPY_AND_R = "SciPy's own default, so the numbers agree with SciPy (and with R, compared in the reliability study)."
BASIS["grid.take_matrix_function power="] = _b(
    "A whole power uses NumPy linalg.matrix_power (repeated matrix products); any other power SciPy "
    "linalg.fractional_matrix_power.",
    "take_matrix_function(\"square root\") for the power 0.5 by SciPy sqrtm.",
    "Repeated products are exact for a whole power; a fractional power needs the Schur-Pade method of "
    "fractional_matrix_power. " + _SCIPY_AND_R, (), "P3", "A square grid; an answer with complex numbers is refused.",
    "convention")
BASIS["grid.take_matrix_function function=\"a formula of x\""] = _b(
    "Any formula of x goes to SciPy linalg.funm (the Schur-Parlett method), read safely by simplydata's formula "
    "reader.",
    "The named functions (\"log\", \"square root\", \"cos\" ...) use SciPy's dedicated routines, which are more "
    "accurate.",
    "funm is the general matrix function of SciPy; the dedicated routines are preferred where they exist.", (), "P3",
    "A formula of x; an answer with complex numbers is refused.", "convention")
BASIS["grid.check_if_grid_is within="] = _b(
    "Without within=, the grid must be exactly symmetric (SciPy issymmetric's own default); within= is an absolute "
    "tolerance.",
    "within=1e-12 (or any number) to allow rounding.",
    _SCIPY_OWN, (), "P5", "within= is a number of 0 or more.", "convention")
BASIS["grid.find_angles_to"] = _b(
    "The angles in degrees, biggest first (SciPy subspace_angles' order).",
    "full_turn=\"radians\" keeps SciPy's radians.",
    "Degrees are the everyday unit, as in grid.rotate(by_degrees=).", (), "P5",
    "Both grids need the same number of rows.", "starting value")
BASIS["grid.break_down test_method=\"rq\""] = _b(
    "The short (economic) form of SciPy linalg.rq, as for qr.",
    "test_method=\"qr\" for Q times R.", _SCIPY_OWN, (), "P3", "A grid with no empty cells.", "convention")
BASIS["grid.break_down test_method=\"cs\""] = _b(
    "The four blocks are cut after half the rows and half the columns, unless split_at= says where (SciPy cossin's p "
    "and q).",
    "split_at=[rows, columns].", "SciPy cossin needs p and q; half of each is the even split.", (), "P5",
    "A square grid whose columns have length 1 and are at right angles.", "starting value")
BASIS["grid.break_down test_method=\"real eigen blocks\""] = _b(
    "The eigenvalues and eigenvectors of SciPy linalg.eig, turned into real 2 x 2 blocks by linalg.cdf2rdf.",
    "test_method=\"schur\" for the real Schur form, find_eigenvalues() for the eigenvalues alone.", _SCIPY_OWN, (),
    "P3", "A square grid.", "convention")
BASIS["grid.break_down test_method=\"jordan\""] = _b(
    "The numbers become exact fractions (SymPy nsimplify), then SymPy Matrix.jordan_form, so the Jordan form is exact.",
    "test_method=\"real eigen blocks\" or \"schur\" in decimals.",
    "The Jordan form cannot be worked out reliably in decimals (a small change in the numbers changes its blocks), so "
    "it is exact or not at all.", ("meurer2017",), "P5",
    "Real eigenvalues only; SymPy's one time limit.", "convention")
BASIS["grid.solve_for structure="] = _b(
    "The band is read with SciPy linalg.bandwidth and put in LAPACK's banded storage; a symmetric grid with positive "
    "eigenvalues uses Cholesky on the band (cholesky_banded, cho_solve_banded), any other banded grid solve_banded.",
    "Without structure=: SciPy linalg.solve on the whole grid.",
    "Cholesky is the standard method for a symmetric positive definite band, LU with pivoting (gbsv) otherwise "
    "(Anderson et al. 1999).", ("anderson1999",), "P3", "A square grid; not with between=, with_best_fit= or "
    "exactly=.", "convention")
BASIS["grid.find_eigenvalues structure="] = _b(
    "Biggest first, as R eigen() for a symmetric grid; \"banded\" uses SciPy eigvals_banded, \"tridiagonal\" "
    "eigvalsh_tridiagonal.",
    "Without structure=: linalg.eigvalsh or eigvals on the whole grid.",
    "SciPy gives the smallest first; simplydata turns the order round, as for every symmetric grid, so the numbers "
    "agree with R eigen() in its order too.", (), "P3",
    "A symmetric grid; \"tridiagonal\" needs one diagonal each side at most.", "convention")
BASIS["grid.smooth test_method=\"biggest\""] = _b(
    "A square window of window= cells; at the edges the edge number is repeated (SciPy mode \"reflect\").",
    "ends=\"mirror\" or \"nearest\"; over=\"row\" or \"column\" for one direction.", _SCIPY_OWN, (), "P3",
    "An odd window of at least 3 cells; no empty cells.", "convention")
BASIS["grid.smooth test_method=\"smallest\""] = _b(
    "Along one direction (over=), the 1d filter (SciPy minimum_filter1d), with the edge number repeated.",
    "Without over=: a square window (minimum_filter).", _SCIPY_OWN, (), "P3", "An odd window of at least 3 cells.",
    "convention")
BASIS["grid.smooth test_method=\"rank\""] = _b(
    "rank= counts from 0 in the sorted window, as SciPy's rank does; -1 is the biggest.",
    "test_method=\"percentile\" with percentile= for a share of the window.",
    "Positions count from 0 everywhere in simplydata, as in Python and SciPy.", (), "P5",
    "rank= from 0 to the number of cells in the window minus 1 (or negative, from the end).",
    "starting value")
BASIS["grid.smooth test_method=\"fourier gaussian\""] = _b(
    "The smoothing is done in the frequencies (NumPy fft2, then the real part of ifft2), so the picture wraps round "
    "at its edges.",
    "test_method=\"gaussian\" smooths in the cells, with ends=.", _SCIPY_OWN, (), "P5",
    "Both directions; no ends=.", "convention")
BASIS["grid.smooth test_method=\"spline\""] = _b(
    "A cubic smoothing spline surface with smoothness=5, SciPy signal.spline_filter's own default (lmbda=5.0).",
    "smoothness=0 goes through every number; bigger values smooth more.", _SCIPY_OWN, (), "P3",
    "A grid big enough for SciPy's edge sums to settle (about 30 x 30 at smoothness=5).", "convention")
BASIS["grid.smooth ends=\"zeros\""] = _b(
    "The cells outside the grid count as 0, as SciPy signal.order_filter.",
    "ends=\"reflect\" (the default for test_method=\"rank\") repeats the edge number.", _SCIPY_OWN, (), "P3",
    "test_method=\"rank\" over both directions.", "convention")
BASIS["grid.find_edges along="] = _b(
    "Without along=, the slope size in both directions (SciPy generic_gradient_magnitude); along= gives the signed "
    "change in one direction.",
    "along=\"rows\" or \"columns\".", _SCIPY_OWN, (), "P5", "test_method=\"sobel\" or \"prewitt\".", "convention")
BASIS["grid.change_patch_shapes"] = _b(
    "The neighbours touch by their sides (SciPy generate_binary_structure(2, 1), the default of binary_dilation), "
    "by= cells are by= steps (iterations=), and at the edges the edge cells are repeated (the grid padded 2 x by "
    "cells with NumPy pad \"symmetric\", SciPy's mode \"reflect\"), as for the grey picture, so closing never "
    "removes a cell.",
    "touching=\"corners\" lets a shared corner count too.",
    "The neighbours are SciPy's default; the edges are simplydata's choice. SciPy counts the cells outside the grid as "
    "0 (border_value=0), so closing or shrinking would remove cells at the edge that nothing in the data tells to "
    "remove.", (), "P5",
    "Patches from a condition, a yes or no grid or a grid of 0 and 1; any other grid changes as a grey picture.",
    "starting value")
BASIS["grid.change_patch_shapes is_above="] = _b(
    "The patches are the cells that meet the condition; the grid becomes yes or no.",
    "No condition: a yes or no grid uses its yes cells, a grid of other numbers changes as a grey picture.",
    "The same conditions as find_each_patch_that.", (), "P5", "One condition at a time.", "starting value")
BASIS["grid.change_patch_shapes how=\"grow\" on numbers"] = _b(
    "Without a condition, a grid of numbers changes as a grey picture: the neighbours touch by their sides, grown to "
    "by= cells by SciPy iterate_structure, as the footprint of grey_dilation and the others.",
    "A condition (is_above= ...) works on patches instead.",
    "SciPy's grey_dilation has no default neighbours; simplydata takes those of its binary_dilation, so a picture and "
    "a patch change alike.", (), "P5", "No empty cells.", "starting value")
BASIS["grid.find_each_patch_that show="] = _b(
    "Positions count from 0; the standard deviation and variance have n in the bottom (SciPy ndimage, as NumPy).",
    "table.find_summary_of on the cells of one patch for the sample standard deviation.", _SCIPY_OWN, (), "P5",
    "show= values from the list; bins= with \"counts in bins\" only.", "convention")
BASIS["grid.find_distance_to_nearest"] = _b(
    "The straight-line (Euclidean) distance, exact (SciPy distance_transform_edt), from every cell that does not meet "
    "the condition to the nearest one that does.",
    "test_method=\"city block\", \"chessboard\" or \"brute force\"; cell_size= for cells that are not squares of size "
    "1.", _SCIPY_OWN, (), "P3", "At least one cell meets the condition.", "convention")
BASIS["grid.split_touching_patches"] = _b(
    "Each starting point (positions from 0) gets its own patch number, in the order given; the neighbours touch by their sides.",
    "touching=\"corners\".", "SciPy watershed_ift with the markers in the order given.", (), "P5",
    "Whole numbers from 0 to 65535 (grey levels).", "starting value")
BASIS["grid.move_and_stretch_by"] = _b(
    "Straight lines between neighbouring cells (order 1), and cells from outside the old grid are empty.",
    "test_method=\"nearest\" or \"cubic\", as change_size_to.",
    "Straight lines never overshoot the numbers; empty cells say plainly where the old grid ended (as grid.rotate).",
    (), "P5", "matrix= is a 2 x 2 grid; no empty cells.", "starting value")
BASIS["grid.move_and_stretch_by formulas="] = _b(
    "The formulas' row and column count from 0, as every position in simplydata and SciPy.",
    "matrix= and shift= for straight-line moves.", "Positions count from 0 everywhere in simplydata, as in Python.", (), "P5",
    "Formulas of row and column only.", "starting value")
BASIS["grid.move_and_stretch_by test_method=\"fourier\""] = _b(
    "shift= says where each new cell takes its number from, as for matrix= (SciPy affine_transform's offset), so "
    "SciPy fourier_shift is given minus shift=.",
    "test_method=\"linear\" without wrapping round.", "One meaning of shift= for every test_method=.", (), "P5",
    "shift= alone.", "starting value")
BASIS["table.find_triangles_between_points"] = _b(
    "The Delaunay triangles of SciPy spatial.Delaunay (Qhull); the corners are the table's rows, counted from 0.",
    "containing= gives the triangle that holds each of some points.",
    _SCIPY_OWN + " Delaunay triangles and Voronoi regions are the standard geometry of points (Okabe et al. 2000).",
    ("okabe2000",), "P3",
    "At least 3 points not on one straight line; rows with an empty cell are left out.", "convention")
BASIS["table.find_triangles_between_points containing="] = _b(
    "The triangle numbers count from 0, as SciPy's find_simplex; a point outside every triangle is empty.",
    "Without containing=: every triangle.", "Positions count from 0 everywhere in simplydata, as in Python.", (), "P5",
    "As many numbers for x as for y.", "starting value")
BASIS["table.find_regions_around_points"] = _b(
    "A region that reaches out without end is open and has no area; a closed region is convex, so SciPy ConvexHull "
    "gives its area.",
    "longitude= and latitude= for regions on the earth.",
    _SCIPY_OWN + " Delaunay triangles and Voronoi regions are the standard geometry of points (Okabe et al. 2000).",
    ("okabe2000",), "P3",
    "At least 3 points, no two at the same place.", "convention")
BASIS["table.find_regions_around_points longitude="] = _b(
    "Areas in square kilometres on a sphere of the earth's mean radius, 6371.0088 km (SciPy SphericalVoronoi's areas "
    "times the radius squared).",
    "x= and y= in metres for a small area.", "The mean radius is that of the Geodetic Reference System 1980 of the IUGG (Moritz 2000).", ("moritz2000",), "P5",
    "At least 4 points spread over the earth.", "convention")
BASIS["table.find_distances_between_rows measure=\"minkowski\""] = _b(
    "power= is the p of the Minkowski distance (SciPy distance.cdist): 1 is Manhattan, 2 straight-line.",
    "measure=\"euclidean\" or \"manhattan\".", _SCIPY_AND_R, (), "P3", "power= of 1 or more.", "convention")
# batch 32 (S2, approved by Manish 2026-11-28): the measures on present / absent read a value above 0 as present
for _measure, _name in (("dice", "Dice"), ("rogers-tanimoto", "Rogers-Tanimoto"), ("russell-rao", "Russell-Rao"),
                        ("sokal-sneath", "Sokal-Sneath"), ("yule", "Yule")):
    BASIS[f'table.find_distances_between_rows measure="{_measure}"'] = _b(
        f"{_name} distances on present / absent: a value above 0 is present (SciPy pdist on the yes or no values), "
        "as measure=\"jaccard\" (R vegan::vegdist(binary = TRUE)).",
        "measure=\"jaccard\", the other present / absent measures, or \"bray-curtis\" to use the amounts.",
        "These measures are defined for present / absent data; a count above 0 is the usual reading of presence in "
        "ecology, and the same rule as measure=\"jaccard\" keeps the measures comparable.", (), "P3",
        "No values below 0; a pair that the measure cannot compare (rows with nothing present) is refused.",
        "convention")
del _measure, _name
BASIS["grid.convolve_with"] = _b(
    "Cells outside the grid count as 0 (SciPy convolve2d's boundary \"fill\"), and keep=\"all\" keeps every overlap, "
    "as numbers.convolve_with.",
    "keep=\"same\" or \"overlap\"; flip=False for a correlation.", _SCIPY_OWN, (), "P3",
    "A kernel of numbers; no empty cells.", "convention")
BASIS["grid.convolve_with row_weights="] = _b(
    "At the edges the edge numbers are repeated (as SciPy mode \"reflect\") and the grid keeps its size, as SciPy "
    "sepfir2d.",
    "A kernel grid with convolve2d (cells outside count as 0).", _SCIPY_OWN, (), "P3",
    "Two lists of an odd number of weights.", "convention")

# ---------------------------------------------------------------- families for 100 %: bases of the batch A choices
# Table words (data handling, not statistical methods): each choice follows pandas or Polars, or says plainly where
# the two differ and which one simplydata follows on both engines; we know of no study of them, so they are
# conventions.
BASIS["table.get_different_values_in"] = _b(
    "The different values in the order they first turn up in the table, empty cells left out with a note (pandas "
    "Series.unique(), Polars unique(maintain_order=True)); a column of numbers gives sdata.number_list, any other a "
    "plain list.",
    "sort_by() first for another order; count_different_values_in() for how many there are.",
    "Data handling: the order of first appearance is pandas unique()'s order and gives the same list every time; "
    "empty cells are left out, as count_different_values_in leaves them out (pandas unique() would keep one).", (),
    "P3", "One column name; capital letters matter (\"Apple\" and \"apple\" are two values).", "convention")
BASIS["table.check_if_all_values_in"] = _b(
    "Empty cells are left out, with a note, as pandas all() and Polars all() leave them out; a column with no values "
    "gives True (as pandas all() of an empty column), and the sentence says so.",
    "check_if_any_value_in(); a list of columns checks them all (Polars all_horizontal); for_each_group_in= gives the "
    "answer for each group (pandas groupby().all()).",
    "Data handling: an empty cell is not known to meet or fail a condition, so it is left out, as both packages do; "
    "the sentence says how many values fail and the first row that does.", (), "P3",
    "One condition at a time; a column without True and False needs a condition.", "convention")
BASIS["table.check_if_any_value_in"] = _b(
    "Empty cells are left out, with a note, as pandas any() and Polars any() leave them out.",
    "check_if_all_values_in(); a list of columns (Polars any_horizontal); for_each_group_in= for each group (pandas "
    "groupby().any()).",
    "Data handling: as check_if_all_values_in(); the sentence says how many values meet the condition and the first "
    "row that does.", (), "P3",
    "One condition at a time; a column without True and False needs a condition.", "convention")
BASIS["table.check_if_sorted_by"] = _b(
    "Smallest first, values that tie may follow each other (pandas is_monotonic_increasing, Polars is_sorted()); "
    "empty cells are left out, with a note.",
    "biggest_first=True checks the other direction (is_monotonic_decreasing, is_sorted(descending=True)).",
    "Data handling: pandas says False for a column with an empty cell, which would hide whether the filled values are "
    "in order; leaving empty cells out and saying so answers the question asked. The first row out of order is "
    "named.", (), "P3", "biggest_first= is True or False; groups in their own order are read in that order.",
    "convention")
BASIS["table.add_run_number_column"] = _b(
    "The number goes up by one each time the value changes, counted from 0 within each group (Polars rle_id()"
    "); empty cells next to each other are one run, as Polars counts them; the runs follow sorted_by=, but the rows "
    "keep their place in the table.",
    "Without for_each_group_in= the whole table is one run of numbers; count_rows(for_each_group_in=[group, name]) "
    "then gives the length of each run (Polars rle()).",
    "Data handling: counting from 0 matches every position in simplydata and Python; the runs are Polars "
    "rle_id()'s and pandas (s != s.shift()).cumsum() - 1.", (), "P3", "", "convention")
BASIS["table.turn_into_title_case"] = _b(
    "Each word starts with a capital and its other letters become small; a new word starts after anything that is "
    "not a letter (\"o'neil\" becomes \"O'Neil\"), pandas str.title() on both engines.",
    "There is no other title-case rule here; turn_into_lowercase() and turn_into_uppercase() for the other cases.",
    "Data handling: pandas str.title() and Polars str.to_titlecase() agree except for ligatures and letter pairs, so "
    "one rule on both engines gives the same text.", (), "P3", "A column of text.", "convention")
BASIS['table.find_summary_of show="product"'] = _b(
    "The values multiplied together in decimals (NumPy prod), so a product of whole numbers never wraps round, as "
    "pandas prod() of int64 would; empty cells left out, as pandas prod() and Polars product() skip them.",
    "show=[\"geometric mean\"] or [\"entropy\"], often what is wanted when the product gets big.",
    "Data handling: the same product as pandas and Polars, without the silent wrap-round of whole-number "
    "arithmetic.", (), "P3", "A column of numbers.", "convention")
BASIS['table.find_summary_of show="entropy"'] = _b(
    "The Shannon entropy of the values shared out to 1 (each value over the total), natural log (SciPy entropy, "
    "Polars entropy(base=e, normalize=True)).",
    "There is no other base here; divide by log(2) in add_column for bits.",
    "Shannon's entropy (Shannon 1948) with the natural log is what SciPy and Polars give by default, so the numbers "
    "agree with them.", ("shannon1948",), "P3",
    "Negative values, or values that add up to 0, give an empty cell with a note.", "convention")
BASIS['table.find_summary_of show="joined text"'] = _b(
    "The texts of each group in the order of the rows, empty cells left out, \"; \" between them (Polars str.join on "
    "both engines, as pandas groupby().agg(\"; \".join)).",
    "separator= for another mark; split_into_rows() makes one row for each piece again.",
    "Data handling: \"; \" seldom turns up inside a text, so the pieces can be split again; it is simplydata's own "
    "starting value, changed with separator=.", (), "P5",
    "show=[\"joined text\"] goes on its own; separator= is text and goes only with it.", "starting value")
BASIS["table.find_summary_of show={column: measures}"] = _b(
    "One row for each group, the columns named after the column then the measure (\"marks average\"), as pandas "
    "named aggregation and Polars group_by().agg().",
    "show= a list of measures for the same measures on every column.",
    "Data handling: different measures for different columns in one table, with names that say both.", (), "P3",
    "Leave out the column (the dict names the columns); every key is a column name.", "convention")
BASIS["table.add_previous_value_column rows_ahead="] = _b(
    "The value from the row after (a lead: pandas and Polars shift(-1), R dplyr lead()); the last row of each group "
    "has no row after it and stays empty.",
    "rows_back= (the default, 1) for the value before.",
    "Data handling: the same shift as pandas, Polars and R, within each group and in the order of sorted_by=.", (),
    "P3", "rows_back= and rows_ahead= are not given together; a whole number of rows.", "convention")
BASIS["table.round_numbers_in significant_figures="] = _b(
    "Each number as it is written, a half to the even digit (5.25 becomes 5.2 at 2 figures), as everywhere in "
    "simplydata; that is R signif() in nearly every case (R works on the stored number, so 0.639075 at 5 figures is "
    "0.63907 there).",
    "with_decimals= for decimal places; Polars round_sig_figs would take a half away from 0 (5.3).",
    "Rounding halves to even stops a run of halves from always pushing totals up, as R and NumPy round; the number "
    "as written is what the reader sees.", (), "P3", "A whole number of 1 or more; columns of numbers; not with "
    "decimal places.", "convention")
BASIS["table.keep_rows_where time_of_day_between="] = _b(
    "Both clock times included, on any day; a start after the end goes past midnight, as pandas between_time (Polars "
    "dt.time().is_between()); a part of a second counts.",
    "[\"08:00\", \"08:00\"] keeps one clock time (pandas at_time); is_after= and is_before= for whole dates.",
    "Data handling: the same rows as pandas between_time, whose default includes both ends.", (), "P3",
    "A column of dates with times, or times; two clock times such as \"08:00\" or \"08:00:30\"; on its own.",
    "convention")
BASIS["table.add_column_with_part_of_text every_match="] = _b(
    "Every piece that fits the pattern, joined with \";\" (pandas str.findall, Polars str.extract_all); a text with "
    "none gives an empty cell, and the sentence says how many.",
    "separator= for another mark; without every_match= only the first piece.",
    "Data handling: one cell per row keeps the table's shape; split_into_rows() then gives one row for each piece. "
    "\";\" is simplydata's own starting value.", (), "P5",
    "Goes with matches_pattern=; no capturing brackets ( ) in the pattern.", "starting value")
BASIS["table.add_column_with_part_of_text position_of="] = _b(
    "Where the piece starts, counted from 0 as Python's str.find, and an empty cell where it is not found (pandas "
    "str.find gives -1 there); characters are counted on both engines (Polars str.find counts bytes).",
    "There is no other way to count here; capital letters matter.",
    "Data handling: counting from 0 matches every position in simplydata and Python, and an empty cell cannot be "
    "mistaken for a position (-1 would be read as the last).", (), "P5", "A piece of text in quotes, not empty.", "convention")
BASIS['table.add_column_with_part_of_date part="is month start"'] = _b(
    "True on the first day of a month, worked out by Polars on both engines; an empty date gives an empty cell "
    "(pandas dt.is_month_start gives False).",
    "part=\"is quarter start\", \"is quarter end\", \"is year start\", \"is year end\", \"is month end\", and "
    "\"month end\" for the date of the month's last day (Polars dt.month_end()).",
    "Data handling: an empty date is not known to be a month start, so it stays empty, as every other date part "
    "does.", (), "P3", "A column of dates.", "convention")
BASIS['table.add_column_with_part_of_date part="is working day"'] = _b(
    "Monday to Friday (NumPy is_busday, Polars dt.is_business_day()); no public holidays are left out.",
    "There is no holiday calendar here: remove the holidays with keep_rows_where() afterwards.",
    "Public holidays differ from country to country; the weekmask of NumPy and Polars without holidays is their own "
    "default.", (), "P3", "A column of dates.", "convention")
BASIS['table.add_column_with_part_of_date part="unix time"'] = _b(
    "Whole seconds since 1 January 1970 on the UTC clock (Polars dt.epoch(\"s\")).",
    "turn_into_dates(from_unix_seconds=True) turns such seconds back into dates.",
    "Unix time is counted in seconds from 1970 in UTC, as computers keep it.", (), "P3", "A column of dates.",
    "convention")
BASIS["table.turn_into_dates from_unix_seconds="] = _b(
    "Dates and times on the UTC clock, to the microsecond (Polars from_epoch on both engines; pandas "
    "to_datetime(unit=\"s\") gives the same times).",
    "Without from_unix_seconds=: dates read from text (order=, written_like=).",
    "Unix time counts seconds from 1 January 1970 in UTC, so the times are on that clock.", (), "P3",
    "A column of numbers; on its own, without order= or written_like=.", "convention")
BASIS["table.add_column floor() ceil() log10() log1p() sign() cbrt()"] = _b(
    "Worked out with NumPy (floor, ceil, log10, log1p, sign, cbrt) on both engines; an answer that is not a number "
    "(the log of a negative number) gives an empty cell.",
    "There is no other way here; round() for rounding to the nearest number.",
    "Data handling: NumPy's functions are the reference ones, so the numbers agree with NumPy and Polars.", (), "P3",
    "Columns of numbers.", "convention")
BASIS["table.add_column add_working_days() count_working_days()"] = _b(
    "add_working_days: a date on a weekend first moves to the Monday (roll=\"forward\"), then Monday to Friday are "
    "counted, no holidays (Polars dt.add_business_days, NumPy busday_offset); count_working_days counts them from "
    "the start up to the end, the end not counted (Polars business_day_count, NumPy busday_count).",
    "skipping_dates=[\"2026-12-25\"] inside either function leaves out holidays too (NumPy busdaycalendar, Polars "
    "holidays=).",
    "The forward roll and the end left out are what NumPy and Polars do, so the dates agree with them.", (), "P3",
    "Columns of dates; a whole number of days or a column of them.", "convention")
BASIS['sdata.make_run_of_dates every="working day"'] = _b(
    "Monday to Friday (pandas bdate_range); a first date on a weekend starts on the Monday after; no public holidays "
    "are left out unless skipping_dates= names them.",
    "how_many= gives that many working days instead of to=; every=\"day\" for every day; skipping_dates= leaves "
    "out holidays too (NumPy busdaycalendar(holidays=)).",
    "Public holidays differ from country to country; pandas bdate_range without holidays is the package default.",
    (), "P3", "Either to= or how_many=; at least one working day between the dates.", "convention")
BASIS["table.add_rolling_column with_column="] = _b(
    "from_column= and with_column= are the same as from_column=[two columns]; the first rows of each group are empty "
    "until the window is full (pandas rolling().corr(), Polars rolling_corr).",
    "show=\"covariance\" works the same way (pandas rolling().cov(), Polars rolling_cov).",
    "Data handling: a window that is not full gives no value, as pandas rolling() does by default.", (), "P3",
    "Goes with show=\"correlation\" or \"covariance\"; one column name each, both of numbers.", "convention")
BASIS["table.join_with where="] = _b(
    "Every pair of rows that meets the condition (Polars join_where); the rows keep this table's order, each "
    "followed by its partners, on both engines; a row without a partner is left out.",
    "using= for joins on equal columns; match= for the nearest date; then keep_rows_where() for other conditions.",
    "Data handling: Polars join_where gives no order of its own, so simplydata makes every pair (a cross join) and "
    "keeps the ones that meet the condition, which keeps the table's order and gives the same rows on both "
    "engines.", (), "P5",
    "No using=, keep=, match=, within=, check_that= or with_match_column=.",
    "convention")
BASIS["draw_lines in_row_order="] = _b(
    "Every row, joined in the order of the rows: no average, no sorting by x (seaborn so.Path, lineplot(sort=False, "
    "estimator=None)).",
    "Without in_row_order=: the average at each x, joined from the smallest x.",
    "Showing results: a path such as a ship's track must follow the rows; an average or a sort would change it.",
    (), "P3", "Takes no show=, error= or joined_by=.", "convention")
BASIS["draw_dots move_layer_by="] = _b(
    "The dots move the number given along x (seaborn so.Shift); on a group axis each group is 1 wide.",
    "draw_lines, draw_all_dots and draw_dashes take move_layer_by= too.",
    "Showing results: x units, as seaborn so.Shift, so a second layer sits beside the first.", (), "P3",
    "A number.", "convention")
BASIS["draw_dashes"] = _b(
    "Each dash is 0.8 wide (width=), centred on its group, as seaborn so.Dash(width=0.8).",
    "width= from above 0 to 1; move_layer_by= to move the dashes along x.",
    "Showing results: seaborn's own width leaves a gap between neighbouring groups.", (), "P3",
    "x= and y=, y of numbers; width= above 0 and at most 1.", "convention")

# ---------------------------------------------------------------- families for 100 %: bases of the batch 3-9 choices
# (group B: the scipy.stats summaries, tests and distributions, scipy.special). Each new reference was looked up in
# Crossref (authors, year, title, journal, volume:pages from there) or opened at its URL.
REFERENCES.update({
    "hosking1990": _ref("Hosking 1990", "Hosking JRM (1990). L-Moments: Analysis and Estimation of Distributions "
                        "Using Linear Combinations of Order Statistics. Journal of the Royal Statistical Society "
                        "Series B: Statistical Methodology 52:105-124.", doi="10.1111/j.2517-6161.1990.tb01775.x"),
    "newey1987": _ref("Newey & Powell 1987", "Newey WK, Powell JL (1987). Asymmetric Least Squares Estimation and "
                      "Testing. Econometrica 55(4):819-847.", doi="10.2307/1911031"),
    "vasicek1976": _ref("Vasicek 1976", "Vasicek O (1976). A Test for Normality Based on Sample Entropy. Journal of "
                        "the Royal Statistical Society Series B: Statistical Methodology 38:54-59.",
                        doi="10.1111/j.2517-6161.1976.tb01566.x"),
    "ebrahimi1994": _ref("Ebrahimi et al. 1994", "Ebrahimi N, Pflughoeft K, Soofi ES (1994). Two measures of sample "
                         "entropy. Statistics & Probability Letters 20:225-234.", doi="10.1016/0167-7152(94)90046-9"),
    "baumgartner1998": _ref("Baumgartner et al. 1998", "Baumgartner W, Weiß P, Schindler H (1998). A Nonparametric "
                            "Test for the General Two-Sample Problem. Biometrics 54(3):1129-1135.", doi="10.2307/2533862"),
    "anderson1962": _ref("Anderson 1962", "Anderson TW (1962). On the Distribution of the Two-Sample Cramer-von Mises "
                         "Criterion. The Annals of Mathematical Statistics 33(3):1148-1159.",
                         doi="10.1214/aoms/1177704477"),
    "epps1986": _ref("Epps & Singleton 1986", "Epps TW, Singleton KJ (1986). An omnibus test for the two-sample "
                     "problem using the empirical characteristic function. Journal of Statistical Computation and "
                     "Simulation 26(3-4):177-203.", doi="10.1080/00949658608810963"),
    "dagostino1970": _ref("D'Agostino 1970", "D'Agostino RB (1970). Transformation to normality of the null "
                          "distribution of g1. Biometrika 57:679-681.", doi="10.1093/biomet/57.3.679"),
    "anscombe1983": _ref("Anscombe & Glynn 1983", "Anscombe FJ, Glynn WJ (1983). Distribution of the kurtosis "
                         "statistic b2 for normal samples. Biometrika 70:227-234.", doi="10.1093/biomet/70.1.227"),
    "cressie1984": _ref("Cressie & Read 1984", "Cressie N, Read TRC (1984). Multinomial Goodness-Of-Fit Tests. Journal "
                        "of the Royal Statistical Society Series B: Statistical Methodology 46:440-464.",
                        doi="10.1111/j.2517-6161.1984.tb01318.x"),
    "obrien1981": _ref("O'Brien 1981", "O'Brien RG (1981). A simple test for variance effects in experimental "
                       "designs. Psychological Bulletin 89(3):570-574.", doi="10.1037/0033-2909.89.3.570"),
    "chatterjee2021": _ref("Chatterjee 2021", "Chatterjee S (2021). A New Coefficient of Correlation. Journal of the "
                           "American Statistical Association 116:2009-2022.", doi="10.1080/01621459.2020.1758115"),
    "vigna2015": _ref("Vigna 2015", "Vigna S (2015). A Weighted Correlation Index for Rankings with Ties. Proceedings "
                      "of the 24th International Conference on World Wide Web 1166-1176.",
                      doi="10.1145/2736277.2741088"),
    "vogelstein2019": _ref("Vogelstein et al. 2019", "Vogelstein JT, Bridgeford EW, Wang Q et al. (2019). Discovering "
                           "and deciphering relationships across disparate data modalities. eLife 8:e41690.",
                           doi="10.7554/eLife.41690"),
    "krishnamoorthy2004": _ref("Krishnamoorthy & Thomson 2004", "Krishnamoorthy K, Thomson J (2004). A more powerful "
                               "test for comparing two Poisson means. Journal of Statistical Planning and Inference "
                               "119(1):23-35.", doi="10.1016/S0378-3758(02)00408-1"),
    "oliphant2006": _ref("Oliphant 2006", "Oliphant TE (2006). A Bayesian perspective on estimating mean, variance, "
                         "and standard-deviation from data. Brigham Young University, Faculty Publications 278.",
                         url="https://scholarsarchive.byu.edu/facpub/278"),
    "yeo2000": _ref("Yeo & Johnson 2000", "Yeo IK, Johnson RA (2000). A new family of power transformations to "
                    "improve normality or symmetry. Biometrika 87:954-959.", doi="10.1093/biomet/87.4.954"),
    "szekely2013": _ref("Székely & Rizzo 2013", "Székely GJ, Rizzo ML (2013). Energy statistics: A class of "
                        "statistics based on distances. Journal of Statistical Planning and Inference 143:1249-1272.",
                        doi="10.1016/j.jspi.2013.03.018"),
    "saltelli2010": _ref("Saltelli et al. 2010", "Saltelli A, Annoni P, Azzini I et al. (2010). Variance based "
                         "sensitivity analysis of model output. Design and estimator for the total sensitivity index. "
                         "Computer Physics Communications 181:259-270.", doi="10.1016/j.cpc.2009.09.018"),
})

_SCIPY_STATS_OWN = ("SciPy's own default (scipy.stats), so the numbers agree with SciPy's.")

# ---- find_summary_of: the scipy.stats summaries
BASIS['table.find_summary_of show="geometric standard deviation"'] = _b(
    "exp of the standard deviation of the logs, dividing by n - 1 (SciPy gstd, its default ddof=1), as R "
    "exp(sd(log(x))).",
    "show=[\"geometric mean\"] for the middle; there is no option for n in the bottom.",
    "n - 1 is the sample standard deviation used everywhere in simplydata (the GUM's experimental standard "
    "deviation, R sd()); it is also SciPy's default here, so SciPy and R agree. Limpert et al. 2001 give the "
    "geometric mean together with this multiplicative standard deviation.", ("gum2008", "limpert2001"), "P3",
    "Numbers above 0 and at least 2 values; otherwise the cell is left empty, with the reason.", "convention")
BASIS['table.find_summary_of show="cumulant k"'] = _b(
    "The k-statistic: the unbiased estimate of the k-th cumulant (SciPy kstat); \"cumulant variance k\" gives the "
    "unbiased estimate of its variance (SciPy kstatvar).",
    "show=[\"central moment k\"] for the plain moment, divided by n.",
    "The k-statistics are the usual unbiased estimates of cumulants, and SciPy's kstat and kstatvar give them. "
    + _SCIPY_STATS_OWN, (), "P3",
    "k from 1 to 4 (1 or 2 for the variance), as SciPy allows; at least k values (2 for the variance), otherwise the "
    "cell is left empty, with the reason.", "convention")
BASIS['table.find_summary_of show="l-moment k"'] = _b(
    "The sample L-moment lambda_k itself (SciPy lmoment(standardize=False)); \"l-skewness\" and \"l-kurtosis\" are "
    "the ratios tau_3 = lambda_3 / lambda_2 and tau_4 = lambda_4 / lambda_2 (SciPy's standardized default).",
    "show=[\"l-skewness\"] or [\"l-kurtosis\"] for the ratios.",
    "These are Hosking's L-moments and L-moment ratios, which R lmom::samlmu also gives; Hosking 1990 reports "
    "lambda_1 and lambda_2 as they are and the higher ones as ratios, which is how simplydata names them.",
    ("hosking1990",), "P3",
    "At least k values; the ratios need at least 3 (or 4) values that differ, otherwise the cell is left empty.",
    "convention")
BASIS['table.find_summary_of show="central moment k"'] = _b(
    "The average of (value - average)^k, divided by n (SciPy moment, its default center=None: around the average).",
    "show=[\"cumulant k\"] for the unbiased k-statistic; show=[\"variance\"] for the variance with n - 1.",
    "Dividing by n is the definition of the sample central moment, as SciPy moment and R moments::moment(central = "
    "TRUE) give it. " + _SCIPY_STATS_OWN, (), "P3", "", "convention")
BASIS['table.find_summary_of show="expectile p"'] = _b(
    "The expectile is written in percent, as \"percentile 90\" is: \"expectile 90\" is SciPy expectile(alpha=0.9); "
    "\"expectile 50\" is the average.",
    "None: the percent is part of the name; show=[\"percentile p\"] for the quantile.",
    "Expectiles are Newey & Powell's asymmetric least-squares counterpart of quantiles; writing them in percent, as "
    "percentiles are, keeps one way of writing for both.", ("newey1987",), "P5",
    "The percent must be above 0 and below 100, otherwise it is refused with an example.", "starting value")
BASIS['table.find_summary_of show="average between a and b"'] = _b(
    "Only the values from a to b, both limits included (SciPy tmean's default inclusive=(True, True)); \"standard "
    "deviation between\", \"variance between\" and \"standard error between\" the same, with n - 1 (tstd, tvar, "
    "tsem, ddof=1).",
    "show=[\"trimmed average\"] cuts a share from each end instead of fixed limits; limits that leave a value out are "
    "not offered.",
    "Both limits included is SciPy's default; n - 1 is the sample spread used everywhere in simplydata. "
    + _SCIPY_STATS_OWN, (), "P3",
    "At least 1 value between the limits (2 for the spreads), otherwise the cell is left empty, with the reason.",
    "convention")
BASIS['table.find_summary_of show="smallest from a"'] = _b(
    "The smallest value at or above a: the limit is included (SciPy tmin(lowerlimit=a), its default inclusive=True); "
    "\"biggest up to b\" is SciPy tmax(upperlimit=b), also inclusive.",
    "show=[\"smallest\"] or [\"biggest\"] for no limit.", _SCIPY_STATS_OWN, (), "P3",
    "No value at or above (or at or below) the limit leaves the cell empty, with the reason.", "convention")
BASIS['table.find_summary_of show="circular average"'] = _b(
    "The unit of the angles is part of the name: \"in degrees\" (a full turn from 0 to 360), \"in radians\" (0 to 2 "
    "pi) or \"in hours\" (0 to 24), given to SciPy circmean as high= with low=0; circular standard deviation and "
    "circular variance (circstd, circvar) the same.",
    "find_average_direction_of(full_turn=) for the direction with its length and test.",
    "The circular average is the direction of the average unit vector (Fisher 1993; Mardia & Jupp 1999), as SciPy "
    "circmean works it out; the unit is asked for rather than assumed, because degrees read as radians give a "
    "wrong answer without any warning.", ("fisher1993", "mardia1999"), "P4",
    "Without a unit the measure is refused, naming the three units (as find_average_direction_of needs "
    "full_turn=).", "convention")
BASIS['table.find_summary_of show="differential entropy"'] = _b(
    "In nats, by SciPy differential_entropy's method=\"auto\": the van Es estimator for 10 values or fewer, "
    "Ebrahimi's from 11 to 1000 values and Vasicek's above 1000, with SciPy's window length.",
    "None: the method follows SciPy's rule; show=[\"entropy\"] is the entropy of the values as counts.",
    "Ebrahimi, Pflughoeft & Soofi 1994 found their estimator less biased than Vasicek's spacing estimator (Vasicek "
    "1976), which SciPy keeps for large samples, where the two agree. " + _SCIPY_STATS_OWN,
    ("vasicek1976", "ebrahimi1994"), "P3",
    "At least 2 values that differ; when SciPy's window is too small for the values the cell is left empty, with "
    "the reason.", "convention")
BASIS['table.find_summary_of show="percentile rank v"'] = _b(
    "The inverse of \"percentile p\": the percent p whose percentile (R type 7, linear interpolation) is v (SciPy "
    "estimated_cdf, times 100).",
    "show=[\"percent at or below v\"] for the plain share of values at or below v.",
    "Type 7 is the percentile simplydata, R, NumPy and pandas use by default (Hyndman & Fan 1996), so the percentile "
    "rank of the percentile 90 is 90.", ("hyndman1996",), "P3", "", "convention")
BASIS['table.find_summary_of show="percent at or below v"'] = _b(
    "The values at or below v count (SciPy percentileofscore(kind=\"weak\")), so it is the plain share in percent, "
    "as R ecdf(x)(v) * 100.",
    "show=[\"percentile rank v\"] for the interpolated inverse of the percentile.",
    "\"Weak\" is the empirical distribution function, the usual meaning of \"at or below\"; SciPy's default "
    "kind=\"rank\" averages ties and would not match the words.", (), "P5", "", "convention")
BASIS['table.find_summary_of show="sigma-clipped average"'] = _b(
    "Values more than 4 standard deviations from the average are cut, again and again until none is (SciPy "
    "sigmaclip's default low=4, high=4), then the average of the rest.",
    "\"sigma-clipped average 3\" (or any number above 0) cuts at that many standard deviations.",
    _SCIPY_STATS_OWN, (), "P3", "The number of standard deviations must be above 0.", "convention")
BASIS["table.find_summary_of in_bins_of="] = _b(
    "Bins of the width given, from the multiple of the width at or below the smallest value to the first at or above "
    "the biggest; a bin holds its lower edge, the last one its upper edge too (as SciPy binned_statistic). Bins with "
    "no values are left out, where SciPy gives an empty number (NaN).",
    "A list of edges (in_bins_of={\"hours\": [0, 2, 5, 10]}) for bins of your own; two columns or more make bins of "
    "each (binned_statistic_2d, binned_statistic_dd).",
    "Edges on multiples of the width are easy to read (0-2, 2-4 rather than 0.7-2.7); the edge rule is SciPy's, so "
    "the counts agree with binned_statistic.", (), "P5",
    "A width above 0 or at least 2 edges, each bigger than the one before; more than 100 000 bins are refused; not "
    "with every= or separator=; a column cannot be in both in_bins_of= and for_each_group_in=.", "starting value")
BASIS["table.find_summary_of in_bins_of= two columns"] = _b(
    "Each column is cut as with one column (bins of its own width from a multiple of the width); the rows go bin "
    "after bin of the first column, then of the second, the empty bins left out.",
    "A list of edges for either column; the order of the columns in in_bins_of= sets the order of the rows.",
    "The same rule for each column as for one column (SciPy binned_statistic_2d); leaving out empty bins keeps the "
    "table to the bins that hold values.", (), "P5", "As in_bins_of= with one column.", "starting value")
BASIS['table.find_summary_of show="running count"'] = _b(
    "The counts of the bins of in_bins_of= added up in the order of the bins (SciPy cumfreq), within each column and "
    "group.",
    "show=[\"share of values\"] for each bin's share instead (SciPy relfreq).",
    "Adding up in the order of the bins is the cumulative frequency SciPy cumfreq gives, on simplydata's bins.", (),
    "P3", "Needs in_bins_of= with one column; otherwise it is refused, with an example.", "convention")
BASIS['table.find_summary_of show="share of values"'] = _b(
    "Each bin's count divided by all the values in the bins of that column and group (SciPy relfreq), so the shares "
    "add up to 1.",
    "show=[\"running count\"] for the counts added up.",
    "The relative frequency of SciPy relfreq, on simplydata's bins.", (), "P3",
    "Needs in_bins_of= with one column; otherwise it is refused, with an example.", "convention")

# ---- tests: compare_averages_of, compare_shapes_of, compare_shape_to, compare_counts_to, compare_spreads_of
BASIS['table.compare_averages_of test_method="wilcoxon rank sum"'] = _b(
    "The rank sum of the first group against the normal curve, with no continuity correction and no allowance for "
    "ties (SciPy ranksums), as R wilcox.test(exact = FALSE, correct = FALSE) without ties.",
    "based_on=\"ranks\" (Mann-Whitney U, exact for small groups, the usual choice); sides= for one side.",
    "Wilcoxon's rank-sum test and Mann-Whitney's U are the same test (Wilcoxon 1945; Mann & Whitney 1947); this "
    "form is SciPy ranksums as it is, for those who need its z; the sentence names the exact test.",
    ("wilcoxon1945", "mann1947"), "P3", "Two groups.", "convention")
BASIS['table.compare_averages_of test_method="baumgartner-weiss-schindler"'] = _b(
    "The p-value from shuffling the group labels: every way when there are fewer than 9999, otherwise 9999 random "
    "ways with seed 1 (SciPy bws_test with PermutationMethod).",
    "sides= for one side; based_on=\"ranks\" for Mann-Whitney.",
    "Baumgartner, Weiß & Schindler 1998 give the test and a large-sample formula (R BWStest's default p-value); a "
    "permutation p-value is exact at any size (Ernst 2004). 9999 shuffles and seed 1 are simplydata's usual starting "
    "values.", ("baumgartner1998", "ernst2004"), "P2", "Two groups.", "starting value")
BASIS['table.compare_shapes_of test_method="cramer-von mises"'] = _b(
    "SciPy cramervonmises_2samp's method=\"auto\": the exact p-value when both groups have 20 values or fewer, "
    "Anderson's approximation above.",
    "Leave test_method= out for Kolmogorov-Smirnov; \"anderson-darling\" or \"epps-singleton\".",
    "The exact distribution is used where it can be worked out quickly, and Anderson 1962's limiting distribution "
    "otherwise. " + _SCIPY_STATS_OWN, ("anderson1962",), "P3", "Two groups.", "convention")
BASIS['table.compare_shapes_of test_method="epps-singleton"'] = _b(
    "SciPy epps_singleton_2samp's two points t = (0.4, 0.8) and its small-sample correction (used when a group has "
    "fewer than 25 values).",
    "Leave test_method= out for Kolmogorov-Smirnov; \"cramer-von mises\" or \"anderson-darling\".",
    "Epps & Singleton 1986 recommend these two points and give the correction; the test works on characteristic "
    "functions, so it also suits values with many ties.", ("epps1986",), "P3",
    "Two groups of at least 5 values each.", "convention")
BASIS['table.compare_shape_to test_method="skewness"'] = _b(
    "D'Agostino's test of the skewness alone (SciPy skewtest, as R moments::agostino.test()).",
    "Leave test_method= out for Shapiro-Wilk; \"kurtosis\", \"dagostino\" (skewness and kurtosis together), "
    "\"jarque-bera\".",
    "D'Agostino 1970 gives the transformation that makes the sample skewness close to normal from 8 values, which "
    "SciPy and R use.", ("dagostino1970",), "P3", "At least 8 values.", "convention")
BASIS['table.compare_shape_to test_method="kurtosis"'] = _b(
    "The Anscombe-Glynn test of the kurtosis alone (SciPy kurtosistest, as R moments::anscombe.test()); SciPy's "
    "warning below 20 values is left out, as R gives the same z without it.",
    "Leave test_method= out for Shapiro-Wilk; \"skewness\", \"dagostino\", \"jarque-bera\".",
    "Anscombe & Glynn 1983 give the transformation of the sample kurtosis that SciPy and R use.", ("anscombe1983",),
    "P3", "SciPy's smallest size (5 values).", "convention")
BASIS['table.compare_counts_to test_method="g"'] = _b(
    "The G-test (SciPy power_divergence(lambda_=\"log-likelihood\")), as R DescTools::GTest(); \"freeman-tukey\", "
    "\"neyman\", \"modified g\" and \"cressie-read\" (lambda 2/3) are the other lambda_ values.",
    "Leave test_method= out for Pearson's chi-square (the default).",
    "All of them belong to Cressie & Read's power-divergence family and share the chi-square limit; Cressie & Read "
    "1984 recommend lambda 2/3 as a compromise between Pearson's chi-square and G.", ("cressie1984",), "P3",
    "As compare_counts_to: expected counts below 5 get a note.", "convention")
BASIS["table.compare_spreads_of test_method=\"o'brien\""] = _b(
    "The one-way ANOVA of O'Brien's scores, whose group averages are the group variances (SciPy obrientransform, "
    "then f_oneway).",
    "Leave test_method= out for Levene's test centred on the median; \"bartlett\", \"fligner\".",
    "O'Brien 1981 turns each value into a score whose group average is the group's variance, so the ordinary ANOVA "
    "tests the spreads.", ("obrien1981",), "P3", "At least 3 values in each group.", "convention")

# ---- correlation, rates, intervals, combined p-values
BASIS['table.find_correlation_between test_method="chatterjee xi"'] = _b(
    "xi of the second column given the first (it is not symmetric), with the one-sided p-value of the normal "
    "approximation; ties in the first column are broken by the row order, y_continuous=False (SciPy chatterjeexi, "
    "as R XICOR::xicor() when the first column has no ties).",
    "Swap the columns for the other direction; test_method=\"spearman\" or \"kendall\" for a link that goes one way.",
    "Chatterjee 2021 defines xi and its p-value; y_continuous=False is the form that allows ties in the second "
    "column. Chatterjee suggests breaking ties in the first column at random; SciPy breaks them by the row order, "
    "so the answer repeats for the same table but can change when the rows are reordered; simplydata prints a note "
    "saying so when the first column has ties.", ("chatterjee2021",), "P3", "At least 3 rows with both values.", "convention")
BASIS['table.find_correlation_between test_method="weighted kendall"'] = _b(
    "SciPy weightedtau's hyperbolic weights (1 for the first rank, 1/2 for the second, 1/3 for the third ...), "
    "ranked by both columns (rank=True): the pairs near the top of the ranking count most; no p-value.",
    "test_method=\"kendall\" for the unweighted tau-b, with a p-value.",
    "Vigna 2015 defines the weighted tau and the hyperbolic weights SciPy uses by default. " + _SCIPY_STATS_OWN,
    ("vigna2015",), "P3", "At least 3 rows with both values.", "convention")
BASIS['table.find_correlation_between test_method="multiscale graph"'] = _b(
    "1000 shuffles for the p-value, seed 1 (printed), as SciPy multiscale_graphcorr's default reps=1000 and R "
    "mgc::mgc.test().",
    "with_seed= for another seed.",
    "Vogelstein et al. 2019 define the multiscale graph correlation and its permutation p-value; 1000 shuffles is "
    "SciPy's default, the seed simplydata's, so the answer repeats.", ("vogelstein2019",), "P3",
    "At least 5 rows with both values.", "convention")
BASIS['table.compare_rates test_method="e-test"'] = _b(
    "The other group against against= (the first group in sorted order unless against= says), with diff=0: equal "
    "rates (SciPy poisson_means_test).",
    "sides= for one side; leave test_method= out for the exact conditional test of R poisson.test().",
    "Krishnamoorthy & Thomson 2004 found the E-test more powerful than the conditional test while keeping its error "
    "rate; diff=0 is SciPy's default and the usual question.", ("krishnamoorthy2004",), "P2",
    "Two groups, each with some time; not with same_within=, not_lower=, not_higher=, allowing_for= or "
    "standard_rates=.", "published")
BASIS['table.find_interval_of test_method="bayesian"'] = _b(
    "Jeffreys' uninformative prior, as SciPy bayes_mvs; the middle is the posterior mean, and \"variance\" and "
    "\"standard deviation\" take bayes_mvs's other two parts. The level is interval= (95 % unless given), not "
    "SciPy's 90 %.",
    "interval= for the level; leave test_method= out for the BCa bootstrap interval.",
    "Oliphant 2006 works out these intervals under the uninformative prior; the average's interval is then the "
    "usual t interval. The numbers agree, but the meanings differ: a credible interval speaks of this value, given "
    "the data and the prior, and a confidence interval of the method (Morey et al. 2016).",
    ("oliphant2006", "morey2016"), "P3",
    "The \"average\", \"variance\" or \"standard deviation\" only; at least 2 different numbers in each group.",
    "convention")
BASIS["table.combine_studies p_values="] = _b(
    "Fisher's method when test_method= is left out (SciPy combine_pvalues's default method=\"fisher\"); no R "
    "needed.",
    "test_method=\"stouffer\" (with counts= to weigh by the square root of each study's size), \"pearson\", "
    "\"tippett\" or \"mudholkar-george\".",
    "Fisher's method is the classic way to combine p-values and SciPy's default. It says whether any study shows an "
    "effect, not how big it is, which the sentence says. Each way is the most powerful against its own kind of effect "
    "(Heard & Rubin-Delanchy 2018).", ("heard2018",), "P3",
    "At least 2 p-values, each above 0 and at most 1; not with the other ways in (events=, estimates= ...).",
    "convention")

# ---- find_best_power_of: the SciPy power tables
BASIS['table.find_best_power_of show="log-likelihood"'] = _b(
    "The powers -2 to 2 in steps of 0.1 (row 21 is power 0, the log), each with SciPy boxcox_llf; yeojohnson_llf "
    "with test_method=\"yeo-johnson\".",
    "show=\"power\" (the default) for the best power itself with its interval.",
    "-2 to 2 holds the usual powers (Box & Cox 1964; Yeo & Johnson 2000), and steps of 0.1 are fine enough to read "
    "the curve; the range is simplydata's starting value, the same as for the normal plot.",
    ("box1964", "yeo2000"), "P5", "At least 10 values; Box-Cox needs values above 0; not with test_method=\"tukey "
    "lambda\".", "starting value")
BASIS['table.find_best_power_of show="normal plot correlation"'] = _b(
    "41 powers from -2 to 2 (SciPy boxcox_normplot, its N=41 points); yeojohnson_normplot with test_method=\"yeo-"
    "johnson\", and ppcc_plot of the Tukey lambda shape with test_method=\"tukey lambda\".",
    "show=\"best by normal plot\" for the single straightest power.",
    "The probability plot correlation measures how straight the plot is (Filliben 1975); 41 points from -2 to 2 "
    "match the log-likelihood table, step 0.1.", ("filliben1975",), "P5",
    "At least 10 values; Box-Cox needs values above 0.", "starting value")
BASIS['table.find_best_power_of show="best by normal plot"'] = _b(
    "The Box-Cox power whose normal probability plot is straightest (SciPy boxcox_normmax(method=\"pearsonr\")).",
    "show=\"power\" (the default) for the power by maximum likelihood, as Box & Cox chose it.",
    "Maximum likelihood is Box & Cox's own way and stays the default; the straightest plot (Filliben 1975) is "
    "offered for those who choose by the plot.", ("box1964", "filliben1975"), "P3",
    "Box-Cox only (Yeo-Johnson is refused); at least 10 values above 0.", "convention")
BASIS['table.find_best_power_of test_method="tukey lambda"'] = _b(
    "The Tukey lambda shape whose probability plot correlation is biggest (SciPy ppcc_max, its default "
    "dist=\"tukeylambda\"); the sentence names the usual shape it is close to.",
    "test_method=\"box-cox\" or \"yeo-johnson\" for a power of the values.",
    "Filliben 1975 introduced the probability plot correlation with the Tukey lambda family to tell long tails from "
    "short ones. " + _SCIPY_STATS_OWN, ("filliben1975",), "P3",
    "At least 10 values; not with show=\"log-likelihood\" or \"best by normal plot\".", "convention")

# ---- compare_distributions_for(show=): distances between groups
BASIS['table.compare_distributions_for show="wasserstein distance"'] = _b(
    "One row per pair of groups, in sorted order (A and B first), each the area between the groups' cumulative "
    "shares (SciPy wasserstein_distance, as R transport::wasserstein1d()); a list of columns uses "
    "wasserstein_distance_nd.",
    "show=\"energy distance\"; leave show= out to fit and rank distributions.",
    "Every pair is shown, in the order the groups sort, so the table is the same each time. " + _SCIPY_STATS_OWN
    + " Ramdas et al. 2017 explain this distance and the tests built on it.",
    ("ramdas2017",), "P5", "At least 2 groups; needs for_each_group_in=; not with distributions=.", "convention")
BASIS['table.compare_distributions_for show="energy distance"'] = _b(
    "Székely's energy distance (SciPy energy_distance) for each pair of groups in sorted order: A and B, A and C, "
    "then B and C.",
    "show=\"wasserstein distance\" (also for a list of columns).",
    "SciPy's energy distance is the square root of Székely & Rizzo's energy statistic; the pairs in sorted order "
    "make the table the same each time.", ("szekely2013",), "P5",
    "One column; at least 2 groups; needs for_each_group_in=.", "convention")

# ---- sensitivity, censored fits, distributions
BASIS["sdata.find_sensitivity_of"] = _b(
    "The names in the order they first turn up in the formula, each spread evenly over its range; a Sobol' sample of "
    "1024 points for each base sample and seed 1 (SciPy sobol_indices).",
    "how_many= (a power of 2, at least 64) and with_seed=.",
    "Sobol' indices with Saltelli et al. 2010's estimators are the standard variance-based sensitivity measure; an "
    "even spread says only the range is known. 1024 points and seed 1 are simplydata's starting values (more points, "
    "steadier indices).", ("saltelli2010",), "P5",
    "A range for every name in the formula and none extra, each low then high; a formula that does not vary is "
    "refused.", "starting value")
BASIS["table.fit_distribution_to censored_by="] = _b(
    "The rows where censored_by= says yes are right-censored (the value is only a lower limit): maximum likelihood "
    "adds the log density of each value seen and the log chance above of each censored one, as SciPy "
    "fit(CensoredData) and R fitdistrplus::fitdistcens(); no location for the Weibull, as R survival::survreg().",
    "fixed= to hold parameters; leave censored_by= out to treat every value as seen.",
    "This is the standard likelihood for right-censored data (Kalbfleisch & Prentice 2002); simplydata polishes "
    "SciPy's search so the answers agree with R to about 5 digits.", ("kalbfleisch2002", "delignette2015"), "P3",
    "A yes/no column; at least 2 values that are not censored; smooth distributions only; no standard errors (no "
    "package simplydata uses gives them for a censored fit).", "convention")
BASIS['sdata.distribution "studentized range"'] = _b(
    "Every SciPy distribution by a plain name, with a plain name for each parameter: here k is groups= and df "
    "degrees_of_freedom=; SciPy's names work too.",
    "SciPy's name (\"studentized_range\") and parameters (k=, df=).",
    "Plain names read as words; SciPy's numbers are unchanged, so the percentiles agree with R ptukey()/qtukey().",
    (), "P3", "", "convention")
BASIS['sdata.distribution "multivariate normal"'] = _b(
    "Joint distributions are names of sdata.distribution too: averages= is SciPy's mean and covariance= its cov; "
    "make_random_numbers gives one row per draw.",
    "SciPy's names (mean=, cov=) work too.",
    "One maker for every distribution; SciPy multivariate_normal does the sums, so the numbers agree with SciPy's.",
    (), "P3", "covariance= must be a square, symmetric grid with no negative eigenvalue.", "convention")
BASIS['sdata.distribution "multinomial"'] = _b(
    "For counts, find_density_at gives the chance of exactly those counts (SciPy multinomial pmf).",
    "find_chance_that_value(is_below=) for the chance of each count below the values.",
    "For counts the chance of a value is the density, as R dmultinom() gives it.", (), "P3",
    "chances= of 0 or more adding up to 1; tries= a whole number.", "convention")
BASIS['sdata.distribution "wishart"'] = _b(
    "A value of a matrix distribution is a grid; random draws come as a block, one page per draw (SciPy wishart).",
    "None: a grid is the only form of a matrix value.",
    "A grid holds a matrix as it is; one page per draw keeps each draw whole. The distribution is Wishart's "
    "(Wishart 1928).", ("wishart1928",), "P5",
    "scale= must be a square, symmetric grid with no negative eigenvalue.", "convention")
BASIS['sdata.distribution "mixture"'] = _b(
    "The shares times each distribution's density and chances, added up (as SciPy stats.Mixture); percentiles by "
    "root finding, random numbers by first picking a distribution with its share.",
    "None: of= and shares= say the mixture.",
    "This is the definition of a mixture (McLachlan & Peel 2000); picking the distribution first is the standard "
    "way to draw from one.", ("mclachlan2000",), "P3",
    "At least 2 distributions of one value, all smooth or all counts; one share each, 0 or more, adding up to 1.",
    "convention")
BASIS['sdata.distribution "from values"'] = _b(
    "The values sorted, each with its chance (SciPy rv_discrete(values=)); without chances= every value has the "
    "same chance.",
    "chances= for chances of your own.",
    "SciPy rv_discrete needs the values in order; equal chances is the plain reading of a list of values.", (), "P3",
    "Different values, one chance each, 0 or more, adding up to 1.", "convention")
BASIS['sdata.distribution "histogram"'] = _b(
    "The values are spread evenly within each bin (SciPy rv_histogram); of=numbers with bins= counts the numbers "
    "first (NumPy histogram, 10 bins unless bins= says).",
    "counts= and bin_edges= for bins of your own.",
    "Even within each bin is SciPy rv_histogram's model; 10 bins is NumPy histogram's default.", (), "P3",
    "One more edge than counts, each bigger than the one before; counts 0 or more, not all 0; of= needs at least 2 "
    "numbers.", "convention")
BASIS["dist.take_function"] = _b(
    "The change of variables: the chances of the new values come from the old distribution (exp of a normal is a "
    "lognormal), as SciPy stats.exp, stats.log and stats.abs.",
    "name=\"log\", \"exp\", \"absolute value\" or \"order statistic\" (with rank= and out_of=).",
    "The change of variables is exact, so no random numbers are needed. " + _SCIPY_STATS_OWN, (), "P3",
    "A smooth distribution of one value; the log needs values above 0.", "convention")
BASIS['dist.take_function "order statistic"'] = _b(
    "rank=1 is the smallest of out_of= values drawn (SciPy stats.order_statistic's r= and n=).",
    "rank=out_of for the biggest.",
    "rank= is the order statistic's rank as SciPy's r= counts it (1 the smallest): a rank, not a position. The "
    "chances come from the order statistic's own distribution (David & Nagaraja 2003).", ("david2003",), "P5",
    "Whole numbers with 1 <= rank <= out_of.", "convention")
BASIS["sdata.find_parameter_that_gives"] = _b(
    "The one parameter left out is found with scipy.special's inverse function for it (stdtridf, bdtri, "
    "nrdtrisd ...); for counts chance_below= means fewer than at_value, as find_chance_that_value(is_below=).",
    "chance_at_most=, chance_above= or chance_at_least=.",
    "The inverse functions of scipy.special (from the Cephes and CDFLIB libraries) solve for the parameter "
    "directly; \"below\" means the same in every simplydata word.", (), "P3",
    "One chance between 0 and 1; exactly one parameter left out; at_value= a whole number for counts; no parameter "
    "giving that chance is refused, with a sentence.", "convention")
BASIS["nums.take_function"] = _b(
    "The plain name comes from one name table (\"bessel J\" is SciPy special.jv, and \"jv\" works too); the numbers "
    "go where SciPy's x goes and the other inputs are options with plain names (order=).",
    "SciPy's or NumPy's own name; take_function() with no name lists every function.",
    "One name table for take_function and formula text; the numbers are those of "
    "SciPy (scipy.special) or NumPy.", (), "P5",
    "Unknown options and missing inputs are refused, naming the options; where a function has no value the answer "
    "is empty and a note says how many.", "convention")
BASIS["nums.take_function part="] = _b(
    "simplydata numbers are real numbers: a complex answer gives its real part unless part= asks for \"imaginary\", "
    "\"size\" (np.abs) or \"angle\" (np.angle); the sentence says which.",
    "part=\"imaginary\", \"size\" or \"angle\".",
    "The real part is the plain reading of a complex answer, and the sentence names it so nothing is lost "
    "unknowingly.", (), "P5",
    "part= only for functions with complex answers; other values are refused.", "starting value")

# ---------------------------------------------------------------- families for 100 %: bases of the batch 14-16 choices
# (group C: SciPy optimize, integrate and interpolate; every DOI below was looked up in Crossref on 2026-11-28)
REFERENCES.update({
    "kiefer1953": _ref("Kiefer 1953", "Kiefer J (1953). Sequential minimax search for a maximum. Proceedings of the "
                       "American Mathematical Society 4:502-506.", doi="10.1090/S0002-9939-1953-0055639-3"),
    "byrd1995": _ref("Byrd et al. 1995", "Byrd RH, Lu P, Nocedal J, Zhu C (1995). A Limited Memory Algorithm for Bound "
                     "Constrained Optimization. SIAM Journal on Scientific Computing 16:1190-1208.",
                     doi="10.1137/0916069"),
    "nash1984": _ref("Nash 1984", "Nash SG (1984). Newton-Type Minimization via the Lanczos Method. SIAM Journal on "
                     "Numerical Analysis 21:770-788.", doi="10.1137/0721052"),
    "aitken1927": _ref("Aitken 1927", "Aitken AC (1927). On Bernoulli's Numerical Solution of Algebraic Equations. "
                       "Proceedings of the Royal Society of Edinburgh 46:289-305.", doi="10.1017/S0370164600022070"),
    "broyden1965": _ref("Broyden 1965", "Broyden CG (1965). A class of methods for solving nonlinear simultaneous "
                        "equations. Mathematics of Computation 19:577-593.", doi="10.1090/S0025-5718-1965-0198670-6"),
    "anderson1965": _ref("Anderson 1965", "Anderson DG (1965). Iterative Procedures for Nonlinear Integral Equations. "
                         "Journal of the ACM 12:547-560.", doi="10.1145/321296.321305"),
    "knoll2004": _ref("Knoll & Keyes 2004", "Knoll DA, Keyes DE (2004). Jacobian-free Newton-Krylov methods: a survey "
                      "of approaches and applications. Journal of Computational Physics 193:357-397.",
                      doi="10.1016/j.jcp.2003.08.010"),
    "ayer1955": _ref("Ayer et al. 1955", "Ayer M, Brunk HD, Ewing GM, Reid WT, Silverman E (1955). An Empirical "
                     "Distribution Function for Sampling with Incomplete Information. The Annals of Mathematical "
                     "Statistics 26:641-647.", doi="10.1214/aoms/1177728423"),
    "crouse2016": _ref("Crouse 2016", "Crouse DF (2016). On implementing 2D rectangular assignment algorithms. IEEE "
                       "Transactions on Aerospace and Electronic Systems 52:1679-1696.",
                       doi="10.1109/TAES.2016.140952"),
    "vogelstein2015": _ref("Vogelstein et al. 2015", "Vogelstein JT, Conroy JM, Lyzinski V et al. (2015). Fast "
                           "Approximate Quadratic Programming for Graph Matching. PLoS ONE 10:e0121002.",
                           doi="10.1371/journal.pone.0121002"),
    "halton1960": _ref("Halton 1960", "Halton JH (1960). On the efficiency of certain quasi-random sequences of points "
                       "in evaluating multi-dimensional integrals. Numerische Mathematik 2:84-90.",
                       doi="10.1007/BF01386213"),
    "mckay1979": _ref("McKay et al. 1979", "McKay MD, Beckman RJ, Conover WJ (1979). A Comparison of Three Methods for "
                      "Selecting Values of Input Variables in the Analysis of Output from a Computer Code. "
                      "Technometrics 21(2):239-245.", doi="10.1080/00401706.1979.10489755"),
    "kierzenka2001": _ref("Kierzenka & Shampine 2001", "Kierzenka J, Shampine LF (2001). A BVP solver based on "
                          "residual control and the Matlab PSE. ACM Transactions on Mathematical Software 27:299-316.",
                          doi="10.1145/502800.502801"),
    "floater2007": _ref("Floater & Hormann 2007", "Floater MS, Hormann K (2007). Barycentric rational interpolation "
                        "with no poles and high rates of approximation. Numerische Mathematik 107:315-331.",
                        doi="10.1007/s00211-007-0093-y"),
    "nakatsukasa2018": _ref("Nakatsukasa et al. 2018", "Nakatsukasa Y, Sète O, Trefethen LN (2018). The AAA Algorithm "
                            "for Rational Approximation. SIAM Journal on Scientific Computing 40:A1494-A1522.",
                            doi="10.1137/16M1106122"),
    "nielson1983": _ref("Nielson 1983", "Nielson GM (1983). A method for interpolating scattered data based upon a "
                        "minimum norm network. Mathematics of Computation 40:253-271.",
                        doi="10.1090/S0025-5718-1983-0679444-7"),
    "renka1984": _ref("Renka & Cline 1984", "Renka RL, Cline AK (1984). A triangle-based C1 interpolation method. "
                      "Rocky Mountain Journal of Mathematics 14(1):223-238.",
                      doi="10.1216/RMJ-1984-14-1-223"),
    "deboor1978": _ref("de Boor 1978", "de Boor C (1978). A Practical Guide to Splines. Applied Mathematical Sciences. "
                       "Springer, New York.", doi="10.1007/978-1-4612-6333-3"),
    "green1994": _ref("Green & Silverman 1994", "Green PJ, Silverman BW (1994). Nonparametric Regression and "
                      "Generalized Linear Models: A roughness penalty approach. Chapman and Hall.",
                      doi="10.1007/978-1-4899-4473-3"),
})

# ---- find_where_smallest: the other methods of SciPy minimize and minimize_scalar
BASIS["sdata.find_where_smallest test_method=\"golden section\""] = _b(
    "The lowest of 200 evenly spaced points and its two neighbours make the bracket, so the golden sections stay "
    "inside between=; then SciPy minimize_scalar(method=\"golden\") to a tolerance of 1e-10, as Brent's method in "
    "find_where_smallest (R optimize(tol = 1e-10)).",
    "Without test_method=: Brent's method (golden sections with parabolic steps, R optimize()); start= instead of "
    "between= makes the bracket around the start; search=\"whole range\" looks everywhere.",
    "The golden-section search closes in on one dip inside a bracket (Kiefer 1953); the 200-point scan makes that "
    "bracket inside the range, as for Brent's method, and the tolerance is find_where_smallest's, so the two "
    "methods agree. The 200 points are simplydata's own starting value; a narrower between= looks closer.",
    ("kiefer1953",), "P3",
    "A formula with no value at any of the 200 points is refused; a lowest point at an end of the range, or a flat "
    "bottom (several points as low), gets a note.", "starting value")
BASIS["sdata.find_where_smallest test_method=\"grid search\""] = _b(
    "SciPy brute on about 20,000 grid points in all, shared evenly among the names (20,000 for one name, 141 along "
    "each of two), then a local polish that keeps to between= (L-BFGS-B), as after DIRECT; SciPy brute's own "
    "finish (fmin) may leave the range.",
    "search=\"whole range\" with test_method=\"differential evolution\", \"dual annealing\", \"shgo\", \"basin "
    "hopping\" or \"direct\".",
    "A grid finds the best region only as finely as its spacing, so a local search settles inside it; L-BFGS-B "
    "keeps to the limits (Byrd et al. 1995), where Nelder-Mead, brute's own finish, does not. The 20,000 points "
    "are simplydata's own starting value; no option changes them.",
    ("byrd1995",), "P4",
    "Up to 9 names (at least 3 points along each); more are refused, with test_method=\"differential evolution\" "
    "named.", "starting value")
BASIS["sdata.find_where_smallest test_method=\"newton conjugate gradient\""] = _b(
    "SciPy minimize(method=\"Newton-CG\") with the slopes from scipy.differentiate.jacobian (Newton-CG needs slopes "
    "as a function and SciPy has no default for them), the bends by SciPy's central differences of those slopes "
    "(hess=\"3-point\"), a tight tolerance (xtol 1e-10) and up to 10,000 steps.",
    "Without test_method=: Nelder-Mead (L-BFGS-B within limits); test_method=\"truncated newton\", \"bfgs\" and "
    "the other slope methods.",
    "SciPy leaves the slopes to the user, so simplydata works them out with SciPy's own differentiation; SciPy's "
    "default for the bends is too rough to settle on a flat minimum, so central differences are used. The "
    "tolerance and the steps are simplydata's own starting values.",
    (), "P5",
    "Newton-CG cannot keep to between=, so it is used for the start only (a note says so); a formula with a corner "
    "or a jump (abs, floor, sign ...) gets a note.", "starting value")
BASIS["sdata.find_where_smallest test_method=\"truncated newton\""] = _b(
    "SciPy minimize(method=\"TNC\") with the slopes by SciPy's central differences (jac=\"3-point\"; its default "
    "uses forward differences), tight tolerances (xtol 1e-12, ftol 1e-15, gtol 1e-10) and up to 20,000 "
    "evaluations; TNC keeps to between= when it is given.",
    "Without test_method=: Nelder-Mead (L-BFGS-B within limits); test_method=\"newton conjugate gradient\", "
    "\"bfgs\" and the other slope methods.",
    "A truncated Newton method solves each Newton step only roughly, by an inner iteration (Nash 1984), as R "
    "nloptr's NLOPT_LD_TNEWTON; central differences give more accurate slopes than forward ones. The tolerances are "
    "simplydata's own starting values.",
    ("nash1984",), "P5",
    "A formula with a corner or a jump (abs, floor, sign ...) gets a note; so does a search that did not settle.",
    "starting value")

# ---- solve: fixed-point iteration and the other solvers of SciPy root
BASIS["sdata.solve test_method=\"fixed point\""] = _b(
    "SciPy optimize.fixed_point with Steffensen's acceleration (method=\"del2\", SciPy's default) from start= (or "
    "the middle of between=), to a tolerance of 1e-12, as R uniroot(tol = 1e-12) in solve; up to 1000 steps.",
    "Without test_method=: Brent's method in a range (between=); test_method=\"secant\" from start=.",
    "Aitken's delta-squared process (Aitken 1927), used at every step as in Steffensen's method, speeds up a "
    "fixed-point iteration that would otherwise settle slowly; it is SciPy's default. The tolerance is the one of "
    "solve's other methods, so they agree.",
    ("aitken1927",), "P3",
    "The equation needs the letter alone on the left (x = g(x)); an iteration that does not settle, or an answer "
    "that does not meet the equation, is refused; an answer outside between= gets a note.", "convention")
_ROOT_TIGHT = ("SciPy's own tolerance for these solvers stops at about 6e-6, far looser than solve's other methods "
    "(1e-12, as R uniroot(tol = 1e-12)), so a tight one is used and every equation is checked at the answer. ")
_ROOT_OTHERS = ("Without test_method=: exact linear algebra for straight-line equations, else Powell's hybrid method "
                "(MINPACK hybrd); test_method=\"broyden\", \"levenberg-marquardt\" and the other solvers of SciPy "
                "root.")
_ROOT_CHECKS = ("A search that breaks down, or values that do not make every equation true (left minus right within "
                "1e-8 of the size at the start), is refused; a value outside between= gets a note.")
BASIS["sdata.solve test_method=\"broyden second\""] = _b(
    "Each equation as left minus right, solved by SciPy root(method=\"broyden2\") from start= to a tight tolerance "
    "(fatol 1e-12) and up to 5000 steps; SciPy's own default stops at about 6e-6.",
    _ROOT_OTHERS,
    _ROOT_TIGHT + "Broyden's second method updates the inverse of the Jacobian (Broyden 1965).",
    ("broyden1965",), "P5", _ROOT_CHECKS, "starting value")
BASIS["sdata.solve test_method=\"diagonal broyden\""] = _b(
    "Each equation as left minus right, solved by SciPy root(method=\"diagbroyden\") from start= to a tight "
    "tolerance (fatol 1e-12) and up to 5000 steps; SciPy's own default stops at about 6e-6.",
    _ROOT_OTHERS,
    _ROOT_TIGHT + "The diagonal Broyden method is SciPy's; we know of no published comparison of its settings.",
    (), "P5", _ROOT_CHECKS, "starting value")
BASIS["sdata.solve test_method=\"anderson mixing\""] = _b(
    "Each equation as left minus right, solved by SciPy root(method=\"anderson\") from start= to a tight tolerance "
    "(fatol 1e-12) and up to 5000 steps; SciPy's own default stops at about 6e-6.",
    _ROOT_OTHERS,
    _ROOT_TIGHT + "Anderson mixing combines the last few steps to choose the next one (Anderson 1965).",
    ("anderson1965",), "P5", _ROOT_CHECKS, "starting value")
BASIS["sdata.solve test_method=\"newton-krylov\""] = _b(
    "Each equation as left minus right, solved by SciPy root(method=\"krylov\") from start= to a tight tolerance "
    "(fatol 1e-12) and up to 5000 steps; SciPy's own default stops at about 6e-6.",
    _ROOT_OTHERS,
    _ROOT_TIGHT + "Newton-Krylov methods take Newton steps without forming the Jacobian (Knoll & Keyes 2004).",
    ("knoll2004",), "P5", _ROOT_CHECKS, "starting value")
BASIS["sdata.solve test_method=\"linear mixing\""] = _b(
    "Each equation as right minus left (these methods take the Jacobian to be about minus 1, as for x = g(x)), "
    "solved by SciPy root(method=\"linearmixing\") from start= to a tight tolerance (fatol 1e-12) and up to 5000 "
    "steps; SciPy's own default stops at about 6e-6.",
    _ROOT_OTHERS,
    _ROOT_TIGHT + "With right minus left, an equation written as x = g(x) settles as a damped fixed-point "
    "iteration.",
    (), "P5", _ROOT_CHECKS + " When it fails, the sentence says to write each name alone on the left, one equation "
    "for each name in order.", "starting value")
BASIS["sdata.solve test_method=\"exciting mixing\""] = _b(
    "Each equation as right minus left (these methods take the Jacobian to be about minus 1, as for x = g(x)), "
    "solved by SciPy root(method=\"excitingmixing\") from start= to a tight tolerance (fatol 1e-12) and up to "
    "5000 steps; SciPy's own default stops at about 6e-6.",
    _ROOT_OTHERS,
    _ROOT_TIGHT + "With right minus left, an equation written as x = g(x) settles as a tuned fixed-point "
    "iteration.",
    (), "P5", _ROOT_CHECKS + " When it fails, the sentence says to write each name alone on the left, one equation "
    "for each name in order.", "starting value")

# ---- fit_curve(always=): isotonic regression
BASIS["table.fit_curve always="] = _b(
    "Isotonic regression by pool adjacent violators (SciPy optimize.isotonic_regression) on y in the order of x; at "
    "a tied x the biggest y comes first for a rising curve (the smallest for a falling one), as R isoreg() orders "
    "them (order(x, -y)), so the values at a tied x are pooled.",
    "always=\"falling\"; weights= for weighted pooling (R isoreg() has no weights); of_degree= or of_kind= for a "
    "curve with a formula.",
    "Pool adjacent violators gives the least-squares curve that never goes down (Ayer et al. 1955); ordering the "
    "ties as R isoreg() does makes the fitted values equal R's $yf.",
    ("ayer1955",), "P3",
    "No of_degree= or of_kind= with always=; weights= above 0 in every row used.", "convention")

# ---- find_best_pairing
BASIS["sdata.find_best_pairing"] = _b(
    "The exact answer of the linear assignment problem: SciPy optimize.linear_sum_assignment (the shortest "
    "augmenting path of Crouse 2016), as R lpSolve::lp.assign(); rows and columns named 0, 1, 2 ... (or by the "
    "table's names), by their positions from 0 as in Python.",
    "aim_for=\"biggest total\" for scores instead of costs; with_distances= for the quadratic assignment problem.",
    "The assignment problem has an exact answer that is quick to find, so no approximate method is needed; Crouse "
    "2016 describes the algorithm SciPy uses. Rows and columns without names are named by their positions from 0.",
    ("crouse2016",), "P3",
    "Empty cells are pairs that are not allowed, and a grid where they leave no full pairing is refused; infinite "
    "numbers are refused; rows or columns left free are said; test_method= is refused without with_distances=.",
    "convention")
BASIS["sdata.find_best_pairing with_distances="] = _b(
    "The Fast Approximate QAP method (Vogelstein et al. 2015), SciPy quadratic_assignment's default; "
    "test_method=\"2-opt\" swaps places instead.",
    "test_method=\"2-opt\" (swaps of two places until no swap helps, always from seed 1); aim_for=\"biggest total\".",
    "The quadratic assignment problem is hard: no method proves the best answer for more than a few items, so "
    "simplydata says the answer is a good one. FAQ is SciPy's default (Vogelstein et al. 2015); R has no common "
    "equivalent.",
    ("vogelstein2015",), "P5",
    "Both grids square and of the same size, with a number in every cell.", "convention")

# ---- find_area_under and find_volume_under: quasi-Monte Carlo and Romberg
BASIS["sdata.find_area_under test_method=\"quasi monte carlo\""] = _b(
    "SciPy integrate.qmc_quad with scrambled Halton points with_seed=1 (8 samples of 1024 points, SciPy's own "
    "numbers), so the same call gives the same estimate; the standard error is printed.",
    "test_method=\"quad\" (the default), \"tanh-sinh\", \"cubature\", \"gauss\" or \"romberg on even steps\"; "
    "exactly=True.",
    "Quasi-random points such as Halton's fill the range more evenly than random ones (Halton 1960); the fixed seed "
    "makes the scrambling repeatable. Seed 1 is simplydata's own starting value; no option changes it.",
    ("halton1960",), "P5", "Both ends must be numbers (not infinity).", "starting value")
BASIS["sdata.find_area_under test_method=\"romberg on even steps\""] = _b(
    "SciPy integrate.romb on 1025 evenly spaced points (2**10 + 1, as romb needs).",
    "test_method=\"quad\" (the default) for an error estimate, \"tanh-sinh\", \"cubature\", \"gauss\" or "
    "\"quasi monte carlo\".",
    "romb needs 2**k + 1 evenly spaced points; 1025 is simplydata's own starting value, and the printout says that "
    "romb gives no error estimate. SciPy removed integrate.romberg in version 1.15, so test_method=\"romberg\" "
    "points here.",
    (), "P5",
    "One letter; both ends numbers; a formula with no value at some of the points (such as a division by 0 at an "
    "end) is refused, with test_method=\"tanh-sinh\" named.", "starting value")
BASIS["sdata.find_volume_under test_method=\"quasi monte carlo\""] = _b(
    "SciPy integrate.qmc_quad with scrambled Halton points with_seed=1 (8 samples of 1024 points), as for "
    "find_area_under; the standard error is printed.",
    "test_method=\"quad\" (the default, nested QUADPACK) or \"cubature\"; exactly=True.",
    "As find_area_under(test_method=\"quasi monte carlo\") (Halton 1960); seed 1 is simplydata's own starting value.",
    ("halton1960",), "P5", "A range of two numbers for every letter (not infinity).", "starting value")

# ---- find_path_between_ends
BASIS["sdata.find_path_between_ends"] = _b(
    "SciPy integrate.solve_bvp on 101 evenly spaced places in the table, with a straight line between the known ends "
    "as the first guess and a tolerance of 1e-8, tighter than SciPy's own default (1e-3) and R bvpSolve's (1e-6).",
    "step= for other places in the table; known= fixes other letters.",
    "solve_bvp is the collocation with control of the residual of Kierzenka & Shampine 2001 (MATLAB bvp4c). A "
    "straight line is the simplest guess that meets both ends; the 101 places and the tolerance are simplydata's "
    "own starting values.",
    ("kierzenka2001",), "P5",
    "As many known values as values that change; ends that are numbers; step= must fit the range a whole number of "
    "times; a collocation that does not settle is refused.", "starting value")

# ---- find_values_at: rational curves and smooth triangles
BASIS["table.find_values_at joined_by=\"rational curve\""] = _b(
    "SciPy FloaterHormannInterpolator of degree 3 (d=3, SciPy's default), or one less than the number of points when "
    "there are fewer.",
    "joined_by=\"straight lines\" (the default), \"smooth curve\", \"aaa\", \"polynomial\" and the others.",
    "Floater & Hormann 2007 rational curves have no poles on the real line, so they never shoot to infinity "
    "between the points; d=3 is SciPy's default.",
    ("floater2007",), "P3",
    "Several values at one place are averaged first; places outside the points are empty.", "convention")
BASIS["table.find_values_at joined_by=\"aaa\""] = _b(
    "The real part of SciPy's AAA curve (SciPy gives complex numbers); a place between two known points where the "
    "curve has a pole is left empty, with a note.",
    "joined_by=\"rational curve\" (no poles), \"smooth curve\" and the others.",
    "The AAA algorithm (Nakatsukasa et al. 2018) works in complex numbers; for real points the imaginary part is only "
    "rounding. A value next to a pole means nothing, so it is left empty.",
    ("nakatsukasa2018",), "P4",
    "Several values at one place are averaged first; places outside the points are empty.", "convention")
BASIS["table.find_values_at joined_by=\"smooth triangles\""] = _b(
    "SciPy CloughTocher2DInterpolator, with the slopes at the points found step by step to a tolerance of 1e-12 "
    "(SciPy's default is 1e-6, at which the order of the points changes the last digits), up to 10,000 steps.",
    "joined_by=\"straight lines\" (flat triangles), \"smooth surface\" (thin-plate spline) or \"nearest\"; "
    "outside=\"nearest end\".",
    "Clough-Tocher surfaces are cubic over each Delaunay triangle with matching slopes (Renka & Cline 1984); SciPy "
    "estimates the slopes by an iteration (Nielson 1983), which simplydata runs to 1e-12 so that the answer does not "
    "depend on the order of the rows. The tolerance is simplydata's own starting value.",
    ("renka1984", "nielson1983"), "P5",
    "Two directions only; outside=\"extend\" is refused; points on one line are refused; places outside the outline "
    "are counted (empty, or the nearest point's value with outside=\"nearest end\").", "starting value")

# ---- curve_through_points and its options
BASIS["sdata.curve_through_points"] = _b(
    "A cubic spline through every point with natural ends (no bend at the first and last point): SciPy "
    "make_interp_spline(bc_type=\"natural\"), as R splinefun(method = \"natural\") and find_values_at(joined_by="
    "\"smooth curve\"); places outside the points are empty.",
    "degree= 1 to 5; ends=\"not-a-knot\", \"periodic\" or \"clamped\"; smoothness=, allowed_error= or knots= to "
    "pass near the points; slopes=; in_order=True for a path; z= for a surface.",
    "Of all curves through the points, the natural cubic spline has the smallest total squared bend (de Boor "
    "1978); it is R's and find_values_at's smooth curve, so all three agree. A curve carried on beyond its points "
    "is guesswork, so those places are empty.",
    ("deboor1978",), "P3",
    "x and y of the same length, numbers only; two points with the same x are refused (average them, or "
    "smoothness=); one way of making the curve at a time; weights= only for a curve that passes near the points.",
    "convention")
BASIS["sdata.curve_through_points smoothness="] = _b(
    "x rescaled to run from 0 to 1, so smoothness= is R smooth.spline's lambda, as in find_values_at (SciPy "
    "make_smoothing_spline, a knot at every distinct x; values at a repeated x averaged and weighted by their "
    "count, as R).",
    "smoothness=\"auto\": R smooth.spline chooses lambda by generalised cross-validation; smoothness=0 (the "
    "default) passes through every point.",
    "The smoothing spline makes the sum of squared distances plus lambda times the total squared bend as small as "
    "possible (Green & Silverman 1994); rescaling x as R does makes one lambda give the same curve in both.",
    ("green1994",), "P3", "No degree= (the curve is cubic) and no weights=; \"auto\" needs R.", "convention")
BASIS["sdata.curve_through_points knots="] = _b(
    "Least squares with the inner knots given and the first and last x repeated degree + 1 times at the ends (SciPy "
    "make_lsq_spline), as splines::bs() in R.",
    "Without knots=: through every point; allowed_error= lets FITPACK choose the knots.",
    "A B-spline needs degree + 1 knots at each end to reach the first and last point (de Boor 1978); this is the "
    "knot sequence of R lm(y ~ splines::bs(x, knots = ...)), so the fitted curves agree.",
    ("deboor1978",), "P3",
    "Each knot strictly between the first and last x; knots that leave a piece without points (Schoenberg-Whitney) "
    "are refused with a sentence that explains it.", "convention")
BASIS["sdata.curve_through_points degree="] = _b(
    "SciPy's own ends for degrees other than 3 (make_interp_spline with no bc_type: not-a-knot for odd degrees); "
    "natural, clamped and periodic ends are chosen with ends= for cubic splines.",
    "ends=\"periodic\" for any degree; degree=3 (the default) with ends=\"natural\", \"not-a-knot\" or "
    "\"clamped\".",
    "Natural ends are defined for cubic splines; for other degrees SciPy's own ends keep the curve the same as "
    "SciPy's make_interp_spline and splrep(s=0). The sentence says which ends were used.",
    (), "P3",
    "degree= a whole number from 1 to 5, with at least degree + 1 points; ends=\"clamped\" or \"not-a-knot\" with "
    "another degree is refused.", "convention")
BASIS["sdata.curve_through_points z="] = _b(
    "Points that form a full grid go to SciPy RectBivariateSpline (through every point); scattered points to "
    "SmoothBivariateSpline (FITPACK's own smoothing); knots= to LSQBivariateSpline.",
    "allowed_error= for the smoothing; knots={\"x\": [...], \"y\": [...]}; degree=; on_sphere=True.",
    "On a full grid a spline through every point is exact and quick; scattered points need FITPACK's smoothing "
    "surface, as bisplrep. The sentence says which spline was used.",
    (), "P3",
    "One z for each x and y; on a grid at least degree + 1 values along each direction, scattered at least "
    "(degree + 1)**2 points; weights= send grid points to the scattered spline; places outside are empty.",
    "convention")
BASIS["sdata.curve_through_points on_sphere="] = _b(
    "Latitude in degrees turned into SciPy's colatitude in radians (90 degrees minus the latitude), and longitude "
    "in degrees into radians from -pi to pi, as RectSphereBivariateSpline needs (a full grid); scattered points "
    "use SmoothSphereBivariateSpline.",
    "knots= for LSQSphereBivariateSpline; allowed_error= for the smoothing.",
    "Maps give latitude and longitude in degrees; SciPy's sphere splines take colatitude and longitude in radians, "
    "so simplydata converts them and the words keep taking degrees.",
    (), "P5",
    "Latitudes from -90 to 90; z= is needed; slopes and volumes on a sphere are not given (as_scipy() has the "
    "spline in radians).", "convention")

# ---- the words of a curve: each follows the curve's own choice
_CURVE_CHOICE = ("The curve made by curve_through_points (by default a cubic spline through every point with natural "
                 "ends, as R splinefun(method = \"natural\")), ")
_CURVE_WHY = "The numbers are those of the SciPy spline itself, so they agree with SciPy and with R splinefun. "
BASIS["curve.find_value_at"] = _b(
    _CURVE_CHOICE + "read at the places: SciPy BSpline called there, as splev and R splinefun(...)(x); places "
    "outside the points are empty, with a note.",
    "A path (in_order=True) takes the fraction along it; a surface takes find_value_at(x, y).",
    _CURVE_WHY + "A curve carried on beyond its points is guesswork.", (), "P3",
    "Places are numbers; a path takes fractions from 0 to 1; a surface needs x and y.", "convention")
BASIS["curve.find_slope_at"] = _b(
    _CURVE_CHOICE + "its slope at the places: SciPy BSpline.derivative, as splev(der=) and R splinefun(...)(x, "
    "deriv = 1); order=1 is the slope.",
    "order=2 and up to the degree; order=\"all\" gives every slope at one place (as spalde); along=\"y\" for a "
    "surface.",
    _CURVE_WHY + "Places outside the points are empty, as for find_value_at.", (), "P3",
    "order= from 1 to the degree of the curve; slopes on a sphere are refused.", "convention")
BASIS["curve.find_area_between"] = _b(
    _CURVE_CHOICE + "integrated from low to high: SciPy BSpline.integrate, exact for the spline (as splint); area "
    "below 0 counts as minus.",
    "y_between= for the volume under a surface; turn_into_area_curve() for the area at every place.",
    _CURVE_WHY + "An area beyond the points would rest on guesswork.", (), "P3",
    "low and high are numbers inside the points; an area beyond them is refused; a volume on a sphere is refused.",
    "convention")
BASIS["curve.find_zeros"] = _b(
    _CURVE_CHOICE + "solved piece by piece: SciPy PPoly.solve (as sproot), each place kept once.",
    "where_value_is= another value than 0.",
    _CURVE_WHY + "Solving the pieces finds every crossing inside the points, not only the first.", (), "P3",
    "A curve of y over x only; when the curve never gets there, the sentence says so.", "convention")
BASIS["curve.turn_into_slope_curve"] = _b(
    _CURVE_CHOICE + "turned into its slope: SciPy BSpline.derivative (as splder), a spline one degree lower for each "
    "order.",
    "order=2 and up to the degree for the slope of the slope.",
    _CURVE_WHY + "The new curve is a curve like any other, so every word works on it.", (), "P3",
    "A curve of y over x only; order= from 1 to the degree.", "convention")
BASIS["curve.turn_into_area_curve"] = _b(
    _CURVE_CHOICE + "turned into its area: SciPy BSpline.antiderivative (as splantider), one degree higher; the area "
    "curve starts at 0 at the first point.",
    "None; curve.find_area_between(low, high) for one area.",
    "SciPy's antiderivative is fixed only up to a constant; starting at 0 at the first point makes its value the "
    "area from the first point, the same as find_area_between.", (), "P5", "A curve of y over x only.",
    "convention")
BASIS["curve.show_pieces"] = _b(
    _CURVE_CHOICE + "shown as polynomial pieces (SciPy PPoly.from_spline), one row per piece; pieces of no width "
    "(the repeated knots at the ends) are left out.",
    "written_as=\"bernstein\" gives the pieces in the Bernstein basis (SciPy BPoly), the control values of a Bezier "
    "curve.",
    "A piece of no width holds no part of the curve, so leaving it out gives one row for each stretch between "
    "knots.", (), "P5", "A curve of y over x only; written_as= \"powers\" or \"bernstein\".", "convention")
BASIS["curve.show_knots"] = _b(
    _CURVE_CHOICE + "shown in one table of knots and coefficients (SciPy BSpline t and c, as splrep's tck): the "
    "coefficients run out before the knots (there are degree + 1 fewer), so the last cells are empty.",
    "None; a surface gives its knots along x and along y, a curve with slopes= its points.",
    "One table keeps the knots and coefficients together as SciPy and FITPACK hold them; empty cells say plainly "
    "that there is no coefficient there.", (), "P5", "", "convention")
BASIS["curve.as_scipy"] = _b(
    _CURVE_CHOICE + "handed over as the same SciPy object (a BSpline; a PPoly for slopes=; a bivariate spline for a "
    "surface), with places outside the points empty (extrapolate=False).",
    "None; SciPy's own words work on the object.",
    "Handing over the object itself lets every number be checked in SciPy; extrapolate=False keeps simplydata's rule "
    "of no guesswork beyond the points.", (), "P5", "", "convention")
# ---------------------------------------------------------------- families for 100 %, batches 22-23 (approved by Manish
# 2026-11-28): polynomial algebra on a formula (SymPy)
BASIS["f.find_roots"] = _b(
    "Every root of the polynomial, exactly (SymPy all_roots: radicals where SymPy can write them, else its CRootOf, "
    "worked out to any number of digits), one row for each different root with how many times it repeats; real "
    "roots first, as SymPy orders them.",
    "real_only=True (real_roots), fractions_only=True (ground_roots), between= (the real roots in a range), "
    "exactly=False (nroots), show=\"count\" (count_roots) or show=\"intervals\" (intervals).",
    "A polynomial of degree n has n roots counted with their repeats (the fundamental theorem of algebra); SymPy "
    "lists a repeated root once for each time, and one row with the count reads as textbooks write it.",
    ("meurer2017",), "P5",
    "One letter, number coefficients (whole numbers or fractions for the exact roots); anything else is refused "
    "with the word that does it (sdata.solve, exactly=False).", "convention")
BASIS["f.find_roots fractions_only="] = _b(
    "The whole-number and fraction roots that factoring over the rationals finds (SymPy ground_roots), smallest "
    "first.",
    "Without fractions_only=: every root (all_roots).",
    "SymPy ground_roots gives a dict without an order; smallest first is the order of the other roots tables.",
    ("meurer2017",), "P5", "As find_roots.", "convention")
BASIS["f.find_roots exactly="] = _b(
    "exactly=False: every root in decimals from SymPy nroots with 15 significant digits, about as many as a float "
    "keeps.",
    "exactly=True (the default): exact roots.",
    "15 digits is nroots' own default (n=15) and what a float can hold, so nothing printed is beyond a float's "
    "precision.", ("meurer2017",), "P3", "As find_roots; not with real_only= or fractions_only=.", "convention")
BASIS["f.find_degree"] = _b(
    "A formula of one letter: its highest power (SymPy degree). A formula of several letters without for_letter=: "
    "the total degree, the highest sum of powers in one term (SymPy total_degree).",
    "for_letter=\"x\" gives the degree in one letter (degree); a list gives each (degree_list).",
    "SymPy degree alone takes the first letter in its own order (alphabetical), which depends on how the letters "
    "are named; the total degree is the degree of a polynomial of several letters in algebra texts.",
    ("meurer2017",), "P5", "The formula must be a polynomial in the letters; 0 has degree minus infinity, as in "
    "SymPy.", "convention")
BASIS["f.make_simpler by="] = _b(
    "Each value is one of SymPy's own simplifiers with SymPy's own defaults: \"logs\" is logcombine, which joins "
    "logs only where the letters allow it (force=False), and \"trig rules\" is fu.",
    "Without by=: SymPy simplify, which tries many of them and keeps the shortest.",
    "With SymPy's defaults logs are joined only where that is right for every value the letters may take (log(x) + "
    "log(y) is log(x*y) only for positive x and y); letters_are= says what a letter is, so the step may go further.",
    ("meurer2017",), "P3", "The plain name or SymPy's name of the simplifier.", "convention")
BASIS["f.turn_into_sum by="] = _b(
    "Each value is one of SymPy's expand_* functions with SymPy's own defaults: \"logs\" (expand_log) splits a log "
    "only where the letters allow it (force=False).",
    "Without by=: SymPy expand, every kind of step at once.",
    "As for make_simpler(by=): a step that is wrong for some values is left out unless letters_are= allows it.",
    ("meurer2017",), "P3", "The plain name or SymPy's name; powers of sums with letters above 100 are refused.",
    "convention")

# ---------------------------------------------------------------- families for 100 %, batches 24-26 (approved by Manish
# 2026-11-28, G13 and G15): calculus checks, series, transforms, number theory and exact grids (SymPy)
BASIS["f.take_transform"] = _b(
    "The transform, from the letter t to s for Laplace, x to k for Fourier, sine and cosine, x to s for Mellin, r "
    "to k for Hankel (each the other way for the inverse); the Laplace transform is printed with where it holds "
    "(Re(s) > a, from SymPy) and the Mellin transform with its strip; the others are given without SymPy's "
    "conditions (noconds=True). The Fourier transform has SymPy's convention, 2*pi in the power "
    "(exp(-2*pi*I*x*k)).",
    "from_letter= and to_letter= other letters; order= the order of the Hankel transform's Bessel function; "
    "between= the strip of s of the inverse Mellin transform.",
    "Where a Laplace or Mellin transform holds is part of its answer, as in the tables of Abramowitz and Stegun "
    "(1964, chapter 29); the letters are the ones tables use, and the Fourier convention with 2*pi in the power "
    "has the same form forwards and back.",
    ("meurer2017", "abramowitz1964"), "P3",
    "The name or SymPy's name of the transform; to_letter= must be a new letter; an unworked answer is refused.",
    "convention")
BASIS["f.check_if_always between="] = _b(
    "Without between=, every real number; with it, the range between the two ends. The check is made inside the "
    "part of that range where the formula has a value (SymPy continuous_domain), so sqrt(x) is rising and log(x) "
    "on [0, infinity] is rising; a formula with a gap inside the range (1/x) gives None.",
    "between=[low, high] for a range.",
    "A formula rises or falls where it has a value; SymPy's own check on a closed range with an end where the "
    "slope has no value (log(x) at 0, sqrt(x) at 0) answers False, which is wrong for these formulas.",
    ("meurer2017",), "P3", "between= needs the low end first; SymPy's None (it cannot tell) is said plainly.",
    "convention")
BASIS["f.find_fourier_series"] = _b(
    "Over -pi to pi, the first 3 parts of the series that are not 0, the constant being one part and each "
    "frequency (its cosine and sine together) one part (SymPy fourier_series, then truncate with its default of "
    "3).",
    "between= another range of finite length; how_many_terms= from 1 to 100.",
    "-pi to pi is the range of the Fourier series in textbooks, and SymPy truncate keeps 3 parts by default.",
    ("meurer2017",), "P3", "between= must have finite ends.", "convention")
BASIS["f.find_slope_formula step="] = _b(
    "The forward difference (f(x + step) - f(x))/step: SymPy differentiate_finite at the points x and x + step; "
    "with step=1 it is SymPy difference_delta, the step between neighbouring terms of a sequence.",
    "Without step=: the slope itself (SymPy diff).",
    "SymPy's own default for differentiate_finite is the central difference at x - 1/2 and x + 1/2, which for a "
    "sequence uses half-steps that are not terms; the forward difference is the one of sequences and of "
    "difference equations.", ("meurer2017",), "P5",
    "step= is a number other than 0 or a new letter; one letter, how_many_times=1.", "convention")
BASIS["f.show_as_tree"] = _b(
    "Each part on its own line with its kind (Add, Pow, Symbol), without the assumptions SymPy's print_tree lists "
    "for each part by default.",
    "as_graphviz=True gives the tree in Graphviz's dot language (SymPy dotprint).",
    "The assumptions (commutative, complex, finite ...) fill about ten lines for each part and hide the shape of "
    "the formula, which is what the word shows.", (), "P5", "None.", "starting value")
BASIS["sdata.find_product_of_series"] = _b(
    "The letter that counts is a whole number (SymPy integer=True), as in find_sum_of_series; a finite product has "
    "at most 1000 terms; SymPy's answer is given as SymPy writes it.",
    "between= with a letter at the end gives the formula of the product up to it.",
    "A product of a series runs over whole numbers by definition; 1000 terms keeps factorial(1000), the biggest "
    "counting number formula text allows.", ("meurer2017",), "P3",
    "The ends are whole numbers, \"infinity\" or a letter; an unworked product is refused.", "convention")
BASIS["sdata.solve whole_numbers_only="] = _b(
    "The whole-number solutions SymPy diophantine gives, with each change of sign and order (permute=True), and "
    "the kind of equation SymPy finds (classify_diop); a family of solutions keeps SymPy's letters (t_0, p, q), any "
    "whole numbers, and is said to be SymPy's family, which may leave out multiples and swaps of its members.",
    "Without whole_numbers_only=: the solutions among all numbers (SymPy solve).",
    "SymPy's default (permute=False) gives one solution of each kind only, so x**2 + y**2 = 25 would miss most "
    "of its 12 solutions; for some equations (x**2 + y**2 = z**2) SymPy gives only its primitive family, so "
    "simplydata never calls a family every solution.",
    ("meurer2017",), "P4", "One polynomial equation (=), with exactly=True.", "convention")
BASIS["sdata.number_grid exactly="] = _b(
    "A grid of exact cells (SymPy Matrix): a typed decimal is the exact fraction it stands for (0.2 is 1/5), text "
    "is read as a formula (\"1/3\", \"a\", \"x**2\"); up to 12 x 12.",
    "Without exactly=True: a grid of decimals (NumPy).",
    "As in the other exact words (exact_number): the fraction a decimal stands for is what the researcher typed; "
    "12 x 12 keeps exact determinants and inverses within the time limit.", ("meurer2017",), "P3",
    "Every row the same length; numbers and formula text only.", "convention")
BASIS["grid.find_permanent"] = _b(
    "SymPy per on the grid's numbers as exact fractions, given as a decimal (exactly=True gives the exact answer), "
    "for grids up to 12 x 12.",
    "exactly=True for the exact answer as a formula.",
    "SciPy and NumPy have no permanent; exact fractions add no rounding on the way, and the permanent takes about "
    "n! steps, so 12 x 12 is the limit (as for the exact determinant).", ("meurer2017",), "P3",
    "A square grid with a number in every cell.", "convention")
BASIS["nums.find_prime_factors"] = _b(
    "Each prime factor with how many times it divides the number (SymPy factorint); a number with a decimal part "
    "is the fraction it stands for, its bottom's primes with minus times (factorrat); 1 has no prime factor, and a "
    "number below 0 has the primes of its size, its minus sign said and not listed as a prime; 0 is refused, as "
    "every prime divides it.",
    "show=\"different primes\" (primefactors) lists each prime once.",
    "factorint is exact for every whole number a list of numbers holds (up to 2**53).", ("meurer2017",), "P3",
    "No empty numbers, none above 2**53.", "convention")
BASIS["f.find_wronskian whole_numbers_only="] = _b(
    "The Casoratian as a formula in the letter (SymPy casoratian with zero=False), not made simpler.",
    "Without whole_numbers_only=: the Wronskian (SymPy wronskian).",
    "SymPy's own default (zero=True) puts 0 in for the letter, which gives a number where a reader of a "
    "difference-equation text expects the formula; the formula at 0 is then find_value_at(n=0).",
    ("meurer2017",), "P4", "The letter that counts is the formulas' one letter, or for_letter=.", "starting value")

# ---- Batch 29 (approved by Manish 2026-11-28, hand-over classes M1-M8): SymPy's matrix steps on grids. Where NumPy
# and SciPy have no call, a grid of numbers goes to SymPy as exact fractions (as find_permanent), so no rounding tips
# a cell to 0; these are conventions of the packages named, not published rules.
BASIS["grid.find_staircase_form"] = _b(
    "The plain row echelon form (SymPy echelon_form), worked out on the grid's numbers as exact fractions, given "
    "back as a new grid of decimals with the fractions and pivot columns printed; up to 12 x 12.",
    "reduced=True for the reduced row echelon form (SymPy rref); together_with= carries a right side (rref_rhs); "
    "an exact grid (sdata.number_grid(..., exactly=True)) keeps every cell exact.",
    "NumPy and SciPy have no row echelon form. Exact fractions give the staircase of the numbers exactly as typed; "
    "for measured or rounded decimals a step that starts with a number about the size of rounding (below 1e-12 "
    "times the biggest number) may really be 0, so simplydata says so in a note instead of hiding it. The plain form "
    "is what Gaussian elimination gives first; the reduced one is asked for by name, as MATLAB rref and R "
    "pracma::rref give.", ("meurer2017",),
    "P4", "A number in every cell; up to 12 x 12; a note for a step that starts with a number of rounding size.",
    "convention")
BASIS["grid.find_fact"] = _b(
    "Each fact from SymPy's Matrix method of the same meaning (adjugate, cofactor_matrix, cofactor, minor, "
    "minor_submatrix, charpoly, rowspace, left_eigenvects, normalized), on the grid's numbers as exact fractions; "
    "grids and numbers come back in decimals, the exact answer is printed.",
    "An exact grid keeps every answer exact and allows letters (and \"jacobian\").",
    "NumPy and SciPy have none of these facts; exact fractions give the textbook answer without rounding.",
    ("meurer2017",), "P3", "A square grid where the fact needs one; row= and column= for a cofactor or minor; up to "
    "12 x 12 (6 x 6 for left eigenvectors).", "convention")
BASIS["grid.find_fact name=\"characteristic polynomial\""] = _b(
    "det(x times the identity - grid), monic, in the letter x (SymPy charpoly with the Berkowitz method); when the "
    "grid has an x of its own, the first of t, s, u, z it does not have.",
    "formula.find_value_at(x=...) or formula.find_roots() go on from the formula.",
    "SymPy's own letter is lambda, which is a Python keyword and cannot be typed as find_value_at(lambda=2); x is the "
    "letter of every other formula word.", ("meurer2017",), "P5", "A square grid.", "starting value")
BASIS["grid.find_fact name=\"jacobian\""] = _b(
    "Without letters=, the slopes by every letter of the grid, in the order of the letters' names (SymPy jacobian).",
    "letters=[\"y\", \"x\"] chooses the letters and their order.",
    "A fixed order (alphabetical) makes the columns the same every time; SymPy needs the letters listed.",
    ("meurer2017",), "P5", "A grid of one column (or one row) of formulas with letters.", "starting value")
BASIS["grid.check_if_grid_is kind=\"positive definite\""] = _b(
    "On a grid of numbers the definite kinds (and \"mixed signs\") come from the eigenvalues of the symmetric part "
    "(grid + its transpose) / 2, as SymPy defines them (SciPy linalg.eigvalsh, through find_eigenvalues); an "
    "eigenvalue within n x machine epsilon x the biggest eigenvalue size of 0 counts as 0, NumPy matrix_rank's "
    "tolerance, and the sentence prints it. \"diagonalizable\" and \"power becomes zero\" are SymPy's answers on "
    "the numbers exactly as typed, with a note that a tiny change can flip them for measured decimals. The other new "
    "kinds are read from the cells exactly (NumPy, SciPy bandwidth, SymPy is_echelon).",
    "within= sets the tolerance of the definite kinds (an absolute size); an exact grid gives SymPy's own answer for "
    "every kind.",
    "Whether an eigenvalue is 0 decides semidefinite against definite; in decimals an eigenvalue that is 0 in theory "
    "comes out as about 1e-16, so a tolerance of the size of rounding is needed. NumPy matrix_rank uses this one for "
    "the same question (is a singular value 0); we know of no study that settles it, so within= changes "
    "it.", (), "P4",
    "A square grid for the kinds that need one (otherwise the answer is No, with the reason); up to 12 x 12 for "
    "\"diagonalizable\" and \"power becomes zero\".", "starting value")
BASIS["grid.break_down test_method=\"diagonal form\""] = _b(
    "On a grid of numbers SciPy linalg.eig: P holds the eigenvectors (each of length 1) and D the eigenvalues, in "
    "SciPy's order; on an exact grid SymPy diagonalize.",
    "test_method=\"jordan\" for a grid that is not diagonalizable; \"real eigen blocks\" for complex eigenvalues.",
    "SciPy's own default, so the numbers agree with SciPy, order and all; R eigen() gives the same eigenvalues in "
    "another order, the biggest first.", (), "P4", "A square grid with real eigenvalues and enough eigenvectors (the condition number of P "
                          "below 1e8, as \"real eigen blocks\").", "convention")
BASIS["grid.break_down test_method=\"rank\""] = _b(
    "SymPy rank_decomposition on the numbers as exact fractions: C holds the grid's pivot columns and F the non-zero "
    "rows of the reduced row echelon form, given back as decimals.",
    "break_down(test_method=\"svd\") for a rank factorisation in decimals.",
    "The pivots, and so the rank, are exact from fractions; NumPy and SciPy have no rank decomposition.",
    ("meurer2017",), "P3", "A number in every cell; up to 12 x 12.", "convention")
BASIS["grid.break_down test_method=\"two diagonals\""] = _b(
    "SymPy bidiagonal_decomposition (Householder steps) on the decimals, with rounding outside the two diagonals "
    "(about 1e-16) set to 0; on an exact grid, exactly and simplified.",
    "test_method=\"svd\" for the singular values the bidiagonal form leads to.",
    "NumPy and SciPy have no bidiagonal form (LAPACK gebrd is not in scipy.linalg); exact square roots of fractions "
    "nest too fast (a 3 x 3 grid already runs past the time limit), so decimals are used, as LAPACK does.",
    ("meurer2017",), "P3", "A number in every cell.", "convention")
BASIS["grid.add_rows"] = _b(
    "Without before_row=, the new rows go at the end (NumPy insert at the last position; SymPy row_insert on an "
    "exact grid); whole numbers become decimals when a decimal comes in.",
    "before_row=1 puts them just before row 1, the second.",
    "Adding at the end is what R rbind() does; NumPy insert would cut a decimal put into whole numbers, so the grid "
    "takes a type that holds both.", (), "P5", "Each new row has one cell for each column.", "starting value")
BASIS["grid.add_columns"] = _b(
    "Without before_column=, the new columns go at the right; each inner list is one column, from the top down "
    "(another grid gives its columns).",
    "before_column=1 puts them just before column 1, the second (counting from 0).",
    "Adding at the right is what R cbind() does; a list per column matches how a column is read.", (), "P5",
    "Each new column has one cell for each row.", "starting value")

# ---- batch 30 (approved by Manish 2026-11-28): the pandas and Polars completion for windows and groups
BASIS['table.add_running_column show="standard deviation"'] = _b(
    "The summary of the filled values from the first row up to this one (pandas expanding(), n - 1 below the line "
    "for the spread), in the order of sorted_by= within each group; the row of an empty cell stays empty.",
    "show=\"median\", \"variance\", \"skewness\", \"kurtosis\", \"percentile\", \"standard error\", \"count of "
    "different values\", \"rank\", \"first\", \"last\"; add_rolling_column for a window that moves.",
    "As pandas expanding() and Polars cumulative_eval, so results agree with them; the empty row stays empty as for "
    "every running value (pandas expanding() would carry the value on), so one rule holds for all show= values.",
    (), "P3", "A column of numbers.", "convention")
BASIS['table.add_running_column show="rank"'] = _b(
    "The place of this row's value among the filled values so far, 1 for the smallest; ties share the average place.",
    "add_rank_column ranks the whole column, with when_tied= for other tie rules.",
    "As pandas expanding().rank() and Polars rolling_rank (method \"average\"), their default.", (), "P3",
    "A column of numbers.", "convention")
BASIS["table.add_running_column with_column="] = _b(
    "The correlation (or covariance) of the rows so far in which both columns are filled; a row with an empty cell "
    "in either column stays empty.",
    "show=\"covariance\"; add_rolling_column(with_column=) for a moving window.",
    "As pandas expanding().corr(), which leaves out the rows where either value is empty.", (), "P3",
    "Goes with show=\"correlation\" or \"covariance\"; one column name each, both of numbers.", "convention")
BASIS["table.add_running_column percent="] = _b(
    "The percentile drawn between the two nearest values (linear, R quantile type 7).",
    "Any percent= from 0 to 100.",
    "The same rule as add_rolling_column and find_percentile_of: pandas quantile(interpolation=\"linear\") and R's "
    "default type 7.", (), "P3", "Goes with show=\"percentile\"; from 0 to 100.", "convention")
BASIS["table.add_running_column by_running="] = _b(
    "Your function gets the filled values of the rows so far as a list of numbers (empty cells left out) and gives "
    "back one number; the row of an empty cell stays empty.",
    "show= for the usual summaries, which are faster.",
    "pandas expanding().apply(raw=True) hands over empty values as NaN, which most functions turn into NaN; leaving "
    "them out matches the other running values.", (), "P5",
    "The function itself (not its name in quotes); one number back for each row.", "convention")
BASIS["table.add_running_column across="] = _b(
    "From left to right in the order the columns are given, one new column for each, named after it (so_far_q1); an "
    "empty cell is left out of the cells after it and stays empty itself.",
    "show=\"product\", \"smallest\" or \"biggest\"; add_row_summary_column for one value per row.",
    "pandas cumsum(axis=1) skips an empty cell; Polars cum_sum_horizontal would empty the rest of the row. Skipping "
    "is the rule of every running value in simplydata, so pandas' rule is used on both engines.", (), "P5",
    "Two or more columns of numbers; no from_column=, for_each_group_in= or sorted_by=.", "convention")
BASIS['table.add_rolling_column show="rank"'] = _b(
    "The place of this row's value among the readings of its window, 1 for the smallest, ties sharing the average "
    "place; a window of rows must be full.",
    "needs_at_least= for an answer before the window is full; add_rank_column for the whole column.",
    "As pandas rolling().rank() and Polars rolling_rank and rolling_rank_by (method \"average\"), their default.",
    (), "P3", "A column of numbers.", "convention")
BASIS['table.add_rolling_column show="count of different values"'] = _b(
    "The number of different filled values in each full window.",
    "show=\"first\", \"last\", \"standard error\" for the other new window summaries.",
    "As pandas rolling().nunique(), with a window that must be full as for every rolling summary.", (), "P3",
    "A column of numbers.", "convention")
BASIS["table.add_rolling_column by_running="] = _b(
    "Your function gets the filled values of each full window (or window of time) as a list of numbers and gives "
    "back one number.",
    "needs_at_least= for windows that are not full; show= for the usual summaries.",
    "As pandas rolling().apply(raw=True) and Polars rolling_map, with empty cells left out as in the other words.",
    (), "P5", "The function itself; not with weights= or window_shape=.", "convention")
BASIS["table.add_rolling_column window_shape="] = _b(
    "The symmetric SciPy window of that name over the rows of each full window, its weights scaled to add to 1 for "
    "the average.",
    "\"hann\", \"triangle\", \"hamming\", \"blackman\", (\"gaussian\", 2) and the other windows of "
    "sdata.make_window_shape; show=\"total\", \"variance\", \"standard deviation\".",
    "As pandas rolling(win_type=), which calls SciPy's window functions with sym=True (the same windows as "
    "sdata.make_window_shape), on both engines. For the average and the total Polars rolling_mean(weights=) and "
    "rolling_sum(weights=) give the same; for the variance and standard deviation Polars weighs differently from "
    "pandas, and simplydata gives pandas' weighted variance on both engines. With centre=True the high middle of the "
    "window sits on the row.", (), "P3",
    "A window of rows; show=\"average\", \"total\", \"variance\" or \"standard deviation\".", "convention")
BASIS['table.add_rolling_column weights="exponential"'] = _b(
    "start_from_first_value=True: the weights start at the first value (pandas and Polars adjust=False), the same "
    "weights as add_smoothed_column(test_method=\"exponential\"); empty_cells=\"keep\": an empty cell still counts as "
    "a step (pandas ignore_na=False, Polars ignore_nulls=False); the row of an empty cell stays empty; one value is "
    "enough for an answer.",
    "start_from_first_value=False for the pandas and Polars default (adjust=True); empty_cells=\"leave out\"; "
    "needs_at_least= for more values before an answer; half_life=, span= or alpha= for the weights.",
    "The smoothed average of the same data (add_smoothed_column) is adjust=False, so its spread uses the same weights "
    "and the two agree; pandas and Polars default to adjust=True, which the sentence names and one option gives. The "
    "empty row stays empty as Polars leaves it (pandas carries the value on); the other values are those of pandas "
    "and Polars, which agree.", (), "P5",
    "One of half_life=, span= or alpha=; show= \"standard deviation\", \"variance\", \"total\" (each value plus "
    "the weighted total before it, the weights starting afresh: pandas ewm().sum() and Polars ewm_sum, adjust=True, "
    "whatever start_from_first_value= says), \"correlation\" or \"covariance\".", "convention")
BASIS["table.add_rolling_column start_from_first_value="] = _b(
    "True (adjust=False), so the spread uses the weights of the exponential average of add_smoothed_column.",
    "False: the weights start afresh at each row (pandas and Polars adjust=True, their default).",
    "One set of weights for the average and its spread in simplydata; the pandas and Polars default is named in the "
    "sentence and in the help.", (), "P5", "Goes with weights=\"exponential\".", "convention")
BASIS["table.add_rolling_column half_life="] = _b(
    "A half-life in rows (half_life=10); a half-life in time (half_life=\"2 days\") weighs each value by the time "
    "since it, with show=\"total\" (Polars ewm_sum_by on both engines: each value plus the weighted total before "
    "it, the same rule as the total by rows).",
    "span= or alpha= for the weights in rows.",
    "pandas ewm(times=) gives only the average, and Polars has a time-weighted version for the total only "
    "(ewm_sum_by), so simplydata offers time weights where a parent library has them.", (), "P3",
    "A time needs sorted_by= one date column and show=\"total\".", "convention")
BASIS["table.add_rolling_column needs_at_least="] = _b(
    "Without it, a window of rows must be full and a window of time or exponential weights needs one value; with it, "
    "an answer once the window holds that many filled values.",
    "Any whole number from 1 up to the window's rows.",
    "As pandas min_periods and Polars min_samples, whose defaults these are, so results agree with them.", (), "P3",
    "A whole number from 1, at most the window of rows.", "convention")
BASIS["table.add_column every="] = _b(
    "The calendar period of each date (a week starts on Monday), as find_summary_of(every=) groups it; each row gets "
    "the summary of its own period; empty cells are left out of the summary.",
    "\"hour\", \"day\", \"week\", \"month\", \"quarter\", \"year\"; other group columns can come with the date.",
    "As pandas resample(\"MS\").transform() and Polars over(dt.truncate(\"1mo\")), and the same periods as every "
    "find_..._of word, so a share and its total match.", (), "P5",
    "A date column in for_each_group_in= and a summary word in the formula.", "convention")
BASIS['table.add_missing_dates with_the="nearest"'] = _b(
    "The other cells of each new row come from the nearest date of its group; when two dates are as near, the later "
    "one.",
    "Without with_the=: empty cells, to fill next with fill_empty_cells_in (value above, line between neighbours ...).",
    "As pandas resample().nearest(), which is reindex(method=\"nearest\") and takes the later date of a tie.", (),
    "P3", "The same checks as add_missing_dates.", "convention")
BASIS["table.run_on_each_group"] = _b(
    "The groups in sorted order, an empty group last; the group columns first in the new table; the function gets "
    "each group's rows as a simplydata table; the sentences of the words inside it are not printed; the table itself "
    "does not change.",
    "find_summary_of(show={\"marks\": my_measure}) for one summary per group; make_one_table_for_each_group_in for "
    "the tables themselves.",
    "As pandas groupby().apply() (which sorts the groups) and Polars group_by().map_groups(); one sentence instead "
    "of one per group keeps the output readable.", (), "P5",
    "The function itself and for_each_group_in=; it gives back a table, a dictionary or one value.", "convention")
BASIS['table.fill_empty_cells_in with_the="value above"'] = _b(
    "Each gap takes the last filled value before it in its own group (for_each_group_in=), in the order of "
    "sorted_by=; the rows keep their place; a gap at the start of a group stays empty.",
    "with_the=\"value below\"; with_the=\"line between neighbours\" for numbers between two readings.",
    "As pandas groupby().ffill() and Polars forward_fill().over(): a value is never carried from one group into the "
    "next.", (), "P3", "Column names that exist; the column to fill is not a group or order column.", "convention")

# ---------------------------------------------------------------- families for 100 %, batch 31 (approved by Manish
# 2026-11-28, T1-T15): pandas and Polars text, dates, files and JSON
BASIS["table.fill_text_to_length_in"] = _b(
    "The text filled at the end (at=\"end\") with a space up to to_length= characters: the text stays at the left, "
    "as in a printed list (pandas str.pad(side=\"right\"), Polars str.pad_end); a longer text is never cut; "
    "\"both ends\" is pandas str.pad(side=\"both\") on both engines, the extra character where Python str.center "
    "places it.",
    "at=\"start\" (the text at the right, as numbers line up) or \"both ends\"; with_character= any one character; "
    "add_zeros_in_front_of for zeros in front of numbers written as text (a minus sign kept in front).",
    "Data handling: the end is where pandas ljust and Polars pad_end put the filling, and a space is the filling of "
    "both; never cutting keeps every character a value had.", (), "P3", "A text column; one character in "
    "with_character=.", "convention")
BASIS["table.turn_into_sentence_case"] = _b(
    "Only the very first character of each text can become a capital, the rest small (pandas str.capitalize(), "
    "Python's own rule, on both engines).",
    "turn_into_title_case() gives every word a capital; turn_into_lowercase() and turn_into_uppercase().",
    "Data handling: Polars has no capitalize, so one parent library on both engines gives one answer.", (), "P3",
    "A column of text.", "convention")
BASIS["table.turn_into_standard_characters"] = _b(
    "Unicode normal form NFC (letters and accents joined where Unicode has one character), pandas str.normalize "
    "(Python unicodedata) on both engines.",
    "form=\"NFD\", \"NFKC\" or \"NFKD\".",
    "NFC is the form the W3C recommends for text on the web, as Unicode Standard Annex 15 reports; two texts that "
    "look the same can be compared only when both are in one form; one parent library on both engines gives one "
    "answer.",
    ("unicode_uax15",), "P3", "A column of text.", "published")
BASIS["table.change_part_of_date_in"] = _b(
    "The one part given is set and every other part kept (Polars dt.replace() on both engines); a date that would "
    "not exist (31 April) stops before anything changes; a zoned column keeps its zone.",
    "None: one part at a time, to= a whole number.",
    "Data handling: refusing an impossible date, rather than moving it to the next month, keeps every date one "
    "that was asked for; Polars' dt.replace does the same.", (), "P3", "A date column; a time part needs times.",
    "convention")
BASIS['table.split_column written_as="json"'] = _b(
    "One column for each field, named after it, the types read from every row (Polars str.json_decode with "
    "infer_schema_length=None, then unnest, on both engines); a record inside a record becomes \"site.name\" "
    "columns and a list its values joined with \";\".",
    "into= is refused here (rename after with rename_columns); a record (struct) column splits without written_as=.",
    "Data handling: dotted names are how pandas json_normalize and sdata.table name nested fields, so a JSON column "
    "and a JSON file give the same columns; reading every row keeps a field that only late rows have.", (), "P3",
    "Each filled cell a JSON record in { }; no field name taken by another column.", "convention")
BASIS["table.add_column_with_part_of_text from_json_path="] = _b(
    "The first value at the path, as text, empty where there is none (Polars str.json_path_match, on both "
    "engines); a path without \"$.\" is read from the top of each record.",
    "turn_into_numbers() after it for numbers; split_column(written_as=\"json\") for every field.",
    "Data handling: JSON values can be numbers, text or records, so text keeps every one as written.", (), "P5",
    "A text column of JSON.", "convention")
BASIS['table.add_column_with_part_of_date part="millisecond"'] = _b(
    "The part within its second (0 to 999), Polars dt.millisecond() on both engines; \"microsecond\" and "
    "\"nanosecond\" the same way.",
    "part=\"second\" for whole seconds; counted_in=\"milliseconds\" on add_column for the time between two times.",
    "Data handling: pandas dt.nanosecond counts only the nanoseconds left after the microseconds, so one parent "
    "library gives one meaning on both engines.", (), "P3", "A column of times.", "convention")
BASIS['table.add_column counted_in="milliseconds"'] = _b(
    "Whole milliseconds from start to end, counted towards zero (Polars dt.total_milliseconds() on both engines); "
    "\"microseconds\" and \"nanoseconds\" the same way.",
    "counted_in=\"days\", \"hours\", \"minutes\" or \"weeks\".",
    "Data handling: whole numbers worked out on the times themselves never pass through decimal seconds, which "
    "would round nanoseconds.", (), "P3", "Two time columns, the later one first.", "convention")
BASIS["table.add_column is_a_finite_number()"] = _b(
    "True for a number that is not inf, -inf or empty, and False otherwise, never empty (narwhals is_finite: "
    "NumPy isfinite, Polars is_finite).",
    "keep_rows_where(\"marks\", is_between=[-1e300, 1e300]) keeps the rows instead.",
    "Data handling: an answer for every row lets the column steer \"a if yes_no else b\"; NumPy's isfinite gives "
    "False for an empty number too.", (), "P3", "A formula of numbers.", "convention")
BASIS['table.add_column "a if yes_no else b"'] = _b(
    "The first value where the yes or no part is True, the second where it is False, and an empty cell where it is "
    "empty (pandas Series.where, Polars when/then/otherwise, as Series.zip_with).",
    "add_group_column(rules=...) for more than two values, or for a written condition.",
    "Data handling: an empty yes or no is not known, so neither value is chosen (three-valued logic, as in SQL).",
    (), "P3", "After if: a True/False column or is_a_finite_number(...).", "convention")
BASIS["table.save colour_scale_on="] = _b(
    "Each named column coloured on its own scale, light for small and dark for big, with pandas' own colours "
    "\"PuBu\" (Styler.background_gradient), the row numbers hidden and one fixed name inside the page.",
    "None here; other formats of the cells are left to pandas (table.as_pandas(), then df.style).",
    "Data handling: pandas' default keeps the page as pandas makes it; a fixed name inside makes the same table "
    "give the same file.", (), "P5", "Number columns, a .html file.", "convention")
BASIS['nums.work_on_bits how="count trailing zeros"'] = _b(
    "Each number counted as a 64-bit whole number (Polars bitwise_trailing_zeros(), and its other bit counts).",
    "how=\"count zeros\", \"count leading zeros\", \"count leading ones\", \"count trailing ones\"; \"count ones\" "
    "(NumPy bitwise_count).",
    "Data handling: simplydata keeps whole numbers as 64-bit, so the count of leading zeros is of 64 bits; NumPy "
    "has no word for these counts.", (), "P3", "Whole numbers.", "convention")
BASIS["table.turn_into_swapped_case"] = _b(
    "Each capital becomes small and each small letter a capital (pandas str.swapcase(), Python's rule, on both "
    "engines).", "turn_into_lowercase(), turn_into_uppercase(), turn_into_title_case(), turn_into_sentence_case().",
    "Data handling: Polars has no swapcase, so one parent library on both engines gives one answer.", (), "P3",
    "A column of text.", "convention")
BASIS["table.turn_into_backwards_text"] = _b(
    "Each text written backwards, character by character (Polars str.reverse() on both engines).",
    "None.", "Data handling: one parent library on both engines gives one answer.", (), "P3", "A column of text.",
    "convention")
BASIS["table.repeat_text_in"] = _b(
    "The text written how_many_times= times in a row, nothing between (pandas str.repeat() on both engines).",
    "add_column(by_joining_text=[...], separator=...) to put a mark between the copies.",
    "Data handling: Polars has no repeat for text, so one parent library on both engines gives one answer.", (),
    "P3", "A whole number of 0 or more.", "convention")
BASIS["table.break_text_into_lines_in"] = _b(
    "Line breaks put in between words so no line is longer than line_length=; a longer word is cut and spaces at a "
    "break are left out (pandas str.wrap(), Python textwrap's defaults, on both engines).",
    "None here; other textwrap settings are left to pandas (table.as_pandas()).",
    "Data handling: textwrap's defaults keep every line within the length asked, the promise of the word.", (),
    "P3", "A whole number of 1 or more.", "convention")
REFERENCES.update({
    "unicode_uax15": _ref("Unicode Consortium, UAX 15", "Whistler K (ed.). Unicode Standard Annex #15: Unicode "
                          "Normalization Forms. The Unicode Consortium.", url="https://unicode.org/reports/tr15/"),
})

# Memory batch 1 (approved by Manish 2026-11-28): the memory guard's limit for one word
BASIS["sdata.use_memory_up_to"] = _b(
    "Each word may use up to 2 GB (2,000,000,000 bytes) of working memory, and never more than half of the memory "
    "free at the time; a word that would need more stops with a plain sentence before it starts.",
    "sdata.use_memory_up_to(gigabytes=8) on a computer with more memory; sdata.use_memory_up_to() puts back 2 GB.",
    "The answers never change, only whether a big job starts: SciPy's resampling runs in batches of about 256 MB "
    "with the same draws. With less than 4 GB free the second limit is the lower one, so a big job that runs on one "
    "day can stop on another, when other programs are open. "
    "2 GB lets the usual table sizes run on an ordinary laptop with room left for the rest of the computer. The "
    "limit is simplydata's own choice.",
    (), "P4", "gigabytes= takes a number of at least 0.001 (1 MB); the sentence names the size needed, what was to "
    "be made and the way out.", "starting value")

# Memory batch 2: the Python words that work on all pairs of rows check their working memory before they start
# (bytes measured for each word; the 2 GB of one word, sdata.use_memory_up_to), and two plain limits on time
_PY_MEMORY = ("The working memory is checked before it starts ({what}): above about {size} (2 GB for one word, or "
              "less when under 4 GB is free; simplydata's own limit) it is refused with a sentence that names "
              "the size and the way out{way}. The check never changes an answer.")
_PY_MEMORY_CHECKS = {
    "table.find_distances_between_rows": dict(what="the square table, about 24 bytes a cell, 80 for Yule",
                                              size="8,400 rows (4,800 for Yule)",
                                              way=", such as find_nearest_rows_to or add_clusters (k-means)"),
    "table.find_distances_to_rows_of": dict(what="the table of distances, about 24 bytes a cell",
                                            size="83 million cells (9,100 x 9,100 rows)",
                                            way=", such as find_nearest_rows_to"),
    "table.add_clusters": dict(what="hierarchical clustering, 24 bytes a pair of rows; show=\"tree fit\", 96",
                               size="12,000 rows (6,400 with the tree fit)", way=", such as test_method=\"k-means\""),
    "draw_cluster_tree": dict(what="the distances, the tree, the best leaf order and the cophenetic correlation, 64 "
                              "bytes a pair of rows", size="7,900 rows", way=""),
    "draw_heatmap": dict(what="cluster=True, 24 bytes a pair of rows or columns; with_numbers=True, 12,000 bytes a "
                         "square", size="12,000 rows, or 166,000 squares with numbers",
                         way=", such as leaving out with_numbers=True"),
    "table.fit_line test_method=\"theil-sen\"": dict(what="the slope of every pair of rows, 72 bytes a pair",
                                                    size="7,400 rows", way=", such as the least-squares line"),
    "table.find_trend_of": dict(what="Sen's slope keeps the slope of every pair of readings, 72 bytes a pair",
                                size="7,400 readings", way=", such as averages for each month"),
    "table.join_with": dict(what="keep=\"every combination\" makes every pair of rows, 24 bytes a cell",
                            size="83 million cells", way=""),
    "table.join_with where=": dict(what="every pair of rows with the columns of both tables, 24 bytes a cell",
                                   size="83 million cells",
                                   way=", such as using= and then keep_rows_where"),
    "table.add_missing_combinations_of": dict(what="the unique values of each column multiplied first, 48 bytes a "
                                              "cell of the new rows", size="42 million cells", way=""),
    "table.compare_distributions_for show=\"wasserstein distance\"": dict(
        what="with several columns, SciPy wasserstein_distance_nd, about 2,500 bytes a pair of values of the two "
        "largest groups", size="800,000 pairs of values", way=", such as one column at a time"),
    "table.find_correlation_between test_method=\"multiscale graph\"": dict(
        what="rows x rows tables, 160 bytes a cell", size="3,500 rows", way=", such as test_method=\"chatterjee xi\""),
    "sdata.find_sensitivity_of": dict(what="the Sobol' sample, about 24 bytes a point and name",
                                      size="how_many=2**21 with 4 names", way=""),
    "table.compare_shape_to": dict(what="SciPy goodness_of_fit draws all its samples at once, 96 bytes a value",
                                   size="20 million simulated values", way=", such as fewer samples="),
}
for _key, _words in _PY_MEMORY_CHECKS.items():
    _entry = BASIS[_key]
    BASIS[_key] = dataclasses.replace(_entry, checks=(_entry.checks.rstrip() + " "
                                                      + _PY_MEMORY.format(**_words)).strip())
# review of memory batch 2: two words whose time, not memory, grows fast get a note in the method sentence
for _key, _words in {
        "table.compare_distributions_for show=\"wasserstein distance\"": (
            "With several columns, from 250,000 pairs of values in the largest pair of groups the method sentence says "
            "that each pair of groups takes a minute or more (several minutes near the memory limit)."),
        "table.find_correlation_between test_method=\"multiscale graph\"": (
            "From 500 rows the method sentence says that the 1000 shuffles take minutes (about half an hour or more "
            "near the memory limit)."),
}.items():
    _entry = BASIS[_key]
    BASIS[_key] = dataclasses.replace(_entry, checks=_entry.checks.rstrip() + " " + _words)
_entry = BASIS["table.fit_line test_method=\"passing-bablok\""]
BASIS["table.fit_line test_method=\"passing-bablok\""] = dataclasses.replace(_entry, checks=(
    _entry.checks.rstrip() + " At most 10,000 rows: Passing-Bablok works on the slope between every two rows in R "
    "(mcr), about 50 million slopes at 10,000 rows, and R has no memory limit of its own inside Python; above that a "
    "sentence suggests keep_random_rows(10000, with_seed=1) or test_method=\"deming\" (simplydata's own limit).").strip())
_entry = BASIS["table.find_values_at"]
BASIS["table.find_values_at"] = dataclasses.replace(_entry, checks=(
    _entry.checks.rstrip() + " joined_by=\"smooth surface\" takes at most 5,000 known points: it solves one dense "
    "system of (points + 3) x (points + 3) numbers, whose time grows with the cube of the points (about 10 seconds at "
    "4,000 on a laptop); above that a sentence suggests joined_by=\"straight lines\" (simplydata's own "
    "limit).").strip())

# ---------------------------------------------------------------- matplotlib gallery, batches 1-2 (names approved by
# Manish 2026-11-29): the colour scale and the colour bar, contours, hill shading, lines and bands, the hat graph,
# error bars and spectra
BASIS["put_colour_bar_inside"] = _b(
    "A slim bar inside the chart, 0.035 of it wide and 0.4 of it high, at the place asked for (\"top right\" when "
    "none is given; matplotlib inset_axes with Figure.colorbar(cax=)); on the right its numbers face inwards.",
    "where= \"top left\", \"bottom right\", \"bottom left\", \"right\", \"left\", \"top\" or \"bottom\" (lying "
    "down); put_colour_bar_at_bottom() and the others keep it outside.",
    "Showing results: the map gets the room the bar took beside it, and a bar in an empty corner is read next to "
    "the colours it explains.", (), "P5", "where= is one of the eight places of put_legend_inside.",
    "starting value")
BASIS["shade_where"] = _b(
    "A light grey band (alpha 0.2) from the bottom to the top of the chart over every x where the condition holds, "
    "halfway to the neighbouring x on each side (to the x itself at the ends of the axis; matplotlib fill_between "
    "with transform= the x axis's own); an x shared by several rows is shaded when any of them holds.",
    "colour=; shade_between_x() for one stretch given by its ends.",
    "Showing results: a light band behind the data marks the stretches without hiding anything, as in "
    "shade_between_x(); shading halfway to the neighbours lets a single x show.", (), "P5",
    "The condition is checked as in keep_rows_where; a wrong column stops on your line.", "starting value")
BASIS["write_names_at_end_of_lines"] = _b(
    "Each group's name 6 points right of the last point of its line, in the line's colour; names closer than one "
    "line of text moved apart up and down; the legend taken away.",
    "colour= one colour for every name; leave the word out to keep the legend.",
    "Showing results: a name next to its line is read without going back and forth to a legend.", (), "P5",
    "Only after draw_lines(colour=a column).", "starting value")
BASIS["use_colour_scale colour_below="] = _b(
    "Numbers below the low end get the colour given instead of the end colour (matplotlib Colormap.with_extremes"
    "(under=)), and the colour bar ends in an arrow of that colour.",
    "colour_above= for the high end; leave it out to give them the end colour.",
    "Showing results: a colour of its own marks the numbers beyond the scale instead of hiding them in the end "
    "colour.", (), "P5", "A colour name matplotlib knows.", "convention")
BASIS["use_colour_scale colour_above="] = _b(
    "Numbers above the high end get the colour given (matplotlib Colormap.with_extremes(over=)), with an arrow of "
    "that colour at the top of the colour bar.",
    "colour_below= for the low end.",
    "Showing results: a colour of its own marks the numbers beyond the scale.", (), "P5",
    "A colour name matplotlib knows.", "convention")
BASIS["use_colour_scale colour_for_empty_cells="] = _b(
    "Empty cells drawn in the colour given (matplotlib Colormap.with_extremes(bad=)) instead of being left out.",
    "Leave it out: empty cells stay blank.",
    "Showing results: a missing value then shows as missing rather than as the background.", (), "P5",
    "A colour name matplotlib knows.", "convention")
BASIS["use_colour_scale stretch="] = _b(
    "stretch=\"square root\" is the power 0.5 (matplotlib PowerNorm(gamma=0.5)); a number is that power.",
    "log_scale=True for a log scale; steps= for bands.",
    "Showing results: a power below 1 gives more colours to the small numbers when a few large ones would take "
    "most of the scale; it cannot be joined with log_scale=, middle= or steps=, which bend the scale their own way.",
    (), "P5", "A power bigger than 0; not with log_scale=, middle= or steps=.", "convention")
BASIS["use_colour_scale log_scale="] = _b(
    "log_scale=\"both signs\": a log scale on both sides of 0 (matplotlib SymLogNorm, base 10), straight between "
    "-log_from and log_from, on the two-sided map \"blue to red\" going equally far below and above 0; without "
    "log_from= it starts at the smallest size above 0, rounded down to a power of 10, but never more than 6 powers "
    "of 10 below the biggest.",
    "log_scale=True for numbers all above 0; log_from= the size where the log part starts.",
    "Showing results: numbers spanning several powers of 10 on both sides of 0 keep their sign in the colour; a "
    "log part longer than 6 powers of 10 would spend most colours on sizes too small to matter.", (), "P5",
    "Not with middle= or steps=.", "starting value")
BASIS["use_colour_scale log_from="] = _b(
    "The size where the log part starts (matplotlib SymLogNorm linthresh=); the scale is straight between -log_from "
    "and log_from.",
    "Leave it out: found from the numbers (log_scale=\"both signs\").",
    "Showing results: the straight middle keeps the sizes near 0, where a log has no value, readable.", (), "P5",
    "Only with log_scale=\"both signs\"; a number bigger than 0.", "convention")
BASIS["draw_heatmap transparency="] = _b(
    "transparency= a column: each cell as see-through as its value says, 0 solid and 1 gone (matplotlib alpha = 1 - "
    "the value).",
    "transparency= a number for every cell alike.",
    "Showing results: uncertain cells fade, so the colour and its certainty are read together.", (), "P5",
    "The column's values from 0 to 1.", "starting value")
BASIS["draw_heatmap with_true_spacing="] = _b(
    "Each cell at its own x and y, its edges halfway between neighbouring centres and as far again at the ends "
    "(matplotlib pcolormesh(shading=\"nearest\")).",
    "Leave it out: the cells evenly spaced, one for each value (seaborn heatmap).",
    "Showing results: unevenly spaced numbers (depths, days) keep their distances.", (), "P5",
    "Numbers on x and y, with at least 2 values each.", "convention")
BASIS["draw_heatmap only_non_zero="] = _b(
    "The cells that are not 0 in one colour, the others blank (the rule of matplotlib spy(precision=0)); empty cells "
    "count as 0; no colour bar.",
    "Leave it out for the numbers in colour.",
    "Showing results: the pattern of a sparse grid (which cells are filled) is what is read, not the sizes.", (),
    "P5", "", "convention")
BASIS["draw_heatmap with_height_lines="] = _b(
    "Lines of equal height over the cells, through the cell centres, at 8 heights chosen by matplotlib (or the "
    "steps of use_colour_scale(steps=)), in the colour of the text (matplotlib contour).",
    "draw_contour() for the lines alone.",
    "Showing results: the lines show the shape where neighbouring colours are hard to tell apart.", (), "P5",
    "At least 2 rows and 2 columns of numbers.", "starting value")
BASIS["draw_heatmap light_from="] = _b(
    "light_from=\"top left\" (True): a light from the compass angle 315 degrees, 45 degrees high (matplotlib "
    "LightSource(azdeg=315, altdeg=45)), blended over the colours (blend_mode=\"overlay\").",
    "\"top\", \"left\" ... or a compass angle in degrees.",
    "Showing results: maps are lit from the top left by custom, and a light from below makes hills look like "
    "valleys.", (), "P5", "Every cell filled: light and shadow come from the slope between neighbours.",
    "convention")
BASIS["draw_contour with_numbers="] = _b(
    "The height of each line written on it (matplotlib clabel), in the colour of the text: on line maps unless "
    "with_numbers=False, on filled maps only when asked.",
    "with_decimals= the decimals written.",
    "Showing results: on a filled map the colour bar gives the heights, and numbers on every edge would crowd it.",
    (), "P5", "with_decimals= needs the numbers written.", "convention")
BASIS["draw_contour with_decimals="] = _b(
    "Each height written with that many decimals (clabel fmt=).",
    "Leave it out: matplotlib chooses.",
    "Showing results: as many decimals as the heights need, no more.", (), "P5",
    "A whole number from 0; not with with_numbers=False.", "starting value")
BASIS["draw_contour only_at="] = _b(
    "Only the heights given (matplotlib levels=); a single height gets no colour bar, since its number is on it.",
    "Leave it out for about 10 heights chosen by matplotlib.",
    "Showing results: one line (a limit, a cost of 0) is what is read, without the other heights.", (), "P5", "",
    "convention")
BASIS["draw_lines colour_changes_with="] = _b(
    "One line whose pieces take the colour of the average of their two ends (matplotlib LineCollection with array=), "
    "on the colour scale of use_colour_scale running from the lowest to the highest value at the points, with a "
    "colour bar; one point for each x, the average of its rows.",
    "use_colour_scale(steps=) to colour by thresholds; colour= for groups instead.",
    "Showing results: a third number is read along the line without a second chart.", (), "P5",
    "Not with colour=; at least 2 points.", "starting value")
BASIS["draw_lines dashed="] = _b(
    "Your own dash pattern, given as dash and gap lengths (dashed=[6, 2]), is matplotlib's linestyle=(0, (6, 2)); "
    "the lengths are in line widths, as matplotlib scales them by the width of the line.",
    "Leave it out for a solid line; dashed=True for matplotlib's own dashes.",
    "Showing results: a pattern of your own tells lines apart in black and white print.", (), "P5", "",
    "convention")
BASIS["draw_lines with_dots_every="] = _b(
    "A dot on every n-th point only (matplotlib plot(marker=\"o\", markevery=n), which seaborn lineplot passes on), "
    "starting with the first point.",
    "Leave it out for no dots; with_dots=True for a dot on every point.",
    "Showing results: on a long line, a dot at every point hides the line; a few dots still show where the "
    "values are.", (), "P5", "A whole number from 1.", "convention")
BASIS["draw_lines empty_cells="] = _b(
    "empty_cells=\"break the line\": the empty values kept as NaN, so the line stops at them and starts again "
    "after; the normal \"leave out\" joins the points on both sides (seaborn drops the rows).",
    "\"leave out\" (normal).",
    "Showing results: a gap shows that values are missing instead of a made-up straight line across them.", (),
    "P5", "", "convention")
BASIS["draw_area joined_by="] = _b(
    "joined_by=\"steps\": each value stays until the next x (matplotlib fill_between(step=\"post\") and "
    "drawstyle=\"steps-post\"), as draw_lines draws its steps.",
    "\"straight lines\" (normal); down_to= the level filled to.",
    "Showing results: counts per bin or per period hold until the next one, which steps show.", (), "P5", "",
    "convention")
BASIS["draw_area down_to="] = _b(
    "The area filled from the line to the level given instead of 0 (fill_between(y, level); matplotlib stairs "
    "baseline=).",
    "Leave it out: down to 0.",
    "Showing results: an area against a reference level shows how far above or below it the line is.", (), "P5",
    "Not with stacked=.", "convention")
BASIS["draw_area stacked="] = _b(
    "stacked=\"around the middle\" piles the groups evenly around 0 (matplotlib stackplot baseline=\"sym\"); "
    "\"stream\" around a wavy middle line that moves as little as it can (baseline=\"weighted_wiggle\", a "
    "streamgraph).",
    "stacked=True from 0; \"percent\" for shares of 100 %.",
    "Showing results: a streamgraph keeps each group's band as flat as it can, so changes in its thickness are "
    "seen; the total is then not read from an axis.", (), "P5", "", "convention")
BASIS["draw_band y="] = _b(
    "y= lays the band on its side: along y between a left and a right edge (matplotlib fill_betweenx), named on "
    "the y axis.",
    "x= (normal) for a band along x.",
    "Showing results: a profile with depth down the side reads as it is measured.", (), "P5",
    "The low edge never right of the high edge.", "convention")
BASIS["draw_bars drawn_as="] = _b(
    "drawn_as=\"hats\": the first group (in the order of the table) as bars 0.6 of the room wide and the second as "
    "an open box from the top of each bar to its own value (matplotlib bar twice, the second with bottom= the first "
    "values and fill=False), a hat graph as in the matplotlib gallery.",
    "\"bars\" (normal) for bars side by side.",
    "Showing results: the change from the first to the second group is read as the height of the hat, without "
    "subtracting.", (), "P5", "Exactly two groups in colour=; y= the values; not with error=, stacked= or "
    "sideways=.", "starting value")
BASIS["draw_error_bars column_x="] = _b(
    "Error bars along x from the column given (matplotlib xerr=), with column= those along y.",
    "Two columns for sizes below and above.",
    "Showing results: when x is measured with error too, its bars show it.", (), "P5",
    "A column of the table.", "convention")
BASIS["draw_error_bars column="] = _b(
    "column= two columns: the size below and the size above each point (matplotlib yerr=[below, above]).",
    "One column for the same size both ways.",
    "Showing results: an interval that is not symmetric (a ratio, a percent near 0) keeps its two sizes.", (),
    "P5", "Both columns in the table, with no negative sizes.", "convention")
BASIS["draw_error_bars every="] = _b(
    "A bar on every n-th point only, starting with the first (matplotlib errorevery=).",
    "Leave it out: a bar on every point.",
    "Showing results: on a dense line the bars would cover each other.", (), "P5", "A whole number from 1.",
    "convention")
BASIS["draw_error_bars with_arrow="] = _b(
    "with_arrow=\"down\": each value is only a limit, the true value at most this; the bar goes down from the point "
    "and ends in an arrow (matplotlib uplims=True); \"up\" is at least this (lolims=True); a column gives each row "
    "its own.",
    "Leave it out for ordinary error bars.",
    "Showing results: a value below a detection limit is shown as a limit, not as a measurement.", (), "P5",
    "\"down\", \"up\" or a column of them; a column needs column=.", "convention")
BASIS["draw_error_bars drawn_as="] = _b(
    "drawn_as=\"rectangles\": each error as a see-through rectangle (alpha 0.3) from x - the x error to x + the x "
    "error and y - the y error to y + the y error (a matplotlib PatchCollection of Rectangles), in its group's "
    "colour.",
    "\"bars\" (normal).",
    "Showing results: a box shows the region of both errors at once.", (), "P5",
    "Needs column= and column_x=; not with with_arrow=.", "starting value")
BASIS["table.find_spectrum_of show="] = _b(
    "show=\"angle\": the angle of each frequency of the one-sided Fourier transform of the readings as they are (no "
    "window, nothing taken away), in degrees from -180 to 180 (as matplotlib angle_spectrum(window=window_none), "
    "which gives radians); \"phase\" the same unwrapped (numpy unwrap).",
    "\"power\" (normal), \"decibels\" or \"amplitude\".",
    "Showing results: degrees are the unit people read; a window or a removed mean would change the angles.", (),
    "P5", "With test_method=\"periodogram\" and no window=.", "convention")
BASIS["draw_spectrum show="] = _b(
    "With two columns: show=\"coherence\" (\"follow each other\") by Welch's method (SciPy signal.coherence, as "
    "numbers.find_coherence_with): Hann window, pieces of 256 readings (or the readings / 4.5) overlapping by half, "
    "the mean of each piece taken away, from 0 to 1; \"cross power\" the size of SciPy signal.csd on a log scale. "
    "matplotlib cohere and csd draw the same kind of curve with their own defaults (pieces of 256 readings, no "
    "overlap, nothing taken away), so their numbers differ. With one column, \"angle\" and \"phase\" draw "
    "table.find_spectrum_of's angles.",
    "window= the readings in each piece.",
    "Showing results: the same pieces as find_coherence_with, so the chart and the numbers agree.", (), "P5",
    "Two different columns with at least 16 readings, evenly spaced.", "convention")
_ONE_BAR = ("Every chart gets the same ends on its colour scale (the lowest and highest number of them all; centred "
            "on 0 when each was), their own bars go and one bar is drawn for all, named as the first chart's bar; "
            "\"each row\" gives each row its own bar, \"each column\" each column (under it).")
for _word in ("sdata.put_in_rows_and_columns", "sdata.put_side_by_side", "sdata.put_one_above_other",
              "draw_one_chart_for_each_group_in"):
    BASIS[f"{_word} with_one_colour_bar="] = _b(
        _ONE_BAR, "Leave it out: each chart keeps its own scale and bar.",
        "Showing results: with one scale, one colour is one number on every chart, so the charts can be compared.",
        (), "P5", "Every chart with the same colour scale (and the same steps).", "starting value")

# matplotlib gallery batches 3-4 (approved by Manish 2026-11-29): the options of the chart types
BASIS["draw_boxes notched="] = _b(
    "notched=True: a notch round each median from the median minus to the median plus 1.57 times the box height "
    "over the square root of the number of values (matplotlib boxplot(notch=True) through seaborn; McGill, Tukey and "
    "Larsen 1978), made for comparing two medians; when the notches of two boxes do not overlap, "
    "that is evidence that their medians differ (roughly at the 5 % level, for two boxes).",
    "notched=False (normal) for plain boxes.",
    "Showing results: the notch shows how sure each median is, so two boxes can be compared by eye.", ("mcgill1978",),
    "P3", "True or False; not with median=, middle_half=, whisker_ends= (no values to work it out from).",
    "convention")
BASIS["draw_boxes with_average_mark="] = _b(
    "with_average_mark=True marks the average of each box with matplotlib's own mark for it (showmeans=True, a "
    "triangle), beside the median line.",
    "False (normal): the median line only.",
    "Showing results: a gap between the average and the median shows a skewed group.", (), "P5",
    "True or False; not with the summary-number boxes.", "convention")
BASIS["draw_boxes whiskers_reach="] = _b(
    "whiskers_reach= is matplotlib's whis=: a number of box heights (1.5, Tukey's rule, the normal), two percents "
    "such as [5, 95] (NumPy's linear percentiles), or \"all values\" (0 to 100); each whisker ends at the furthest "
    "value inside that reach, and values beyond it are drawn as lone dots.",
    "1.5 (normal); [5, 95] or [10, 90] for percentile whiskers; \"all values\" for no lone dots.",
    "Showing results: the reach of the whiskers says which values count as far away, and it differs between programs "
    "(Frigge, Hoaglin & Iglewicz 1989); the help names it.",
    ("frigge1989",), "P3", "A number above 0, two percents from low to high between 0 and 100, or \"all values\".",
    "convention")
BASIS["draw_boxes median=, middle_half=, whisker_ends="] = _b(
    "Boxes drawn from numbers already worked out, one row per box (matplotlib Axes.bxp): the median line, the box "
    "from middle_half=[low, high], the whiskers to whisker_ends=[low, high]; at the places 0, 1, 2 ... of the groups "
    "of x, 0.8 wide, as seaborn puts boxes (numbers in number order, words in the order they appear); no lone dots.",
    "draw_boxes(x=, y=) to work the numbers out from the values.",
    "Showing results: a published summary (five numbers per group) can be drawn without the raw values.", (), "P4",
    "All three options together; five numbers in each row, in order (whisker end <= box edge <= median <= box "
    "edge <= whisker end); one row per group; no y=, notched=, with_average_mark= or whiskers_reach=.",
    "starting value")
BASIS["draw_histogram back_to_back="] = _b(
    "back_to_back=True: the two groups of colour= counted in the same 10 bins over the range of all the values "
    "(NumPy histogram, as seaborn's common bins), the first group's bars upwards and the second's downwards from a "
    "line at 0, the y axis written without minus signs (a back-to-back histogram, the matplotlib gallery's "
    "bihistogram); the first group is the one listed first (numbers from small to big, words in the order they "
    "appear). show=\"percent\" is percent of the whole table (both groups together make 100 %, as seaborn's "
    "default); show=\"density\" works each group out on its own.",
    "back_to_back=False (normal): see-through histograms on top of each other; draw_violins(in_halves=True) for two "
    "groups as halves of a violin.",
    "Showing results: two distributions face each other on one scale without hiding each other.", (), "P5",
    "Exactly two groups in colour=; not with stacked=, cumulative=, drawn_as= or y=.", "starting value")
BASIS["draw_histogram weights="] = _b(
    "weights= a column: each row counts as many times as its number (seaborn histplot weights=), for a table that "
    "already holds counts.",
    "Leave it out to count each row once.",
    "Showing results: a table of counts gives the same histogram as the rows it stands for.", (), "P3",
    "A column of numbers, none below 0; not with y=.", "convention")
BASIS["draw_violins drawn_as="] = _b(
    "drawn_as=\"bars\": for each group a histogram laid on its side (matplotlib barh) and centred on the group's "
    "place, in 10 bins over the range of all the values; one scale for every group, the widest bar of all 0.8 of "
    "the room for a group, so the counts of the groups compare (the matplotlib gallery's \"Multiple histograms side "
    "by side\", which spaces the groups by their largest counts instead).",
    "Leave it out (normal) for violins (seaborn's kernel density).",
    "Showing results: the counts themselves are shown, with no smoothing to choose.", (), "P5",
    "y= numbers; colour= a colour or the x column; not with in_halves= or inside=.", "starting value")
BASIS["draw_violins inside="] = _b(
    "inside= what is drawn inside each violin: \"box\" (the small box, seaborn's inner=\"box\", the normal), "
    "\"quartile lines\" (inner=\"quart\": lines at the median and the two quartiles), \"dots\" (inner=\"point\": each "
    "value) or None (nothing).",
    "\"box\" (normal); \"quartile lines\" to read the quartiles; \"dots\" for small groups.",
    "Showing results: the box or the quartile lines give the summary the shape alone does not.", (), "P3",
    "One of the four values.", "convention")
BASIS["draw_polar drawn_as="] = _b(
    "drawn_as= on a round chart: \"dots\" (normal, scatter), \"lines\" (matplotlib plot(theta, r), joined in the "
    "order of the rows, one line per group with a legend) or \"bars\" (matplotlib bar from the centre out, one per "
    "row, each 0.8 of the smallest gap between two neighbouring angles wide, at most a quarter turn).",
    "\"dots\" (normal).",
    "Showing results: a cycle (hours, months, directions) drawn as a closed line or as bars reads as a shape.", (),
    "P5", "\"bars\" refuses two rows at the same angle, since their bars would hide each other.", "starting value")
BASIS["draw_pie break_down=, by="] = _b(
    "break_down= one slice, by= a column: the slice turned to face a bar on its right (its middle at 0 degrees) and "
    "standing out by 0.1 of the radius; the bar is the slice (2 high, the pie's diameter), one piece per group of "
    "by= as shares of the slice, the first group at the top, in shades of the slice's colour, with its share written "
    "on it; two lines join the slice's edges to the top and bottom of the bar (the matplotlib gallery's \"Bar of "
    "pie\", drawn on the pie's own chart).",
    "A second pie or bar chart of the rows of that slice.",
    "Showing results: one part of a whole is broken down without a second chart to match up.", (), "P5",
    "break_down= a label in labels=; by= another column; the two together; not with with_lines_to_names= or "
    "grouped_by=.", "starting value")
BASIS["draw_pie with_lines_to_names="] = _b(
    "with_lines_to_names=True: each name outside the pie, 1.35 to the side and 1.4 times as high as its slice's "
    "middle, with a leader line to the middle of the slice's edge (the matplotlib gallery's \"Labeling pie charts\", "
    "annotate with arrowstyle \"-\" and connectionstyle \"angle\"); the shares stay on the slices.",
    "False (normal): the names beside the slices.",
    "Showing results: names of small slices stay readable instead of running into each other.", (), "P5",
    "True or False; not with break_down= or grouped_by=.", "starting value")
BASIS["draw_pie grouped_by="] = _b(
    "grouped_by= a column of larger groups: two rings (the matplotlib gallery's \"Nested pie charts\"): inside, one "
    "slice per group (radius 0.7, its name in the middle of the ring; with hole= a ring too), outside, a ring 0.3 "
    "wide with each label beside its group, in lighter shades of the group's colour, with its share of the whole; "
    "groups in seaborn's order (numbers from small to big, words in the order they appear).",
    "A plain pie of the labels, or of the groups.",
    "Showing results: a part and the whole it belongs to are seen at once.", (), "P5",
    "Another column than labels=; hole= smaller than 0.7; not with break_down= or with_lines_to_names=.",
    "starting value")

# matplotlib gallery batches 3-4 (approved by Manish 2026-11-29): the axis lines, the legend, the third y-axis and the
# note across the chart
BASIS["put_axes_through_zero"] = _b(
    "The left axis line goes through 0 of the x-axis and the bottom line through 0 of the y-axis (matplotlib "
    "Spine.set_position(\"zero\")); the top and right lines go. with_arrows=True puts a \">\" and a \"^\" marker at "
    "the far ends, in the frame's colour, as the gallery's \"Centered spines with arrows\".",
    "Leave it out for the frame round the chart; hide_frame(\"top\", \"right\") hides sides without moving the others.",
    "Showing results: axes that cross at 0 are the picture of a function in school maths, so signs are read at a "
    "glance.", (), "P5", "Numbers on both axes, with 0 on each after the ranges are set; otherwise it stops.",
    "starting value")
BASIS["add_to_legend"] = _b(
    "One more legend entry after the groups: a short line (\"line\"), a round marker (\"dot\") or a filled square "
    "(\"box\") in the colour given, or the colour of the text (matplotlib Line2D or Patch handed to "
    "Axes.legend(handles=)); the legend keeps its name and place.",
    "drawn_as= \"dot\" or \"box\"; colour= any colour name.",
    "Showing results: a reference line or a source drawn without groups is named in the same legend as the groups.",
    (), "P5", "A colour name matplotlib knows; one of the three marks.", "starting value")
BASIS["add_third_y"] = _b(
    "A third y-axis right of the second, its line 0.2 of the chart's width beyond the chart (matplotlib Axes.twinx "
    "with Spine.set_position((\"axes\", 1.2)), as the gallery's \"Multiple y-axis with Spines\"); the column's "
    "average at each x, in a colour neither other axis uses; one legend for all three.",
    "drawn_as= \"bars\" or \"dots\"; colour= your own colour; labelled= the axis name.",
    "Showing results: each axis in the colour of its line tells which numbers belong to which line.", (), "P5",
    "Only after add_second_y; bars beside bars are refused.", "starting value")
BASIS["write_note across_chart="] = _b(
    "The note 4 times the font size, 0.3 of full colour, turned 30 degrees, in the middle of the plot area over the "
    "marks (matplotlib Axes.text with transform=Axes.transAxes), as the gallery's \"Text watermark\".",
    "Leave it out for a note at x, y or at where=; the angle and size of your own: chart.as_matplotlib().",
    "Showing results: big, faint and slanted, the mark is seen on every part of the chart without hiding the data.",
    (), "P5", "No place, arrow or frame with it.", "starting value")

# ---------------------------------------------------------------- matplotlib gallery, batches 5-6 (names approved by
# Manish 2026-11-29): 3D charts, triangle meshes, flow arrows, Sankey bands and specialty charts
BASIS["draw_contour_3d"] = _b(
    "Filled bands at their own height in the 3D box, 10 levels chosen by matplotlib (Axes3D.contourf; tricontourf "
    "on matplotlib's Delaunay triangles for scattered points), as draw_contour.",
    "filled=False (lines, Axes3D.contour); chart.use_colour_scale(steps=) for your own levels.",
    "Showing results: the same levels as the flat contour map, so the two charts agree.", (), "P3",
    "At least 3 points with x, y and z.", "convention")
BASIS['draw_contour_3d drawn_as="ribbons"'] = _b(
    "Each level line pulled out into a ribbon that reaches down (matplotlib contour(extend3d=True)).",
    "\"lines\" (normal).",
    "Showing results: the ribbons show at which height each line lies when seen from the side.", (), "P3",
    "Needs filled=False: matplotlib pulls out lines, not bands.", "convention")
BASIS["draw_sticks_3d"] = _b(
    "A stick from 0 up to each point with a dot on top and no base line (matplotlib Axes3D.stem, basefmt=\" \"), "
    "in the chart's first colour.",
    "colour= a column (one stem set per group) or one colour name; transparency=, thickness=.",
    "Showing results: the stick ties each point to its place on the floor, so its height reads clearly.", (), "P5",
    "", "starting value")
BASIS["draw_cubes_3d"] = _b(
    "A cube centred on each whole-number place (corners half-way between; matplotlib Axes3D.voxels with corner "
    "arrays), so the axes show the table's own numbers; edges a darker shade of the cube's colour.",
    "colour= a column of groups or numbers, or one colour name; drawn_as=\"outside faces\"; transparency=.",
    "Showing results: centring each cube on its number keeps a cube at 3 between 2.5 and 3.5, as a bar stands on "
    "its place.", (), "P5", "Whole numbers in x=, y= and z=; one row for each place; the memory of the grid is "
    "checked first.", "starting value")
BASIS["draw_flow_arrows"] = _b(
    "slope_of=: on a full grid the slope by NumPy gradient (central differences inside, one-sided at the edges), in "
    "the units of x and y; on scattered points the slope of matplotlib's CubicTriInterpolator (kind \"min_E\") at "
    "each point. The arrows are matplotlib quiver's, which scales their lengths to fit the chart.",
    "part_x= and part_y= (your own parts), or direction= and speed=; at_true_length=True; transparency=.",
    "Showing results: central differences are NumPy's standard slope of gridded values, and the cubic slope on "
    "triangles is the one of the matplotlib gallery's Trigradient example.", (), "P3",
    "One way to know the arrows: the parts, direction and speed, or slope_of=.", "convention")
BASIS["draw_flow_arrows direction="] = _b(
    "direction= in compass degrees, the way the flow goes (0 north, up; 90 east, right): the part along x is "
    "speed x sin(direction), along y speed x cos(direction).",
    "part_x= and part_y= for parts you have; wind given as where it comes from needs 180 added first.",
    "Showing results: an arrow points where the flow goes, as currents are given; meteorology gives wind as "
    "where it comes from, which the help says.", (), "P5", "Both direction= and speed=.", "starting value")
BASIS['draw_flow_arrows drawn_as="flow lines"'] = _b(
    "Lines that follow the flow (matplotlib streamplot, density=1.2, lines 1 point wide), on the points as they are "
    "when they make an evenly spaced grid, else on a 50 x 50 grid joined by straight-line interpolation (SciPy "
    "griddata).",
    "\"arrows\" (normal) or \"wind barbs\"; colour_changes_with=\"speed\".",
    "Showing results: streamplot needs an evenly spaced grid; linear interpolation adds no bumps of its own.", (),
    "P3", "Not with colour= a column.", "convention")
BASIS["draw_flow_arrows legend_arrow="] = _b(
    "A key arrow inside the bottom right corner (matplotlib quiverkey at 0.80, 0.04 of the chart), with its length "
    "and unit= written on its right.",
    "Leave it out: no key.",
    "Showing results: a key inside the chart is read next to the arrows it measures.", (), "P5",
    "Only with arrows (not wind barbs or flow lines); unit= needs legend_arrow=.", "starting value")
BASIS["draw_flow_arrows_3d"] = _b(
    "Each arrow as long as its parts in the units of the axes (matplotlib Axes3D.quiver, length=1, "
    "normalize=False), its head 0.3 of its length.",
    "Scale the parts in the table first (table.add_column) to make the arrows longer or shorter; colour= a column "
    "of groups or numbers (draw_dots_3d's rule), or one colour name; transparency=.",
    "Showing results: arrows at their true length can be measured against the axes.", (), "P5", "",
    "starting value")
BASIS["use_log_scale_z"] = _b(
    "matplotlib Axes3D.set_zscale(\"log\"), with the numbers written plainly (2, 20, 200) instead of \"2 x 10^1\"; "
    "matplotlib's own choice of which ticks get a number is kept.",
    "through_zero=True (\"symlog\").",
    "Showing results: plain numbers are read without decoding powers of ten, while the "
    "flat log axes keep matplotlib's own way of writing them.", (), "P5",
    "Every height above 0, or a plain message.", "starting value")
BASIS["draw_triangles_between_points"] = _b(
    "The Delaunay triangles of the points (matplotlib Triangulation), drawn as thin lines with a small dot at each "
    "point (triplot).",
    "triangles_from= your own triangles or two other columns; colour= to fill them; transparency=, thickness=.",
    "Showing results: Delaunay triangles avoid thin slivers, the same triangles as "
    "table.find_triangles_between_points.", (), "P3", "At least 3 points not on one line.", "convention")
BASIS["draw_triangles_between_points colour="] = _b(
    "Each triangle coloured by the average of its three corners (matplotlib tripcolor shading=\"flat\") on a scale "
    "from the smallest to the biggest value at the points, the edges drawn faintly over it.",
    "smoothed=True blends between the corners (shading=\"gouraud\"); colour= one colour name.",
    "Showing results: a scale over the points' own values lets the colour bar show the table's numbers.", (), "P5",
    "A column of numbers.", "starting value")
BASIS["draw_flow_bands"] = _b(
    "matplotlib's Sankey class: one piece for each place that gets bands and sends them on, joined to the place it "
    "gets its flow from (prior=, connect=); a start with one band out is a named band into a piece (else a piece "
    "itself), an end a named band out (or a piece of its own when a start with one band out also flows into it); "
    "the widest piece is 1 wide; the first band in and out goes straight on, the others from above and below; "
    "each piece in its own colour, 0.2 see-through.",
    "strength= the amounts (each row counts 1 without it); colour= one colour name, or a column with one value for "
    "each piece's place; transparency=.",
    "Showing results: matplotlib's Sankey diagrams join pieces one after the other, so a flow that splits and "
    "joins again, or a loop, is refused with a pointer to chart.as_matplotlib().", (), "P3",
    "Amounts of 0 or more; one place to start from; every band in the drawing, or a plain message.", "convention")
BASIS["draw_surface with_height_bands="] = _b(
    "Filled bands of equal height thrown onto the floor (at the lowest height) and, with \"walls\", onto the two "
    "walls seen behind the surface from the usual angle (the smallest x and the largest y): matplotlib contourf "
    "with zdir= and offset=, as the gallery's projected contours.",
    "\"floor\" (or True), \"walls\", \"floor and walls\"; with_height_lines= for lines.",
    "Showing results: on the walls the bands show the surface's shape seen from the side.", (), "P3",
    "Not with triangles_from= (needs a grid).", "convention")
BASIS['draw_surface as_wires="along x"'] = _b(
    "Only the lines that run along x, one for each y (matplotlib plot_wireframe ccount=0); \"along y\" the others "
    "(rcount=0).",
    "True (both ways).",
    "Showing results: lines one way only show a series of profiles, as the gallery's wire frame in one direction.",
    (), "P3", "", "convention")
BASIS["draw_contour smoothed="] = _b(
    "The points joined by Delaunay triangles, the thin triangles at the edge left out (circle ratio below 0.01, "
    "matplotlib TriAnalyzer.get_flat_tri_mask), each triangle cut into 64 (UniformTriRefiner subdiv=3) with curved "
    "values in between (CubicTriInterpolator kind \"min_E\"), as the gallery's smooth Delaunay example.",
    "smoothed=\"geom\" (kind \"geom\"); False (straight lines between the points).",
    "Showing results: few scattered points give jagged straight-line contours; the cubic refinement smooths them "
    "without moving the values at the points.", (), "P3", "The memory of the finer triangles is checked first.",
    "convention")
BASIS["draw_lines_3d with_band_between="] = _b(
    "A band between the first group's line and the second's, point by point (matplotlib Axes3D.fill_between), in "
    "the first group's colour, see-through (transparency 0.4 normally), behind the lines.",
    "transparency= for the band and lines.",
    "Showing results: a light band keeps both edges in view.", (), "P5",
    "colour= a column of exactly two groups, with the same number of rows.", "starting value")
BASIS["draw_lines_3d filled_down="] = _b(
    "Each line filled down to 0 (down_to= another height; matplotlib Axes3D.fill_between(x, y, z, x, y, level)), in "
    "its group's colour, see-through, behind the lines.",
    "down_to= the level filled to.",
    "Showing results: curves set one behind another read as a waterfall when each is filled down.", (), "P5", "",
    "starting value")
BASIS['draw_bars_3d drawn_as="flat bars"'] = _b(
    "One flat bar chart for each y, standing at that y (matplotlib Axes3D.bar with zdir=\"y\"), each in its own "
    "colour, bars 0.8 of the gap between places wide.",
    "\"bars\" (normal: boxes).",
    "Showing results: flat bars in rows hide each other less than boxes.", (), "P3",
    "One row for each place.", "convention")
BASIS["draw_bars_3d with_bins="] = _b(
    "Equal ranges from the smallest to the biggest value of x and of y (NumPy histogram2d), a bar as high as the "
    "count in each square, 0.8 of the square with a gap round it (matplotlib Axes3D.bar3d).",
    "with_bins= how many ranges each way; draw_hexagon_bins or draw_heatmap show the same counts flat.",
    "Showing results: equal ranges are NumPy's and matplotlib's standard bins.", (), "P3",
    "No z=: the count is the height.", "convention")
BASIS["draw_error_bars column_z="] = _b(
    "Error bars up and down from your column (two columns: below, above), in the dots' colours, with short caps "
    "(matplotlib Axes3D.errorbar zerr=).",
    "column_z= two columns for sizes that differ below and above.",
    "Showing results: the sizes you worked out are drawn as they are.", (), "P5",
    "After draw_dots_3d; not with column=, column_x=, every= or with_arrow=.", "starting value")
BASIS['draw_polar drawn_as="area"'] = _b(
    "Names in angle= get one spoke each, evenly spaced in the order they first appear, starting at the top and "
    "going round clockwise; each group's points are joined round in order of angle, closed and filled see-through "
    "(transparency 0.75) with the edge solid (matplotlib plot and fill on polar axes).",
    "\"dots\" (normal); numbers in angle= keep their own angles.",
    "Showing results: a radar chart is read from the top, clockwise; a see-through fill keeps the groups behind "
    "in view.", (), "P5", "Names in angle= take no full_turn= or degrees=.", "starting value")
BASIS['draw_heatmap drawn_as="squares by size"'] = _b(
    "A square for each number, its area in proportion to the size of the number (the biggest 0.95 of its cell), "
    "above 0 in the top end of the two-sided colour scale and below 0 in the bottom end; 0 draws nothing (a Hinton "
    "diagram, matplotlib Rectangle patches).",
    "\"cells\" (normal); chart.use_colour_scale(...) for the two colours.",
    "Showing results: area, not side, is in proportion to the number, so big numbers do not look bigger than they "
    "are.", (), "P5", "Takes no with_numbers=, cluster=, smoothed= or the other cell options.", "starting value")
BASIS["draw_heatmap in_rings="] = _b(
    "On polar axes the first y is the ring in the middle, each ring cut into as many equal segments as it has x "
    "values, starting at the top and going round clockwise (matplotlib Axes.bar with width= and bottom=, as the "
    "gallery's bullseye).",
    "Leave it out: square cells.",
    "Showing results: as the 17 segments of the heart's left ventricle are drawn.", (), "P3",
    "Needs x=, y= and value=.", "convention")
BASIS["draw_bars with_table_under="] = _b(
    "The numbers of the bars as a table under the chart (matplotlib Axes.table, loc=\"bottom\"), written as on a "
    "heat map (whole numbers as they are, others to 3 figures at most): one row for each colour group, one column "
    "for each place; the names along x move into the table and the legend goes.",
    "Leave it out: no table; write_numbers_on_bars() writes them on the bars.",
    "Showing results: the table gives the exact numbers next to the bars.", (), "P5",
    "Upright bars (no sideways= or drawn_as=\"hats\").", "starting value")

# ---- statsmodels batches 1 to 7 and their follow-ups (2026-12-03): the settings of the parent's own call, as the
# underneath entries in _underneath/statsmodels_batches.py name them; each is the parent's default or the setting
# its tests and R use, so results agree with the package named (we know of no study of them)
BASIS['table.compare_shape_to test_method="anderson-darling"'] = _b(
    "The Anderson-Darling test against a normal distribution whose average and standard deviation are estimated from "
    "the values, with its p-value from Stephens' formulas (statsmodels normal_ad, as R nortest::ad.test()).",
    "Leave test_method= out for the Shapiro-Wilk test.",
    "The test compares the whole shape and gives the far ends extra weight, so take it when it matters that very low "
    "or very high values fit. Stephens 1974 describes the form for an average and spread estimated from the data, "
    "and found tests of this kind competitive in power. The settings are those of statsmodels and R nortest.",
    ("stephens1974", "sm_normal_ad"), "P3", "", "convention")
BASIS['table.add_adjusted_p_value_column test_method="two-stage"'] = _b(
    "The two-stage false discovery rate of Benjamini, Krieger and Yekutieli at 0.05 (statsmodels "
    'fdrcorrection_twostage(method="bky"), its own default); R p.adjust() has no two-stage method.',
    "Leave test_method= out for Holm's method; \"benjamini-hochberg\" is the usual false discovery rate.",
    "The first stage estimates how many of the tests have no real effect, and the second uses that number to be less "
    "strict. Benjamini, Krieger & Yekutieli 2006 prove that it keeps the false discovery rate, and in their "
    "simulations it found more than the one-stage method. Take it when you expect many real effects among many "
    "tests; take Holm's method when even one false alarm matters.",
    ("benjamini2006", "sm_fdr_twostage"), "P3", "", "convention")
BASIS['table.find_correlation_between test_method="normal scores"'] = _b(
    "Pearson's r of the normal scores: each value's rank divided by n + 1, turned into the place it has on a bell "
    "curve (statsmodels corr_normal_scores). Rows with an empty cell in either column are left out first, as for the "
    "other correlations.",
    "Leave test_method= out for Pearson's r; \"spearman\" uses the ranks themselves.",
    "Only the order of the values counts, so a few far-out values pull it little, and any link that keeps going one "
    "way is seen (Boudt, Cornelissen & Croux 2012). Take it for skewed values; keep Pearson's r when the sizes "
    "themselves matter, because the scores leave them out.",
    ("boudt2012", "sm_corr_normal_scores"), "P3", "", "convention")
BASIS["table.add_previous_value_column rows_back="] = _b(
    "One column for each number in rows_back=, named back_1, back_2 ..., the same as one call for each (as pandas "
    "shift()); statsmodels lagmat gives the same values as one grid, with 0 where simplydata leaves a cell empty.",
    "Leave rows_back= out for the row just before.",
    "A model that uses the past often needs several earlier values at once. The first rows have no earlier row, so "
    "their cells stay empty: a 0 would read as a measurement.",
    ("sm_lagmat",), "P3", "", "convention")
BASIS['table.compare_shapes_of test_method="runs"'] = _b(
    "The Wald-Wolfowitz runs test of two groups (statsmodels runstest_2samp). With tied values across the groups "
    "statsmodels tries both orders of the ties and keeps the larger p-value; simplydata says so in a sentence "
    "instead of statsmodels' printed note.",
    "Leave test_method= out for the Kolmogorov-Smirnov test.",
    "All values are put in order and the test counts how often the group changes: few changes mean that the groups "
    "lie apart (Wald & Wolfowitz 1940). It looks for any kind of difference and names none. With many tied values "
    "the answer rests on how the ties are put in order, so take the Kolmogorov-Smirnov test then.",
    ("wald1940", "sm_runstest_2samp"), "P3", "", "convention")
BASIS['table.compare_each_pair_of based_on="percents" against='] = _b(
    "The against= group first, the others in sorted order: one row for each group against the control. Chi-square "
    "tests of each pair without continuity correction, adjusted by Holm's method (statsmodels "
    'proportions_chisquare_pairscontrol(multitest_method="holm"), as R prop.test(correct = FALSE) with '
    'p.adjust("holm")).',
    "Leave against= out to compare every pair.",
    "Comparing each group with the control only asks fewer questions than comparing all pairs, so the adjustment "
    "costs less. Holm's method is simplydata's own choice, the same as in its other pair words; statsmodels' own "
    "default is the Holm-Sidak method. Holm's method holds however the tests are linked with each other (Holm 1979).",
    ("holm1979", "sm_pairscontrol"), "P5", "", "starting value")
BASIS["table.check_steady_over_time a list of columns"] = _b(
    "The Engle-Granger test: the first column on the others, then a unit-root test of what is left, with a constant "
    '(statsmodels coint(trend="c")); around="straight line" adds a trend (trend="ct").',
    "One column name tests that column alone.",
    "Two series can each wander and still never drift far apart; this test asks whether they do (Engle & Granger "
    "1987), and Murray 1994 explains it with a drunk and her dog. The first column is the one explained, so another "
    "order of the columns can give another answer. The p-value is MacKinnon's (1994, with the tables of 2010), as "
    "coint reads it.",
    ("engle1987", "mackinnon1994", "mackinnon2010", "murray1994", "sm_coint"), "P3", "", "convention")
BASIS["table.find_correlation_between two lists"] = _b(
    "Canonical correlations, with rows left out when any of the columns is empty; the tests are Wilks' lambda F "
    "tests of statsmodels CanCorr.corr_test() (as R cancor() for the correlations).",
    "Two column names give one ordinary correlation.",
    "Take it when both sides are sets of columns, such as soil measures and plant measures: it finds the weighted "
    "sum of each list that go together most strongly (Hotelling 1936). These sums are chosen to fit the rows at "
    "hand, so with few rows for many columns the first correlation looks stronger than it would in new rows.",
    ("hotelling1936", "sm_cancorr"), "P3", "", "convention")
BASIS["table.explain a list of columns"] = _b(
    "One least-squares model for the columns together (statsmodels MultivariateLS), with Pillai's trace for each "
    'using= column (mv_test(), as R car::Manova() when there is no interaction).',
    "One column name gives the model of that column alone.",
    "It answers with one test whether a using= column matters for any of the outcomes, instead of one test for each "
    "outcome (Pillai 1955). The effects are the same as in separate models. It does not say which outcome differs: "
    "look at the model of each one for that.",
    ("pillai1955", "sm_mv_test"), "P3", "", "convention")
BASIS["table.explain split_gap_between="] = _b(
    "The two-fold Oaxaca-Blinder split with the pooled model as the reference (statsmodels OaxacaBlinder.two_fold(), "
    "its own default): the gap, the part the using= columns explain and the part they do not.",
    "Leave split_gap_between= out for the ordinary model, with the group as one of the using= columns.",
    "It splits the difference of two groups' averages into a part that goes with the using= columns and a rest "
    "(Oaxaca 1973; Blinder 1973). The rest is not proof of unequal treatment: everything that was not measured is in "
    "it too. Another reference model would give another split.",
    ("oaxaca1973", "blinder1973", "sm_oaxaca"), "P3", "", "convention")
BASIS["table.compare_forecasts_for two methods"] = _b(
    "The Diebold-Mariano test of the two methods' errors on the last 12 rows, squared errors, treated as one-step "
    "errors (R forecast::dm.test() defaults, h = 1); the 12 errors come from one forecast, 1 to 12 steps ahead, so "
    "they are linked and the p-value is too small.",
    "Leave the two methods out to compare all the usual ones by their errors, without a test; check_on_last= holds "
    "back more or fewer rows.",
    "It asks whether one method's errors are smaller than the other's by more than chance (Diebold & Mariano 1995; R "
    "uses the form of Harvey, Leybourne & Newbold 1997 for few errors). Twelve linked errors are little to go by, so "
    "read a small p-value as a hint that needs more held-back rows, not as proof.",
    ("diebold1995", "harvey1997", "r_dm_test"), "P3", "", "convention")
BASIS["table.explain repeats_every="] = _b(
    'A cyclic cubic spline (R mgcv, bs = "cc") whose ends are one cycle apart, starting half the smallest gap before '
    "the first value (for months numbered 1 to 12 that is 0.5 and 12.5), fitted by REML.",
    "Leave repeats_every= out and name the column in curve_for= for a curve that need not end where it began.",
    "Take it for a column that starts again, such as month of the year, hour of the day or wind direction: the curve "
    "ends at the height where it began. The half gap at the ends is simplydata's own choice; it keeps December as "
    "far from January as any two months. REML is used as for curve_for= (Wood 2011), where mgcv's own default is "
    "GCV.",
    ("wood2011", "r_mgcv_cc"), "P5", "", "starting value")
BASIS["table.compare_counts_to expected=a fitted distribution"] = _b(
    "One cell for each value that turns up, the first and the last holding the tails. One degree of freedom less for "
    "each fitted parameter (SciPy chisquare(ddof=)).",
    "expected= as a list of shares, for counts you expect beforehand.",
    "A distribution fitted to the same data always lies closer to them than one named beforehand, so each fitted "
    "parameter takes one degree of freedom away. One cell for each value is simplydata's own choice; R "
    "fitdistrplus::gofstat() (Delignette-Muller & Dutang 2015) joins values into wider cells by a rule of its own, "
    "so its answer can differ. Few expected counts in a cell make the p-value rough.",
    ("delignette2015", "scipy_chisquare"), "P5", "", "starting value")
BASIS["table.check_model_of sorted_by="] = _b(
    "With sorted_by= the rows are put in that order and the time-order tests are added: Breusch-Godfrey with "
    "rows_back= lags (statsmodels acorr_breusch_godfrey, as R lmtest::bgtest()), acorr_lm, ARCH, OLS-CUSUM and "
    "Hansen's test.",
    "Leave sorted_by= out when the rows have no order; without rows_back= statsmodels chooses how many rows back to "
    "look.",
    "Rows measured one after another are often alike, and the model's standard errors are then wrong. Breusch 1978 "
    "and Godfrey 1978 look for links several rows back, Engle 1982 for a spread that changes with time, and "
    "OLS-CUSUM (Ploberger & Krämer 1992) and Hansen 1992 for effects that do not stay the same. Without a real order "
    "of the rows these tests mean nothing.",
    ("breusch1978", "godfrey1978", "engle1982", "ploberger1992", "hansen1992", "sm_bg"), "P3", "", "convention")
BASIS['table.check_model_of show="numbers" (Rainbow, Goldfeld-Quandt, Harvey-Collier)'] = _b(
    "statsmodels' own settings, rows in table order: the Rainbow test's middle half starts at ceil(n/4) + 1 (R "
    "lmtest::raintest(center =) gives the same) and Goldfeld-Quandt splits at the middle, its p-value as R "
    "lmtest::gqtest() (statsmodels 0.15 takes its two degrees of freedom the wrong way round, so its own p-value "
    "differs when the number of rows is odd). The Harvey-Collier test is R lmtest::harvtest(); without R the same test is worked out from statsmodels' recursive residuals (a one-sample "
    "t-test of all n - k of them, k the number of model values). statsmodels 0.15 linear_harvey_collier() leaves out "
    "the first 3 whatever k is, so its answer is the same as R's only for a model with exactly 3 values.",
    "With sorted_by= the rows are put in that order first.",
    "Three questions about rows in an order: does the line fit the middle rows better than all rows (Utts 1982), is "
    "the spread larger in the second half (Goldfeld & Quandt 1965), and do the errors drift to one side (Harvey & "
    "Collier 1977)? They mean something only when the order of the rows does.",
    ("utts1982", "goldfeld1965", "harvey1977", "sm_rainbow", "sm_harvey_collier", "r_harvtest"), "P3",
    "Without sorted_by=, a flag of one of these three gets a note that it reads the rows in table order, so the "
    "flag may come from how the table is sorted; on a table sorted by group it can mean the rows of a group are "
    "alike, and the note points to grouped_by= (statistics book, chapter 9).", "convention")
BASIS['table.explain robust_errors="in time order"'] = _b(
    'Newey-West errors with Bartlett weights in table order (statsmodels cov_type="HAC", as R sandwich::NeweyWest(m, '
    "lag = , prewhite = FALSE, adjust = FALSE)), looking back floor(4 (n / 100)^(2/9)) rows unless rows_back= gives "
    "the number.",
    "Leave robust_errors= out for the model's own errors; robust_errors=True allows for unequal spread only.",
    "Take it when rows next to each other in time are alike: the effects stay the same and only their errors change "
    "(Newey & West 1987). The number of rows back is statsmodels' rule, after Newey & West 1994, whose simulations "
    "still found the error rate off at times; short series need care.",
    ("neweywest1987", "neweywest1994", "sm_cov_hac"), "P3", "", "convention")
BASIS['table.explain robust_errors=["a", "b"]'] = _b(
    "Two-way cluster-robust errors: rows may be alike when they share a value of the first column, and also when "
    'they share a value of the second, such as country and year (statsmodels cov_type="cluster" with two group '
    "columns, as R sandwich::vcovCL(cluster = ~ a + b)).",
    "One column name for rows alike in one way.",
    "Take it when rows are alike in two ways and neither group sits inside the other (Cameron, Gelbach & Miller "
    "2011). The effects do not change, only their errors. The method counts on many groups in both columns; with few "
    "groups the errors come out too small.",
    ("cameron2011", "sm_cov_cluster_2groups"), "P3", "", "convention")
BASIS['table.explain robust_errors=["a", "in time order"]'] = _b(
    "Newey-West errors within each group of the first column, rows in table order (statsmodels "
    'cov_type="hac-panel").',
    'robust_errors="in time order" for one series; one column name for rows alike in any way within a group.',
    "Take it for several series in one table, such as sales by day in each of several shops: rows close in time "
    "within a group may be alike (Newey & West 1987), and the groups are taken as separate from each other. When all "
    "groups feel the same events in the same week, that last point does not hold.",
    ("neweywest1987", "sm_cov_nw_panel"), "P3", "", "convention")
BASIS['table.compare_models test_method="j"'] = _b(
    "Davidson and MacKinnon's J test both ways; the row compared asks whether the against= model adds to the using= "
    "model (statsmodels compare_j, as R lmtest::jtest()).",
    "Leave test_method= out when one model has all the columns of the other; a list of models in using= gives an AIC "
    "table.",
    "Take it when neither model holds all the columns of the other, so the usual F test does not fit. It gives one "
    "model the other's predictions as an extra column and asks whether they help (Davidson & MacKinnon 1981). Both "
    "models can fail, or neither; the test then names no winner.",
    ("davidson1981", "sm_compare_j"), "P3", "", "convention")
BASIS['table.compare_models test_method="cox"'] = _b(
    "Cox's test both ways (statsmodels compare_cox, as R lmtest::coxtest()); test_method=\"combined model\" is the "
    "encompassing test (compare_encompassing, as R lmtest::encomptest()).",
    '"j" or "combined model"; leave test_method= out when one model has all the columns of the other.',
    "Like the J test it is for two models of which neither holds all the columns of the other. It asks whether one "
    "model can account for how well the other fits (Pesaran 1974); the combined model puts the columns of both "
    "together and tests what the other adds (Mizon & Richard 1986). The tests can disagree, so choose one before you "
    "look.",
    ("pesaran1974", "mizon1986", "sm_compare_cox"), "P3", "", "convention")
BASIS['table.forecast trend="automatic", season="automatic"'] = _b(
    'R forecast::ets chooses the form (errors, trend, season) by AICc, model = "ZZZ", its own default.',
    'Leave them out for Holt-Winters; trend=False or season="multiplied" to name the form yourself.',
    "Take it when you do not know which kind of trend or season the series has: ets fits the forms and keeps the one "
    "with the smallest AICc (Hyndman et al. 2008; Hyndman & Khandakar 2008). Name the form yourself when you know "
    "it, or when the series is too short to tell the forms apart.",
    ("hyndman2008", "hyndman2008auto", "r_ets"), "P3", "", "convention")
BASIS['table.forecast test_method="season removed first"'] = _b(
    "STL with s.window = 7 takes the season out, ets chooses the form for what is left, and the season is put back "
    "(R forecast::stlf(s.window = 7)).",
    "Leave test_method= out for Holt-Winters, which carries the season inside the model.",
    "Take it for a season that slowly changes its shape, or one with many steps, such as weeks in a year: STL lets "
    "the season change from year to year (Cleveland et al. 1990), and the forecast repeats its last cycle. The 7 is "
    "simplydata's own choice, the same as in add_trend_and_season(); stlf's own default starts at 11 (forecast "
    "9.1.0).",
    ("cleveland1990", "r_stlf"), "P5", "", "starting value")
BASIS["table.forecast using="] = _b(
    "ARIMA with the using= columns as regressors, fitted by maximum likelihood (R forecast::Arima(xreg =, method = "
    '"ML")), as statsmodels SARIMAX(exog=).',
    "Leave using= out to forecast from the series alone.",
    "Take it when another column helps to explain the series and its coming values are known or planned, such as "
    "price or holidays; ARIMA looks after the links in time that are left (Durbin & Koopman 2012). When the coming "
    "values of using= are guesses themselves, the interval is too narrow, because it takes them as sure.",
    ("durbin2012", "r_arima", "sm_sarimax"), "P3", "", "convention")
BASIS["table.forecast a list of columns"] = _b(
    "A vector autoregression with a constant and rows_back= past values of every column (statsmodels "
    "VAR(...).fit(rows_back)).",
    'rows_back="automatic" chooses the number by AIC; wander_together=True for series that wander but stay close to '
    "each other.",
    "Take it for a few steady series that act on each other: each one is forecast from the past of all (Lütkepohl "
    "2005). Every added column or row back adds many numbers to estimate, so keep both small.",
    ("lutkepohl2005", "sm_var"), "P3", "", "convention")
BASIS['table.forecast show="what helps predict"'] = _b(
    'The F test of the Granger test with rows_back= lags (statsmodels grangercausalitytests, "ssr_ftest", as R '
    "lmtest::grangertest()); the columns should be steady over time.",
    "Leave show= out for the forecast itself.",
    "It asks whether the past of one column improves the forecast of another beyond that column's own past (Granger "
    "1969). That is not proof of a cause: a third column can drive both.",
    ("granger1969", "sm_granger"), "P3", "", "convention")
BASIS['table.check_steady_over_time test_method="one break"'] = _b(
    'The Zivot-Andrews test with one break in the level (statsmodels zivot_andrews(regression="c"); around="straight '
    'line" is "ct"), the rows back by AIC.',
    "Leave test_method= out for the ADF and KPSS tests read together.",
    "One lasting jump can make a steady series look as if it wanders. This test allows for one jump and lets the "
    "data say where it is, instead of a date you pick after seeing the series (Zivot & Andrews 1992). It is made for "
    "one jump, not for several.",
    ("zivot1992", "sm_zivot_andrews"), "P3", "", "convention")
BASIS['table.check_steady_over_time test_method="range", "leybourne"'] = _b(
    '"leybourne": the Leybourne-McCabe test of a steady series around a level (statsmodels '
    'leybourne(regression="c")); "range": the range unit-root test (statsmodels range_unit_root_test).',
    "Leave test_method= out for the ADF and KPSS tests read together.",
    'Leybourne & McCabe 1994 start from "steady", as KPSS does, and describe the links between neighbouring rows by '
    "a model of past values. The range test (Aparicio, Escribano & Sipols 2006) counts how often a new highest or "
    "lowest value comes, so taking logs does not change it and jumps disturb it little. Take them as a second "
    "opinion, chosen beforehand.",
    ("leybourne1994", "aparicio2006", "sm_leybourne", "sm_range_unit_root"), "P3", "", "convention")
BASIS["table.explain sorted_by=, rows_back="] = _b(
    "An autoregressive distributed lag model with rows_back= past values of the column and of each using= column, "
    "and a constant (statsmodels ARDL).",
    "rows_back=\"automatic\" chooses the numbers by AIC (ardl_select_order; statsmodels' own choice is BIC, which "
    "keeps no more rows back and often fewer). Leave both out for a model that takes no notice of time.",
    "Take it when an effect needs time to show and lasts for some rows. Pesaran & Shin 1999 show that its long-run "
    "effects can be trusted whether the using= columns are steady or wander. It needs rows at even steps in time.",
    ("pesaran1999", "sm_ardl"), "P3", "", "convention")
BASIS['table.explain show="long run"'] = _b(
    "The error-correction form of the ARDL model and its long-run relation (statsmodels UECM.from_ardl, ci_params), "
    "with the bounds test of case 3, a constant and no trend, as in the model itself (bounds_test(case=3)).",
    "Leave show= out for the effects row by row.",
    "It tells two things apart: where the columns settle in the long run, and how fast they go back there. The "
    "bounds test asks whether there is such a long-run link without first deciding which columns wander (Pesaran, "
    "Shin & Smith 2001); a value between its two bounds gives no answer.",
    ("pesaran2001", "sm_bounds_test"), "P3", "", "convention")
BASIS['table.add_rolling_column show="slope"'] = _b(
    "The least-squares slope of from_column= on with_column= in each window of 3 rows unless window= says otherwise, "
    "empty until the window is full (statsmodels RollingOLS; weight_of_each_row= RollingWLS).",
    'window= more rows; show="correlation" for how close the link is; add_running_column(show="slope") for all rows '
    "so far.",
    "It shows whether the link between two columns changes along the rows. The 3 is the window of every "
    "add_rolling_column() and simplydata's own choice: it is very few for a line, because one odd value turns the "
    "slope, so give a longer window.",
    ("sm_rolling_ols",), "P5", "", "starting value")
BASIS['table.add_running_column show="slope"'] = _b(
    "The least-squares slope of the rows so far (statsmodels RecursiveLS), empty for the first rows that cannot give "
    "one.",
    'add_rolling_column(show="slope") for a window that moves.',
    "It shows how the slope settles as rows come in; statsmodels brings it up to date row by row (Durbin & Koopman "
    "2012). Every new row counts less than the one before, so a change late in the table hardly shows: take the "
    "rolling slope for that.",
    ("durbin2012", "sm_recursive_ls"), "P3", "", "convention")
BASIS['table.explain outcome="positive numbers or zero"'] = _b(
    "The Tweedie family with spread_power=1.5 and a log link (as R statmod::tweedie(var.power = 1.5, link.power = "
    "0)); spread_power= sets the power. The dispersion comes from the Pearson chi-square and the p-values from the t "
    "distribution, as R summary.glm().",
    'spread_power= any number between 1 and 2; outcome="positive numbers" (Gamma) when there are no zeros.',
    "Take it for amounts that are often exactly 0 and otherwise positive and skewed, such as daily rain or insurance "
    "claims: a power between 1 and 2 allows exact zeros (Jørgensen 1987; Dunn & Smyth 2005). The 1.5 is simplydata's "
    "own choice, the middle of that range; we know of no rule that fixes it, so try another power and see whether "
    "your answer holds.",
    ("jorgensen1987", "dunn2005", "sm_tweedie"), "P5", "", "starting value")
BASIS['table.explain outcome="positive numbers with a long tail"'] = _b(
    "The inverse Gaussian family with a log link, so effects multiply the average (R glm(family = "
    'inverse.gaussian(link = "log"))).',
    'link="inverse squared", the default link of statsmodels and R; outcome="positive numbers" for the Gamma family.',
    "Its spread grows with the cube of the average, faster than the Gamma family's square (McCullagh & Nelder 1989), "
    "so take it when large averages come with very large values. The log link is simplydata's own choice: it keeps "
    'every average above 0 and its effects read as "times as much".',
    ("mccullagh1989", "sm_inverse_gaussian"), "P5", "", "starting value")
BASIS['table.explain link="cauchit"'] = _b(
    'The Cauchy link (statsmodels links.Cauchy(), as R binomial(link = "cauchit")).',
    "Leave link= out for logistic regression.",
    "Its curve comes near 0 and 1 very slowly, so a few rows with an answer that the model finds nearly impossible "
    "pull the effects less than in logistic regression (Koenker & Yoon 2009). The price is that its effects are not "
    "odds ratios and are hard to put into words. Take it to see whether a few such rows drive the logistic answer.",
    ("sm_link_cauchy", "koenker2009"), "P3", "", "convention")
BASIS['table.explain link="log-log"'] = _b(
    "The log-log link, -log(-log(p)) (statsmodels links.LogLog(); R has no log-log link of its own, so R checks it "
    "as glm on 1 - y with the cloglog link).",
    'Leave link= out for logistic regression; link="cloglog" is its mirror image.',
    "Its curve leaves 0 quickly and comes near 1 slowly, where the logistic curve is the same at both ends. Take it "
    "when you have a reason to expect that shape. We know of no source that recommends it in general, and its "
    "effects are not odds ratios.",
    ("sm_link_loglog",), "P3", "", "convention")
BASIS['table.explain outcome="counts with any spread"'] = _b(
    "Generalised Poisson regression with p=1 (statsmodels GeneralizedPoisson, its own default; GP-1, as R VGAM "
    "genpoisson1). The fit goes by BFGS, then by Newton's method from there, as for every count model of explain().",
    'outcome="counts" (Poisson) or "counts that vary a lot" (negative binomial).',
    "The Poisson model takes the spread as equal to the average, and the negative binomial only allows more. The "
    "generalised Poisson distribution (Consul & Jain 1973) allows less as well as more (Consul & Famoye 1992; Famoye "
    "1993), so take it above all for counts that vary less than Poisson expects.",
    ("consul1973", "consul1992", "famoye1993", "sm_generalized_poisson"), "P3", "", "convention")
BASIS["table.explain spread_power="] = _b(
    "spread_power=2, the usual negative binomial (NB2, as R MASS::glm.nb()): the extra spread grows with the square "
    "of the average. spread_power=1 is NB1, where it grows in step with the average (statsmodels "
    "NegativeBinomialP(p=1)). The fit goes by BFGS, then by Newton's method from there, as for every count model of "
    "explain().",
    "spread_power=1 for NB1, or another power.",
    "Cameron & Trivedi 1986 set the two forms side by side, and Greene 2008 the form with any power. They weigh "
    "large counts differently: NB1 gives them more say in the effects. Neither is right for all data, so compare the "
    "AIC of the two when the spread of large counts matters to you.",
    ("cameron1986", "greene2008", "sm_negbin_p"), "P3", "", "convention")
BASIS['table.explain outcome="counts above zero"'] = _b(
    "Zero-truncated Poisson regression, for counts that cannot be 0 (statsmodels TruncatedLFPoisson(truncation=0), "
    "as R VGAM pospoisson). The fit goes by BFGS, then by Newton's method from there, as for every count model of "
    "explain().",
    'outcome="counts above zero that vary a lot" when they vary more than Poisson; outcome="counts" when 0 can '
    "occur.",
    "Take it when a row is only there because something was counted, such as days in hospital of patients who were "
    "admitted. An ordinary Poisson model expects some zeros and so gets the averages wrong. Counts that vary more "
    "than Poisson give biased effects here (Grogger & Carson 1991).",
    ("grogger1991", "sm_trunc_poisson"), "P3", "", "convention")
BASIS['table.explain outcome="counts above zero that vary a lot"'] = _b(
    "Zero-truncated negative binomial regression (statsmodels TruncatedLFNegativeBinomialP, NB2, as R VGAM "
    "posnegbinomial). The fit goes by BFGS, then by Newton's method from there, as for every count model of "
    "explain().",
    'outcome="counts above zero" for the Poisson form.',
    "Take it for counts that cannot be 0 and vary more than Poisson allows. In the simulations of Grogger & Carson "
    "1991, leaving out that extra spread gave biased effects when zeros were cut off, so here it matters more than "
    "in ordinary counts.",
    ("grogger1991", "sm_trunc_negbin"), "P3", "", "convention")
BASIS['table.explain outcome="counts with many zeros and any spread"'] = _b(
    "Zero-inflated generalised Poisson regression with p=1 and a logistic zero part (statsmodels "
    "ZeroInflatedGeneralizedPoisson(p=1)); zero_part_using= names the zero part's columns. The fit goes by BFGS, "
    "then by Newton's method from there, as for every count model of explain().",
    'outcome="counts with many zeros that vary a lot" for the negative binomial form.',
    "Take it when some rows could never have a count, beside rows that just happened to have none (Lambert 1992), "
    "and the counts vary less or more than Poisson allows (Famoye & Singh 2006). Many zeros alone are no reason: a "
    "wide spread gives them too. The p=1 is simplydata's own choice, the same as for \"counts with any spread\"; "
    "statsmodels has p=2.",
    ("famoye2006", "lambert1992", "sm_zigp"), "P5", "", "starting value")
BASIS['table.explain matched_by= with outcome="counts"'] = _b(
    "Conditional Poisson regression: each group of matched_by= is compared only with itself (statsmodels "
    "ConditionalPoisson, Newton's method; the same effects as R glm(family = poisson) with one level for each "
    "group).",
    "grouped_by= for a mixed model, which also compares the groups with each other.",
    "Everything that stays the same within a group falls out, measured or not (Hausman, Hall & Griliches 1984). So a "
    "column that never changes within a group gets no effect, and a group with only zeros tells nothing. Armstrong, "
    "Gasparrini & Tobias 2014 describe it for daily counts and the weather, where it saves estimating a number for "
    "every group.",
    ("hausman1984", "armstrong2014", "sm_conditional_poisson"), "P3", "", "convention")
BASIS["table.find_correlation_between giving_outliers_less_weight="] = _b(
    "The minimum covariance determinant (MCD) estimate with statsmodels' defaults (statsmodels "
    "robust.covariance.CovDetMCD().fit(None), the shape of R robustbase::covMcd()).",
    "\"MM\", \"S\" or \"M\"; leave the option out for Pearson's r.",
    "A few rows far from the rest can make a correlation or hide one. The MCD rests on the half of the rows that lie "
    "closest together, so it stands up to many bad rows (Rousseeuw 1984 for the idea); Hubert, Rousseeuw & Verdonck "
    "2012 find that half without random starts, so the answer is the same every time. Without outliers it is less "
    "exact than Pearson's r. Show both and look at the rows that make them differ.",
    ("rousseeuw1984", "hubert2012", "sm_cov_det_mcd"), "P3", "", "convention")
BASIS['table.find_correlation_between giving_outliers_less_weight="MM"'] = _b(
    "The MM-estimate of the covariance with statsmodels' defaults (statsmodels robust.covariance.CovDetMM); \"S\" is "
    'CovDetS and "M" CovM.',
    "True for the MCD estimate; leave the option out for Pearson's r.",
    "It starts from an estimate that stands up to many bad rows (S) and then lets more rows count, so without "
    "outliers it loses less than the MCD (Tatsuoka & Tyler 2000 for the MM form; Hubert et al. 2015 for the start "
    'without random numbers). "M" is for a few mild outliers only.',
    ("hubert2015", "tatsuoka2000", "sm_cov_det_mm"), "P3", "", "convention")
BASIS['table.explain giving_outliers_less_weight="MM"'] = _b(
    "The MM-estimator with statsmodels' defaults, an S-estimate to start and then Tukey's biweight at 95 % "
    "efficiency (statsmodels RLMDetSMM, the method of R robustbase::lmrob()).",
    "True for Huber's estimator; \"S\" for the first step alone.",
    "Huber's estimator (the usual one of this option) is pulled by rows with unusual values in the using= columns. "
    "The MM-estimator stands up to those too, and still loses little when the data are clean (Yohai 1987). Take it "
    "when such rows are in the table and you cannot show that they are mistakes.",
    ("yohai1987", "sm_rlm_det_smm"), "P3", "", "convention")
BASIS['table.explain giving_outliers_less_weight="S"'] = _b(
    "The S-estimator with half the rows plus one in each start (statsmodels RLMDetS().fit(h=)).",
    "\"MM\", which goes on from here; True for Huber's estimator.",
    "It stands up to bad rows in nearly half of the table (Rousseeuw & Yohai 1984), but it wastes much of the "
    'information in clean rows. It is the first step of "MM", so take "MM" for results you report. statsmodels uses '
    "fixed starts and R lmrob random ones (Salibian-Barrera & Yohai 2006), so the two agree to about 3 digits.",
    ("rousseeuwyohai1984", "salibian2006", "sm_rlm_det_s"), "P3", "", "convention")
BASIS['table.find_summary_of show="huber scale"'] = _b(
    "Huber's proposal 2 for the average and the spread together (statsmodels robust.scale.huber with c = 1.5, as R "
    "MASS::hubers()).",
    'show="median absolute deviation" for the spread that stands up to the most bad values.',
    "Values more than 1.5 spreads from the middle are pulled in to that distance, so a few far-out values change the "
    "answer little, and clean values are used nearly in full (Huber 1964; Venables & Ripley 2002). With many bad "
    "values the median absolute deviation is safer.",
    ("huber1964", "venables2002", "sm_huber_scale"), "P3", "", "convention")
BASIS["table.fit_distribution_to a list of columns"] = _b(
    "A smooth density of the columns together, with a normal-reference bandwidth for each column (statsmodels "
    'KDEMultivariate(bw="normal_reference"), its own default); smoothness= gives them.',
    "smoothness= your own bandwidths.",
    "Take it to see how two or three columns lie together without naming a distribution. The normal-reference rule "
    "is quick and made for bell-shaped data (Silverman 1986); it can smooth two separate peaks into one, so try a "
    "smaller smoothness= too. With more columns the rows soon lie too far apart for it.",
    ("silverman1986", "sm_kde_multivariate"), "P3", "", "convention")
BASIS["table.fit_distribution_to given="] = _b(
    "The density of one column at given values of another, with normal-reference bandwidths (statsmodels "
    'KDEMultivariateConditional, bw="normal_reference").',
    "smoothness= your own bandwidths; leave given= out for the density of the column itself.",
    "Take it when not only the average but the whole shape changes with another column. Hall, Racine & Li 2004 "
    "recommend cross-validation for the bandwidths, which can also find that a column does not matter; simplydata "
    "uses the quick rule that statsmodels names as the default, so check the picture with another smoothness=.",
    ("hall2004", "sm_kde_conditional"), "P3", "", "convention")
BASIS['table.fit_distribution_to window_shape="gamma"'] = _b(
    "Chen's gamma kernel with the bandwidth smoothness= (statsmodels pdf_kernel_asym and cdf_kernel_asym, "
    'kernel_type="gamma"), so values below 0 get no density.',
    "Leave window_shape= out for the bell-shaped kernel.",
    "Take it for values that cannot be below 0 and lie close to it, such as waiting times: the usual curve runs over "
    "the edge at 0 and is too low just above it (Chen 2000). statsmodels has no rule for this bandwidth, so you must "
    "give smoothness= yourself; try more than one.",
    ("chen2000", "sm_kernel_asym"), "P3", "", "convention")
BASIS['table.add_smoothed_column test_method="kernel"'] = _b(
    "Local linear kernel regression with the bandwidth by least-squares cross-validation, statsmodels KernelReg's "
    "defaults.",
    'Leave test_method= out for a moving average; "loess" or "lowess" for a local line with a width you set.',
    'It fits a straight line round each place and lets the data choose how wide "round" is (Racine & Li 2004; Li & '
    "Racine 2004). Take it when you have no width in mind. It is slow with many rows, and when neighbouring readings "
    "are alike in their errors the chosen width is too small and the curve follows the noise.",
    ("racine2004", "li2004", "sm_kernel_reg"), "P3", "", "convention")
BASIS['table.compare_spreads_of against="no links"'] = _b(
    "The likelihood-ratio test of a diagonal covariance matrix (statsmodels test_cov_diagonal, as R "
    "psych::cortest.bartlett()).",
    'against="same spread and no links", or a list of lists for blocks.',
    "It asks whether the columns are linked with each other at all (Rencher & Christensen 2012). Take it before a "
    "search for hidden factors: with no links there is nothing to find. With many rows it finds even weak links, so "
    "a small p-value does not say that factors are worth looking for. It counts on bell-shaped columns.",
    ("rencher2012", "sm_test_cov_diagonal"), "P3", "", "convention")
BASIS['table.compare_spreads_of against="same spread and no links"'] = _b(
    "The test of a spherical covariance matrix (statsmodels test_cov_spherical; the statistic of R mauchly.test(), "
    "whose p-value adds Box's second-order term).",
    'against="no links" when the spreads may differ.',
    "It asks two things at once: do all columns have the same spread, and are they free of links (Mauchly 1940)? The "
    "factor in front of the statistic, which brings it closer to the chi-square distribution, is of the kind "
    "Bartlett 1954 lists. A small p-value does not say which of the two fails. It counts on bell-shaped columns.",
    ("mauchly1940", "bartlett1954", "sm_test_cov_spherical"), "P3", "", "convention")
BASIS["table.compare_spreads_of against= a list of lists"] = _b(
    "The columns put in the order of the blocks, then the test of a block-diagonal covariance matrix (statsmodels "
    "test_cov_blockdiagonal); a grid is test_cov.",
    'against="no links" when no column may be linked with another.',
    "It asks whether sets of columns, such as blood values and answers to questions, are free of links between the "
    "sets, while columns within a set may be linked (Rencher & Christensen 2012). It counts on bell-shaped columns.",
    ("rencher2012", "sm_test_cov_blockdiagonal"), "P3", "", "convention")
BASIS["table.compare_average_to a list of columns"] = _b(
    "Hotelling's test of several averages at once (statsmodels test_mvmean, as R DescTools::HotellingsT2Test()). The "
    "interval of each average is on its own (statsmodels confint_mvmean, as R t.test()); interval= sets their level.",
    "One column name for the one-sample t-test.",
    "One test for several averages keeps one chance of a false alarm and takes the links between the columns into "
    "account, which a t-test for each column does not (Hotelling 1931). It does not say which average differs. The "
    "intervals are for one average at a time and are not adjusted.",
    ("hotelling1931", "sm_test_mvmean"), "P3", "", "convention")
BASIS["table.compare_percent_to same_within="] = _b(
    "Two one-sided exact binomial tests at percent= minus and plus same_within= (statsmodels binom_tost), with the "
    "90 % exact interval that goes with them.",
    'p_value_by="formula" for the z-tests; leave same_within= out to test for a difference.',
    "Take it to show that a percent is close enough to a target: a large p-value of the usual test does not show "
    "that. Two one-sided tests are the standard way (Schuirmann 1987). The exact form holds with any number of rows, "
    "but it needs more of them than the z-tests.",
    ("schuirmann1987", "sm_binom_tost"), "P3", "", "convention")
BASIS['table.compare_percent_to same_within= with p_value_by="formula"'] = _b(
    'Two one-sided z-tests with the variance at each margin (statsmodels proportions_ztost(prop_var="limits")), with '
    "the 90 % Wilson interval.",
    "Leave p_value_by= out for the exact tests.",
    "Quicker than the exact tests and close to them with many rows; do not use it with few. The variance at the "
    "margins is simplydata's own choice, because each of the two tests (Schuirmann 1987) asks about the percent at "
    "its margin; statsmodels' own default takes the variance at the percent of the data.",
    ("schuirmann1987", "sm_proportions_ztost"), "P5", "", "starting value")
BASIS['table.compare_percent_to p_value_by="formula"'] = _b(
    "The z-test with the variance at the percent tested (statsmodels proportions_ztest(prop_var=0.5) when "
    "percent=50), the same p-value as R prop.test(correct = FALSE).",
    "Leave p_value_by= out for the exact test.",
    "Quicker than the exact test and close to it with many rows; do not use it with few. The variance is taken at "
    "the percent tested because the p-value asks what would happen if that percent were true. This is simplydata's "
    "own choice: statsmodels' own default takes the variance at the percent of the data, and R's own default adds a "
    "continuity correction.",
    ("sm_proportions_ztest",), "P5", "", "starting value")
BASIS["table.compare_averages_of same_within= (3 groups)"] = _b(
    "Wellek's equivalence test of 3 or more averages, the margin in standard deviations, with Welch's ANOVA "
    '(statsmodels equivalence_oneway(use_var="unequal", margin_type="wellek")); test_method="anova" uses equal '
    "spreads.",
    "Leave same_within= out to test for a difference.",
    "Take it to show that several averages lie close together, which a large p-value of an ANOVA does not show "
    "(Wellek 2010). Jan & Shieh 2019 found the error rate of the Welch form accurate for many patterns of spreads. A "
    "margin in standard deviations is simplydata's own choice, because it is easier to set; statsmodels' own default "
    "is Cohen's f squared.",
    ("wellek2010", "jan2019", "sm_equivalence_oneway"), "P5", "", "starting value")
BASIS["table.compare_spreads_of same_within="] = _b(
    "The equivalence test of the spreads (statsmodels equivalence_scale_oneway with its own defaults: the distances "
    "from each group's median, Brown and Forsythe's ANOVA), the margin given as Wellek's psi and turned into Cohen's "
    "f squared by wellek_to_f2.",
    "Leave same_within= out to test for a difference.",
    "Take it to show that the spreads of the groups lie close together; a large p-value of Levene's test does not "
    "show that (Wellek 2010). Brown & Forsythe 1974 found the distances from the median reliable without a bell "
    "shape. The margin has the same scale as that of compare_averages_of(), but it speaks of these distances, not of "
    "the values, so it is hard to judge: set it before you look.",
    ("wellek2010", "brown1974", "sm_equivalence_scale_oneway"), "P3", "", "convention")
BASIS['sdata.find_how_many_needed for_test="compare_percent_to"'] = _b(
    "The first whole number whose power (statsmodels power_binom_tost) reaches power=, because statsmodels has no "
    'solver for this power; test_method="z" uses power_ztost_prop.',
    'test_method="z" for the quick formula, when you will use compare_percent_to(p_value_by="formula").',
    "The number belongs to the exact test that compare_percent_to(same_within=) uses. The power of an exact test "
    "goes up and down a little as rows are added, so a slightly larger number can fall just below power=. Taking the "
    "first number is simplydata's own rule; add some rows to be safe.",
    ("sm_power_binom_tost",), "P5", "", "starting value")
BASIS["sdata.find_how_many_needed rates="] = _b(
    "The power of the test of the ratio of two rates (statsmodels power_poisson_ratio_2indep(value=1)), two-sided "
    "unless sides=1, and the first whole number whose power reaches power=.",
    "extra_spread= when the counts vary more than Poisson; sides=1.",
    "Take it to plan a study that counts events over time, such as falls in a year (Zhu 2017). It counts on Poisson "
    "counts, whose spread equals their average; real counts often vary more and then need more rows. Two-sided is "
    "simplydata's own choice, as everywhere in its planning words; statsmodels' own default here is one-sided.",
    ("zhu2017", "sm_power_poisson_ratio"), "P5", "", "starting value")
BASIS["sdata.find_how_many_needed extra_spread="] = _b(
    "Negative binomial counts with the dispersion extra_spread= (statsmodels power_negbin_ratio_2indep), and the "
    "first whole number whose power reaches power=.",
    "Leave extra_spread= out for Poisson counts.",
    "Take it when counts vary more than Poisson allows; leaving that out makes the study too small (Zhu & Lakkis "
    "2014 for the formula). The answer rests on extra_spread=, so take it from an earlier study and try a larger one "
    "as well.",
    ("zhu2014", "sm_power_negbin_ratio"), "P3", "", "convention")
BASIS["sdata.find_chance_of_finding same_within= (3 groups)"] = _b(
    "The power of Wellek's equivalence test of several averages, all the values together (statsmodels "
    "power_equivalence_oneway(margin_type=\"wellek\")); effect_size= is Cohen's f of the true differences, 0 by "
    "default.",
    "effect_size= a small true difference; leave same_within= out for the test of a difference.",
    "It belongs to compare_averages_of(same_within=) for 3 or more groups (Wellek 2010), so the margin is given the "
    "same way, in standard deviations; that is simplydata's own choice, and statsmodels' own default is Cohen's f "
    "squared. A true difference of 0 is the most hopeful case: give a small effect_size= to see how much is lost.",
    ("wellek2010", "sm_power_equivalence_oneway"), "P5", "", "starting value")
BASIS['sdata.find_how_many_needed test_method="cohen\'s h"'] = _b(
    "Cohen's h, the difference of the two percents on the arcsine scale, and the normal (z) power (statsmodels "
    "NormalIndPower, as R pwr::pwr.2p.test()).",
    "Leave test_method= out for the formula with the two percents themselves.",
    "On this scale the same h is about as hard to find near 0 or 100 % as near 50 % (Cohen 1988). Take it to repeat "
    "a plan made with R pwr or to work from a published h; the usual formula speaks of the percents themselves and "
    "is easier to explain.",
    ("cohen1988", "sm_normal_ind_power"), "P3", "", "convention")
BASIS['sdata.find_chance_of_finding test_method="z"'] = _b(
    "The power of the z-test with a known spread (statsmodels NormalIndPower, as R pwr.norm.test()); one sample and "
    "before and after use ratio=0.",
    "Leave test_method= out for the t-test.",
    "Only for a spread you know beforehand, such as that of a well-tested instrument (Cohen 1988). When the spread "
    "comes from the sample itself, the t-test is the right one, and the z power is a little too high, most of all "
    "with few rows.",
    ("cohen1988", "sm_normal_ind_power"), "P3", "", "convention")
BASIS['table.explain robust_errors= with link="cauchit"'] = _b(
    'The HC0 sandwich of statsmodels GLM (fit(cov_type="HC0")); a column gives cluster-robust errors; for HC1 to HC3 '
    "simplydata says that statsmodels does not have them for this model.",
    "Leave robust_errors= out for the model's own errors; a column name for rows that belong together.",
    "Sandwich errors hold even when the model gets the spread wrong (White 1980). HC0 is the only kind statsmodels "
    "has for these models; it makes no allowance for a small sample, so with few rows its errors come out too small.",
    ("white1980", "sm_glm_fit"), "P3", "", "convention")
BASIS['table.explain within_groups="each pair its own"'] = _b(
    "Each pair of positions in a group its own correlation, the position of each row in its group in table order "
    "(statsmodels cov_struct=Unstructured() with time=). Robust (sandwich) standard errors and the scale without a "
    "degrees-of-freedom correction, as R geepack.",
    'within_groups="alike" (one correlation for all pairs), "in time order" or "independent".',
    "Take it for many groups with few rows each, measured at the same few times: 5 positions already need 10 "
    "correlations. A wrong pattern does not spoil the effects, only their sharpness (Liang & Zeger 1986), so with "
    "few groups a simpler pattern is safer.",
    ("liang1986", "sm_unstructured"), "P3", "", "convention")
BASIS['table.explain within_groups="by gap in time"'] = _b(
    "One correlation for each gap between rows of a group, up to rows_back= rows apart and 0 further (statsmodels "
    "cov_struct=Stationary(max_lag=, grid=True)); rows_back= is 1 unless given.",
    'within_groups="in time order" (the correlation shrinks with the gap by one rule) or "each pair its own".',
    "Take it when only rows close in time are alike and the steps are even; a pattern with correlations up to a "
    "fixed gap is one of those of Liang & Zeger 1986. Gaps are counted in rows. That is simplydata's own choice "
    "(grid=True): statsmodels 0.15 still uses grid=False unless asked, and says that this will change.",
    ("liang1986", "sm_stationary"), "P5", "", "starting value")
BASIS['table.explain grouped_by= a list with effects="for the whole population"'] = _b(
    "GEE with groups inside groups, such as classes inside schools (statsmodels cov_struct=Nested() with dep_data= "
    "the inner groups); its variance parts are fit measures.",
    "One column in grouped_by= for one level; leave effects= out for a mixed model.",
    "Take it when rows are alike in two steps, more within the inner group than within the outer one, and you want "
    "effects for the whole population. A wrong pattern does not spoil the effects (Liang & Zeger 1986), so the gain "
    "is sharper estimates only. The outer groups must be many.",
    ("liang1986", "sm_nested"), "P3", "", "convention")
BASIS['table.explain outcome="ordered groups" with grouped_by='] = _b(
    "Ordinal GEE with one global odds ratio between rows of the same group (statsmodels OrdinalGEE with "
    "GlobalOddsRatio(\"ordinal\")); the cut-points are given on R polr's scale, statsmodels' intercepts with the "
    "other sign.",
    'within_groups="independent" for no link between the rows; leave grouped_by= out when every row stands alone.',
    "Take it for ordered answers, such as none, mild and severe, asked more than once of the same person. A "
    "correlation does not fit such answers well; an odds ratio does (Heagerty & Zeger 1996). One odds ratio for all "
    "pairs of rows keeps the model small, but it is rough when some rows are closer than others.",
    ("heagerty1996", "sm_ordinal_gee", "sm_global_odds_ratio"), "P3", "", "convention")
BASIS['table.explain outcome="ordered groups" with within_groups="independent"'] = _b(
    "Ordinal GEE with independence (statsmodels OrdinalGEE with OrdinalIndependence()): the estimates of R "
    "MASS::polr with robust standard errors.",
    "Leave within_groups= out for one global odds ratio between rows of a group.",
    "The effects are those of the ordinary model for ordered groups, and the robust errors allow for rows of a group "
    "being alike (Liang & Zeger 1986). It is the simplest form and the easiest to fit; when rows of a group are much "
    "alike, the odds-ratio form can give sharper effects.",
    ("liang1986", "sm_ordinal_gee", "sm_ordinal_independence"), "P3", "", "convention")
BASIS["table.find_likely_values_below_limit_of"] = _b(
    "Regression on order statistics with a lognormal model, the values given back in statsmodels' own order, not put "
    "back into the rows (statsmodels impute_ros, the same values as R NADA::ros); with too few measured values each "
    "value below a limit is half its limit, as statsmodels does.",
    "Leave the values below the limit as they are, or keep them out of the summaries.",
    'Take it for the average or spread of a column with values such as "below 0.5". Helsel & Cohn 1988 found methods '
    "of this kind much better than putting in the limit or part of it, and safer than maximum likelihood when the "
    "distribution is not known. The filled-in values are for summaries of the column; they say nothing about a "
    "single row. The printout names Helsel's book (2005; second edition 2011), as statsmodels does; R NADA::ros is "
    "described in Lee & Helsel 2005.",
    ("helsel2005", "helsel1988", "lee2005", "helsel2011", "sm_impute_ros"), "P3", "", "convention")
BASIS["table.add_predicted_column effects="] = _b(
    "The fitted values of explain()'s GEE with within_groups=\"alike\" (statsmodels GEE with an exchangeable working "
    'correlation); show="residuals" gives resid_response.',
    "Leave effects= out for the predictions of a mixed model.",
    "These predictions are averages for the whole population at the row's values: rows of different groups with the "
    "same values get the same number (Liang & Zeger 1986). Take the mixed model when you want a prediction for one "
    "known group.",
    ("liang1986", "sm_gee_fittedvalues"), "P3", "", "convention")
BASIS["table.compare_models effects="] = _b(
    "The generalised score test of the smaller GEE against the bigger (statsmodels GEE.compare_score_test()); GEE "
    "has no likelihood, so there is no AIC or BIC.",
    "Leave effects= out to compare mixed models by their likelihood.",
    "GEE has no likelihood, so the usual tests of two models do not fit; the score test needs only the smaller model "
    "(Boos 1992). In the simulations of Guo et al. 2005 it was too careful with few groups, while the Wald test gave "
    "too many false alarms.",
    ("boos1992", "guo2005", "sm_gee_score_test"), "P3", "", "convention")

# statsmodels batches 1 to 7 (references added 2026-12-04): each DOI looked up in Crossref (pages as Crossref
# gives them; only the first page where Crossref has no last page), each documentation page fetched
REFERENCES.update({
    "benjamini2006": _ref("Benjamini et al. 2006", "Benjamini Y, Krieger AM, Yekutieli D (2006). Adaptive linear step-up procedures that control the false discovery rate. Biometrika 93(3):491-507.", doi="10.1093/biomet/93.3.491"),
    "boudt2012": _ref("Boudt et al. 2012", "Boudt K, Cornelissen J, Croux C (2012). The Gaussian rank correlation estimator: robustness properties. Statistics and Computing 22:471-483.", doi="10.1007/s11222-011-9237-0"),
    "engle1987": _ref("Engle & Granger 1987", "Engle RF, Granger CWJ (1987). Co-Integration and Error Correction: Representation, Estimation, and Testing. Econometrica 55(2):251-276.", doi="10.2307/1913236"),
    "hotelling1936": _ref("Hotelling 1936", "Hotelling H (1936). Relations between two sets of variates. Biometrika 28(3-4):321-377.", doi="10.1093/biomet/28.3-4.321"),
    "pillai1955": _ref("Pillai 1955", "Pillai KCS (1955). Some New Test Criteria in Multivariate Analysis. The Annals of Mathematical Statistics 26(1):117-121.", doi="10.1214/aoms/1177728599"),
    "oaxaca1973": _ref("Oaxaca 1973", "Oaxaca R (1973). Male-Female Wage Differentials in Urban Labor Markets. International Economic Review 14(3):693-709.", doi="10.2307/2525981"),
    "blinder1973": _ref("Blinder 1973", "Blinder AS (1973). Wage Discrimination: Reduced Form and Structural Estimates. The Journal of Human Resources 8(4):436-455.", doi="10.2307/144855"),
    "diebold1995": _ref("Diebold & Mariano 1995", "Diebold FX, Mariano RS (1995). Comparing Predictive Accuracy. Journal of Business & Economic Statistics 13(3):253-263.", doi="10.1080/07350015.1995.10524599"),
    "harvey1997": _ref("Harvey et al. 1997", "Harvey D, Leybourne S, Newbold P (1997). Testing the equality of prediction mean squared errors. International Journal of Forecasting 13(2):281-291.", doi="10.1016/S0169-2070(96)00719-4"),
    "breusch1978": _ref("Breusch 1978", "Breusch TS (1978). Testing for autocorrelation in dynamic linear models. Australian Economic Papers 17:334-355.", doi="10.1111/j.1467-8454.1978.tb00635.x"),
    "godfrey1978": _ref("Godfrey 1978", "Godfrey LG (1978). Testing Against General Autoregressive and Moving Average Error Models when the Regressors Include Lagged Dependent Variables. Econometrica 46(6):1293-1301.", doi="10.2307/1913829"),
    "engle1982": _ref("Engle 1982", "Engle RF (1982). Autoregressive Conditional Heteroscedasticity with Estimates of the Variance of United Kingdom Inflation. Econometrica 50(4):987-1007.", doi="10.2307/1912773"),
    "ploberger1992": _ref("Ploberger & Krämer 1992", "Ploberger W, Krämer W (1992). The Cusum Test with OLS Residuals. Econometrica 60:271-285.", doi="10.2307/2951597"),
    "hansen1992": _ref("Hansen 1992", "Hansen BE (1992). Testing for parameter instability in linear models. Journal of Policy Modeling 14:517-533.", doi="10.1016/0161-8938(92)90019-9"),
    "utts1982": _ref("Utts 1982", "Utts JM (1982). The rainbow test for lack of fit in regression. Communications in Statistics - Theory and Methods 11:2801-2815.", doi="10.1080/03610928208828423"),
    "goldfeld1965": _ref("Goldfeld & Quandt 1965", "Goldfeld SM, Quandt RE (1965). Some Tests for Homoscedasticity. Journal of the American Statistical Association 60:539-547.", doi="10.1080/01621459.1965.10480811"),
    "harvey1977": _ref("Harvey & Collier 1977", "Harvey AC, Collier P (1977). Testing for functional misspecification in regression analysis. Journal of Econometrics 6:103-119.", doi="10.1016/0304-4076(77)90057-4"),
    "neweywest1987": _ref("Newey & West 1987", "Newey WK, West KD (1987). A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. Econometrica 55(3):703-708.", doi="10.2307/1913610"),
    "neweywest1994": _ref("Newey & West 1994", "Newey WK, West KD (1994). Automatic Lag Selection in Covariance Matrix "
                          "Estimation. The Review of Economic Studies 61(4):631-653.", doi="10.2307/2297912"),
    "cameron2011": _ref("Cameron et al. 2011", "Cameron AC, Gelbach JB, Miller DL (2011). Robust Inference With Multiway Clustering. Journal of Business & Economic Statistics 29:238-249.", doi="10.1198/jbes.2010.07136"),
    "davidson1981": _ref("Davidson & MacKinnon 1981", "Davidson R, MacKinnon JG (1981). Several Tests for Model Specification in the Presence of Alternative Hypotheses. Econometrica 49(3):781-793.", doi="10.2307/1911522"),
    "pesaran1974": _ref("Pesaran 1974", "Pesaran MH (1974). On the General Problem of Model Selection. The Review of Economic Studies 41(2):153-171.", doi="10.2307/2296710"),
    "mizon1986": _ref("Mizon & Richard 1986", "Mizon GE, Richard JF (1986). The Encompassing Principle and its Application to Testing Non-Nested Hypotheses. Econometrica 54(3):657-678.", doi="10.2307/1911313"),
    "durbin2012": _ref("Durbin & Koopman 2012", "Durbin J, Koopman SJ (2012). Time Series Analysis by State Space Methods (2nd ed.). Oxford University Press, Oxford.", doi="10.1093/acprof:oso/9780199641178.001.0001"),
    "lutkepohl2005": _ref("Lütkepohl 2005", "Lütkepohl H (2005). New Introduction to Multiple Time Series Analysis. Springer, Berlin, Heidelberg.", doi="10.1007/978-3-540-27752-1"),
    "granger1969": _ref("Granger 1969", "Granger CWJ (1969). Investigating Causal Relations by Econometric Models and Cross-spectral Methods. Econometrica 37(3):424-438.", doi="10.2307/1912791"),
    "zivot1992": _ref("Zivot & Andrews 1992", "Zivot E, Andrews DWK (1992). Further Evidence on the Great Crash, the Oil-Price Shock, and the Unit-Root Hypothesis. Journal of Business & Economic Statistics 10(3):251-270.", doi="10.1080/07350015.1992.10509904"),
    "leybourne1994": _ref("Leybourne & McCabe 1994", "Leybourne SJ, McCabe BPM (1994). A Consistent Test for a Unit Root. Journal of Business & Economic Statistics 12(2):157-166.", doi="10.1080/07350015.1994.10510004"),
    "aparicio2006": _ref("Aparicio et al. 2006", "Aparicio F, Escribano A, Sipols AE (2006). Range Unit-Root (RUR) Tests: Robust against Nonlinearities, Error Distributions, Structural Breaks and Outliers. Journal of Time Series Analysis 27(4):545-576.", doi="10.1111/j.1467-9892.2006.00474.x"),
    "pesaran1999": _ref("Pesaran & Shin 1999", "Pesaran MH, Shin Y (1999). An Autoregressive Distributed-Lag Modelling Approach to Cointegration Analysis. In: Strøm S (ed.), Econometrics and Economic Theory in the 20th Century: The Ragnar Frisch Centennial Symposium. Cambridge University Press, Cambridge, 371-413.", doi="10.1017/CCOL521633230.011"),
    "pesaran2001": _ref("Pesaran et al. 2001", "Pesaran MH, Shin Y, Smith RJ (2001). Bounds testing approaches to the analysis of level relationships. Journal of Applied Econometrics 16(3):289-326.", doi="10.1002/jae.616"),
    "jorgensen1987": _ref("Jørgensen 1987", "Jørgensen B (1987). Exponential Dispersion Models. Journal of the Royal Statistical Society Series B: Statistical Methodology 49(2):127-145.", doi="10.1111/j.2517-6161.1987.tb01685.x"),
    "dunn2005": _ref("Dunn & Smyth 2005", "Dunn PK, Smyth GK (2005). Series evaluation of Tweedie exponential dispersion model densities. Statistics and Computing 15(4):267-280.", doi="10.1007/s11222-005-4070-y"),
    "consul1973": _ref("Consul & Jain 1973", "Consul PC, Jain GC (1973). A Generalization of the Poisson Distribution. Technometrics 15(4):791-799.", doi="10.1080/00401706.1973.10489112"),
    "famoye1993": _ref("Famoye 1993", "Famoye F (1993). Restricted generalized poisson regression model. Communications in Statistics - Theory and Methods 22(5):1335-1354.", doi="10.1080/03610929308831089"),
    "cameron1986": _ref("Cameron & Trivedi 1986", "Cameron AC, Trivedi PK (1986). Econometric models based on count data. Comparisons and applications of some estimators and tests. Journal of Applied Econometrics 1:29-53.", doi="10.1002/jae.3950010104"),
    "greene2008": _ref("Greene 2008", "Greene W (2008). Functional forms for the negative binomial model for count data. Economics Letters 99:585-590.", doi="10.1016/j.econlet.2007.10.015"),
    "grogger1991": _ref("Grogger & Carson 1991", "Grogger JT, Carson RT (1991). Models for truncated counts. Journal of Applied Econometrics 6(3):225-238.", doi="10.1002/jae.3950060302"),
    "famoye2006": _ref("Famoye & Singh 2006", "Famoye F, Singh KP (2006). Zero-inflated generalized Poisson regression model with an application to domestic violence data. Journal of Data Science 4(1):117-130.", doi="10.6339/jds.2006.04(1).257"),
    "hausman1984": _ref("Hausman et al. 1984", "Hausman J, Hall BH, Griliches Z (1984). Econometric models for count data with an application to the patents-R & D relationship. Econometrica 52(4):909-938.", doi="10.2307/1911191"),
    "rousseeuw1984": _ref("Rousseeuw 1984", "Rousseeuw PJ (1984). Least median of squares regression. Journal of the American Statistical Association 79:871-880.", doi="10.1080/01621459.1984.10477105"),
    "hubert2012": _ref("Hubert et al. 2012", "Hubert M, Rousseeuw PJ, Verdonck T (2012). A deterministic algorithm for robust location and scatter. Journal of Computational and Graphical Statistics 21:618-637.", doi="10.1080/10618600.2012.672100"),
    "hubert2015": _ref("Hubert et al. 2015", "Hubert M, Rousseeuw P, Vanpaemel D et al. (2015). The DetS and DetMM estimators for multivariate location and scatter. Computational Statistics & Data Analysis 81:64-75.", doi="10.1016/j.csda.2014.07.013"),
    "tatsuoka2000": _ref("Tatsuoka & Tyler 2000", "Tatsuoka KS, Tyler DE (2000). On the uniqueness of S-functionals and M-functionals under nonelliptical distributions. The Annals of Statistics 28:1219-1243.", doi="10.1214/aos/1015956714"),
    "yohai1987": _ref("Yohai 1987", "Yohai VJ (1987). High breakdown-point and high efficiency robust estimates for regression. The Annals of Statistics 15:642-656.", doi="10.1214/aos/1176350366"),
    "rousseeuwyohai1984": _ref("Rousseeuw & Yohai 1984", "Rousseeuw P, Yohai V (1984). Robust regression by means of S-estimators. In: Robust and Nonlinear Time Series Analysis. Springer, New York, 256-272.", doi="10.1007/978-1-4615-7821-5_15"),
    "salibian2006": _ref("Salibian-Barrera & Yohai 2006", "Salibian-Barrera M, Yohai VJ (2006). A fast algorithm for S-regression estimates. Journal of Computational and Graphical Statistics 15:414-427.", doi="10.1198/106186006x113629"),
    "hall2004": _ref("Hall et al. 2004", "Hall P, Racine J, Li Q (2004). Cross-validation and the estimation of conditional probability densities. Journal of the American Statistical Association 99:1015-1026.", doi="10.1198/016214504000000548"),
    "chen2000": _ref("Chen 2000", "Chen SX (2000). Probability density function estimation using gamma kernels. Annals of the Institute of Statistical Mathematics 52:471-480.", doi="10.1023/A:1004165218295"),
    "racine2004": _ref("Racine & Li 2004", "Racine J, Li Q (2004). Nonparametric estimation of regression functions with both categorical and continuous data. Journal of Econometrics 119(1):99-130.", doi="10.1016/S0304-4076(03)00157-X"),
    "rencher2012": _ref("Rencher & Christensen 2012", "Rencher AC, Christensen WF (2012). Methods of Multivariate Analysis (3rd ed.). Wiley, Hoboken, NJ.", doi="10.1002/9781118391686"),
    "mauchly1940": _ref("Mauchly 1940", "Mauchly JW (1940). Significance test for sphericity of a normal n-variate distribution. The Annals of Mathematical Statistics 11(2):204-209.", doi="10.1214/aoms/1177731915"),
    "bartlett1954": _ref("Bartlett 1954", "Bartlett MS (1954). A note on the multiplying factors for various χ2 approximations. Journal of the Royal Statistical Society Series B 16(2):296-298.", doi="10.1111/j.2517-6161.1954.tb00174.x"),
    "hotelling1931": _ref("Hotelling 1931", "Hotelling H (1931). The generalization of Student's ratio. The Annals of Mathematical Statistics 2(3):360-378.", doi="10.1214/aoms/1177732979"),
    "wellek2010": _ref("Wellek 2010", "Wellek S (2010). Testing Statistical Hypotheses of Equivalence and Noninferiority. 2nd ed. Chapman and Hall/CRC, Boca Raton, FL.", doi="10.1201/EBK1439808184"),
    "zhu2017": _ref("Zhu 2017", "Zhu H (2017). Sample size calculation for comparing two Poisson or negative binomial rates in noninferiority or equivalence trials. Statistics in Biopharmaceutical Research 9(1):107-115.", doi="10.1080/19466315.2016.1225594"),
    "zhu2014": _ref("Zhu & Lakkis 2014", "Zhu H, Lakkis H (2014). Sample size calculation for comparing two negative binomial rates. Statistics in Medicine 33(3):376-387.", doi="10.1002/sim.5947"),
    "heagerty1996": _ref("Heagerty & Zeger 1996", "Heagerty PJ, Zeger SL (1996). Marginal regression models for clustered ordinal measurements. Journal of the American Statistical Association 91(435):1024-1036.", doi="10.1080/01621459.1996.10476973"),
    "helsel2011": _ref("Helsel 2011", "Helsel DR (2011). Statistics for Censored Environmental Data Using Minitab and R, 2nd edition. Wiley.", doi="10.1002/9781118162729"),
    "boos1992": _ref("Boos 1992", "Boos DD (1992). On generalized score tests. The American Statistician 46:327-333.", doi="10.1080/00031305.1992.10475921"),
    "guo2005": _ref("Guo et al. 2005", "Guo X, Pan W, Connett JE et al. (2005). Small-sample performance of the robust score test and its modifications in generalized estimating equations. Statistics in Medicine 24:3479-3495.", doi="10.1002/sim.2161"),
    "sm_normal_ad": _ref("statsmodels normal_ad", "statsmodels developers. statsmodels.stats.diagnostic.normal_ad (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.diagnostic.normal_ad.html"),
    "sm_fdr_twostage": _ref("statsmodels fdrcorrection_twostage", "statsmodels developers. statsmodels.stats.multitest.fdrcorrection_twostage (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.fdrcorrection_twostage.html"),
    "sm_corr_normal_scores": _ref("statsmodels corr_normal_scores", "statsmodels developers. statsmodels.stats.covariance.corr_normal_scores (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.covariance.corr_normal_scores.html"),
    "sm_lagmat": _ref("statsmodels lagmat", "statsmodels developers. statsmodels.tsa.tsatools.lagmat (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.tsatools.lagmat.html"),
    "sm_runstest_2samp": _ref("statsmodels runstest_2samp", "statsmodels developers. statsmodels.sandbox.stats.runs.runstest_2samp (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.sandbox.stats.runs.runstest_2samp.html"),
    "sm_pairscontrol": _ref("statsmodels proportions_chisquare_pairscontrol", "statsmodels developers. statsmodels.stats.proportion.proportions_chisquare_pairscontrol (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.proportions_chisquare_pairscontrol.html"),
    "sm_coint": _ref("statsmodels coint", "statsmodels developers. statsmodels.tsa.stattools.coint (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.coint.html"),
    "sm_cancorr": _ref("statsmodels CanCorr.corr_test", "statsmodels developers. statsmodels.multivariate.cancorr.CanCorr.corr_test (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.multivariate.cancorr.CanCorr.corr_test.html"),
    "sm_mv_test": _ref("statsmodels MultivariateLSResults.mv_test", "statsmodels developers. statsmodels.multivariate.multivariate_ols.MultivariateLSResults.mv_test (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.multivariate.multivariate_ols.MultivariateLSResults.mv_test.html"),
    "sm_oaxaca": _ref("statsmodels OaxacaBlinder.two_fold", "statsmodels developers. statsmodels.stats.oaxaca.OaxacaBlinder.two_fold (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.oaxaca.OaxacaBlinder.two_fold.html"),
    "r_dm_test": _ref("R forecast dm.test", "Hyndman RJ et al. forecast: dm.test, Diebold-Mariano test for predictive accuracy (R package reference).", url="https://pkg.robjhyndman.com/forecast/reference/dm.test.html"),
    "r_mgcv_cc": _ref("R mgcv cyclic cubic splines", "Wood SN. mgcv: smooth.construct.cr.smooth.spec, penalized cubic regression splines, with the cyclic form bs = \"cc\" (R package documentation).", url="https://stat.ethz.ch/R-manual/R-devel/library/mgcv/html/smooth.construct.cr.smooth.spec.html"),
    "scipy_chisquare": _ref("SciPy chisquare", "SciPy developers. scipy.stats.chisquare (SciPy documentation).", url="https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.chisquare.html"),
    "sm_bg": _ref("statsmodels acorr_breusch_godfrey", "statsmodels developers. statsmodels.stats.diagnostic.acorr_breusch_godfrey (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.diagnostic.acorr_breusch_godfrey.html"),
    "sm_rainbow": _ref("statsmodels linear_rainbow", "statsmodels developers. statsmodels.stats.diagnostic.linear_rainbow (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.diagnostic.linear_rainbow.html"),
    "r_harvtest": _ref("R lmtest harvtest", "Zeileis A, Hothorn T. lmtest::harvtest(), the Harvey-Collier test (R package lmtest, CRAN).", url="https://cran.r-project.org/package=lmtest"),
    "sm_harvey_collier": _ref("statsmodels linear_harvey_collier", "statsmodels developers. statsmodels.stats.diagnostic.linear_harvey_collier (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.diagnostic.linear_harvey_collier.html"),
    "sm_cov_hac": _ref("statsmodels cov_hac", "statsmodels developers. statsmodels.stats.sandwich_covariance.cov_hac (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_hac.html"),
    "sm_cov_cluster_2groups": _ref("statsmodels cov_cluster_2groups", "statsmodels developers. statsmodels.stats.sandwich_covariance.cov_cluster_2groups (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_cluster_2groups.html"),
    "sm_cov_nw_panel": _ref("statsmodels cov_nw_panel", "statsmodels developers. statsmodels.stats.sandwich_covariance.cov_nw_panel (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_nw_panel.html"),
    "sm_compare_j": _ref("statsmodels compare_j", "statsmodels developers. statsmodels.stats.diagnostic.compare_j (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.diagnostic.compare_j.html"),
    "sm_compare_cox": _ref("statsmodels compare_cox", "statsmodels developers. statsmodels.stats.diagnostic.compare_cox (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.diagnostic.compare_cox.html"),
    "r_ets": _ref("R forecast ets", "Hyndman RJ et al. forecast: ets, exponential smoothing state space model (R package reference).", url="https://pkg.robjhyndman.com/forecast/reference/ets.html"),
    "r_stlf": _ref("R forecast stlf", "Hyndman RJ et al. forecast: forecast.stl and stlf, forecasting with STL (R package reference).", url="https://pkg.robjhyndman.com/forecast/reference/forecast.stl.html"),
    "r_arima": _ref("R forecast Arima", "Hyndman RJ et al. forecast: Arima, fit an ARIMA model (R package reference).", url="https://pkg.robjhyndman.com/forecast/reference/Arima.html"),
    "sm_sarimax": _ref("statsmodels SARIMAX", "statsmodels developers. statsmodels.tsa.statespace.sarimax.SARIMAX (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.statespace.sarimax.SARIMAX.html"),
    "sm_var": _ref("statsmodels VAR", "statsmodels developers. statsmodels.tsa.vector_ar.var_model.VAR (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.vector_ar.var_model.VAR.html"),
    "sm_granger": _ref("statsmodels grangercausalitytests", "statsmodels developers. statsmodels.tsa.stattools.grangercausalitytests (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.grangercausalitytests.html"),
    "sm_zivot_andrews": _ref("statsmodels zivot_andrews", "statsmodels developers. statsmodels.tsa.stattools.zivot_andrews (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.zivot_andrews.html"),
    "sm_leybourne": _ref("statsmodels leybourne", "statsmodels developers. statsmodels.tsa.stattools.leybourne (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.leybourne.html"),
    "sm_range_unit_root": _ref("statsmodels range_unit_root_test", "statsmodels developers. statsmodels.tsa.stattools.range_unit_root_test (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.range_unit_root_test.html"),
    "sm_ardl": _ref("statsmodels ARDL", "statsmodels developers. statsmodels.tsa.ardl.ARDL (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.ardl.ARDL.html"),
    "sm_bounds_test": _ref("statsmodels UECMResults.bounds_test", "statsmodels developers. statsmodels.tsa.ardl.UECMResults.bounds_test (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.tsa.ardl.UECMResults.bounds_test.html"),
    "sm_rolling_ols": _ref("statsmodels RollingOLS", "statsmodels developers. statsmodels.regression.rolling.RollingOLS (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.regression.rolling.RollingOLS.html"),
    "sm_recursive_ls": _ref("statsmodels RecursiveLS", "statsmodels developers. statsmodels.regression.recursive_ls.RecursiveLS (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.regression.recursive_ls.RecursiveLS.html"),
    "sm_tweedie": _ref("statsmodels Tweedie", "statsmodels developers. statsmodels.genmod.families.family.Tweedie (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.families.family.Tweedie.html"),
    "sm_inverse_gaussian": _ref("statsmodels InverseGaussian", "statsmodels developers. statsmodels.genmod.families.family.InverseGaussian (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.families.family.InverseGaussian.html"),
    "sm_link_cauchy": _ref("statsmodels links.Cauchy", "statsmodels developers. statsmodels.genmod.families.links.Cauchy (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.families.links.Cauchy.html"),
    "sm_link_loglog": _ref("statsmodels links.LogLog", "statsmodels developers. statsmodels.genmod.families.links.LogLog (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.families.links.LogLog.html"),
    "sm_generalized_poisson": _ref("statsmodels GeneralizedPoisson", "statsmodels developers. statsmodels.discrete.discrete_model.GeneralizedPoisson (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.discrete.discrete_model.GeneralizedPoisson.html"),
    "sm_negbin_p": _ref("statsmodels NegativeBinomialP", "statsmodels developers. statsmodels.discrete.discrete_model.NegativeBinomialP (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.discrete.discrete_model.NegativeBinomialP.html"),
    "sm_trunc_poisson": _ref("statsmodels TruncatedLFPoisson", "statsmodels developers. statsmodels.discrete.truncated_model.TruncatedLFPoisson (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.discrete.truncated_model.TruncatedLFPoisson.html"),
    "sm_trunc_negbin": _ref("statsmodels TruncatedLFNegativeBinomialP", "statsmodels developers. statsmodels.discrete.truncated_model.TruncatedLFNegativeBinomialP (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.discrete.truncated_model.TruncatedLFNegativeBinomialP.html"),
    "sm_zigp": _ref("statsmodels ZeroInflatedGeneralizedPoisson", "statsmodels developers. statsmodels.discrete.count_model.ZeroInflatedGeneralizedPoisson (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.discrete.count_model.ZeroInflatedGeneralizedPoisson.html"),
    "sm_conditional_poisson": _ref("statsmodels ConditionalPoisson", "statsmodels developers. statsmodels.discrete.conditional_models.ConditionalPoisson (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.discrete.conditional_models.ConditionalPoisson.html"),
    "sm_cov_det_mcd": _ref("statsmodels CovDetMCD", "statsmodels developers. statsmodels.robust.covariance.CovDetMCD (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.robust.covariance.CovDetMCD.html"),
    "sm_cov_det_mm": _ref("statsmodels CovDetMM", "statsmodels developers. statsmodels.robust.covariance.CovDetMM (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.robust.covariance.CovDetMM.html"),
    "sm_rlm_det_smm": _ref("statsmodels RLMDetSMM", "statsmodels developers. statsmodels.robust.resistant_linear_model.RLMDetSMM (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.robust.resistant_linear_model.RLMDetSMM.html"),
    "sm_rlm_det_s": _ref("statsmodels RLMDetS", "statsmodels developers. statsmodels.robust.resistant_linear_model.RLMDetS (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.robust.resistant_linear_model.RLMDetS.html"),
    "sm_huber_scale": _ref("statsmodels robust.scale.Huber", "statsmodels developers. statsmodels.robust.scale.Huber (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.robust.scale.Huber.html"),
    "sm_kde_multivariate": _ref("statsmodels KDEMultivariate", "statsmodels developers. statsmodels.nonparametric.kernel_density.KDEMultivariate (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.nonparametric.kernel_density.KDEMultivariate.html"),
    "sm_kde_conditional": _ref("statsmodels KDEMultivariateConditional", "statsmodels developers. statsmodels.nonparametric.kernel_density.KDEMultivariateConditional (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.nonparametric.kernel_density.KDEMultivariateConditional.html"),
    "sm_kernel_asym": _ref("statsmodels pdf_kernel_asym", "statsmodels developers. statsmodels.nonparametric.kernels_asymmetric.pdf_kernel_asym (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.nonparametric.kernels_asymmetric.pdf_kernel_asym.html"),
    "sm_kernel_reg": _ref("statsmodels KernelReg", "statsmodels developers. statsmodels.nonparametric.kernel_regression.KernelReg (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.nonparametric.kernel_regression.KernelReg.html"),
    "sm_test_cov_diagonal": _ref("statsmodels test_cov_diagonal", "statsmodels developers. statsmodels.stats.multivariate.test_cov_diagonal (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.multivariate.test_cov_diagonal.html"),
    "sm_test_cov_spherical": _ref("statsmodels test_cov_spherical", "statsmodels developers. statsmodels.stats.multivariate.test_cov_spherical (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.multivariate.test_cov_spherical.html"),
    "sm_test_cov_blockdiagonal": _ref("statsmodels test_cov_blockdiagonal", "statsmodels developers. statsmodels.stats.multivariate.test_cov_blockdiagonal (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.multivariate.test_cov_blockdiagonal.html"),
    "sm_test_mvmean": _ref("statsmodels test_mvmean", "statsmodels developers. statsmodels.stats.multivariate.test_mvmean (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.multivariate.test_mvmean.html"),
    "sm_binom_tost": _ref("statsmodels binom_tost", "statsmodels developers. statsmodels.stats.proportion.binom_tost (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.binom_tost.html"),
    "sm_proportions_ztost": _ref("statsmodels proportions_ztost", "statsmodels developers. statsmodels.stats.proportion.proportions_ztost (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.proportions_ztost.html"),
    "sm_proportions_ztest": _ref("statsmodels proportions_ztest", "statsmodels developers. statsmodels.stats.proportion.proportions_ztest (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.proportions_ztest.html"),
    "sm_equivalence_oneway": _ref("statsmodels equivalence_oneway", "statsmodels developers. statsmodels.stats.oneway.equivalence_oneway (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.oneway.equivalence_oneway.html"),
    "sm_equivalence_scale_oneway": _ref("statsmodels equivalence_scale_oneway", "statsmodels developers. statsmodels.stats.oneway.equivalence_scale_oneway (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.oneway.equivalence_scale_oneway.html"),
    "sm_power_binom_tost": _ref("statsmodels power_binom_tost", "statsmodels developers. statsmodels.stats.proportion.power_binom_tost (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.power_binom_tost.html"),
    "sm_power_poisson_ratio": _ref("statsmodels power_poisson_ratio_2indep", "statsmodels developers. statsmodels.stats.rates.power_poisson_ratio_2indep (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.rates.power_poisson_ratio_2indep.html"),
    "sm_power_negbin_ratio": _ref("statsmodels power_negbin_ratio_2indep", "statsmodels developers. statsmodels.stats.rates.power_negbin_ratio_2indep (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.rates.power_negbin_ratio_2indep.html"),
    "sm_power_equivalence_oneway": _ref("statsmodels power_equivalence_oneway", "statsmodels developers. statsmodels.stats.oneway.power_equivalence_oneway (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.oneway.power_equivalence_oneway.html"),
    "sm_normal_ind_power": _ref("statsmodels NormalIndPower", "statsmodels developers. statsmodels.stats.power.NormalIndPower (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.stats.power.NormalIndPower.html"),
    "sm_glm_fit": _ref("statsmodels GLM.fit", "statsmodels developers. statsmodels.genmod.generalized_linear_model.GLM.fit (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.generalized_linear_model.GLM.fit.html"),
    "sm_unstructured": _ref("statsmodels Unstructured", "statsmodels developers. statsmodels.genmod.cov_struct.Unstructured (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.cov_struct.Unstructured.html"),
    "sm_stationary": _ref("statsmodels Stationary", "statsmodels developers. statsmodels.genmod.cov_struct.Stationary (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.cov_struct.Stationary.html"),
    "sm_nested": _ref("statsmodels Nested", "statsmodels developers. statsmodels.genmod.cov_struct.Nested (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.cov_struct.Nested.html"),
    "sm_ordinal_gee": _ref("statsmodels OrdinalGEE", "statsmodels developers. statsmodels.genmod.generalized_estimating_equations.OrdinalGEE (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.generalized_estimating_equations.OrdinalGEE.html"),
    "sm_global_odds_ratio": _ref("statsmodels GlobalOddsRatio", "statsmodels developers. statsmodels.genmod.cov_struct.GlobalOddsRatio (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.cov_struct.GlobalOddsRatio.html"),
    "sm_ordinal_independence": _ref("statsmodels OrdinalIndependence", "statsmodels developers. statsmodels.genmod.cov_struct, class OrdinalIndependence (source module; it has no documentation page).", url="https://github.com/statsmodels/statsmodels/blob/main/statsmodels/genmod/cov_struct.py"),
    "sm_impute_ros": _ref("statsmodels impute_ros", "statsmodels developers. statsmodels.imputation.ros.impute_ros (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.imputation.ros.impute_ros.html"),
    "sm_gee_fittedvalues": _ref("statsmodels GEEResults.fittedvalues", "statsmodels developers. statsmodels.genmod.generalized_estimating_equations.GEEResults.fittedvalues (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.generalized_estimating_equations.GEEResults.fittedvalues.html"),
    "sm_gee_score_test": _ref("statsmodels GEE.compare_score_test", "statsmodels developers. statsmodels.genmod.generalized_estimating_equations.GEE.compare_score_test (statsmodels 0.15 documentation).", url="https://www.statsmodels.org/stable/generated/statsmodels.genmod.generalized_estimating_equations.GEE.compare_score_test.html"),
})

# the statistics book, chapter 6: counts and tables, risks and rates (the options of compare_counts_of and count_each that
# had no tested example)
BASIS['table.compare_counts_of test_method="fisher"'] = _b(
    "Fisher's exact test, two-sided (SciPy fisher_exact, as R fisher.test()); on a table bigger than 2 x 2 its "
    "p-value from 100,000 random tables with the same totals (seed 1), or from every such table in R with "
    "p_value_by=\"exact\".",
    "The chi-square test (the default); test_method=\"barnard\" or \"boschloo\" on a 2 x 2 table.",
    "Fisher's test holds the row and column totals fixed and needs no large counts (Fisher 1935; Agresti 1992). It is "
    "conservative on a 2 x 2 table: its p-values tend to be too large, and Lydersen, Fagerland & Laake 2009 recommend "
    "unconditional tests or the mid-p version instead; simplydata offers Boschloo's and Barnard's tests for that.",
    ("fisher1935", "agresti1992", "lydersen2009"), "P3", "", "convention")
BASIS['table.compare_counts_of test_method="barnard"'] = _b(
    "Barnard's unconditional exact test with the pooled z statistic, R Exact::exact.test(method = \"z-pooled\"), "
    "with the two for_each_group_in= groups as the two samples (their totals fixed).",
    "test_method=\"boschloo\" (Boschloo's test); test_method=\"fisher\".",
    "Barnard 1945 fixes only the totals of the two samples, not the total of events, so the test is less "
    "conservative than Fisher's; Lydersen, Fagerland & Laake 2009 recommend unconditional tests such as this one "
    "for 2 x 2 tables.",
    ("barnard1945", "lydersen2009"), "P2", "2 x 2 tables only.", "published")
BASIS['table.compare_counts_of test_method="boschloo"'] = _b(
    "Boschloo's unconditional exact test, R Exact::exact.test(method = \"boschloo\"), with the two "
    "for_each_group_in= groups as the two samples.",
    "test_method=\"barnard\"; test_method=\"fisher\".",
    "Boschloo 1970 uses Fisher's p-value as the statistic of an unconditional test, so it is never less powerful than "
    "Fisher's test; Lydersen, Fagerland & Laake 2009 name it among the tests they recommend for 2 x 2 tables.",
    ("boschloo1970", "lydersen2009"), "P2", "2 x 2 tables only.", "published")
BASIS['table.compare_counts_of test_method="g"'] = _b(
    "The G-test (likelihood-ratio chi-square) without a continuity correction (SciPy chi2_contingency(lambda_="
    "\"log-likelihood\"), as R DescTools::GTest()).",
    "The chi-square test (the default).",
    "The G statistic is the likelihood-ratio form of the chi-square; with large counts the two agree (Woolf 1957). "
    "simplydata keeps Pearson's chi-square as the default because it is the one most software and readers expect.",
    ("woolf1957",), "P3", "", "convention")
BASIS['table.compare_counts_of p_value_by="shuffling"'] = _b(
    "The chi-square without Yates' correction, its p-value from 9999 random tables with the same row and column "
    "totals (SciPy chi2_contingency with MonteCarloMethod, seed 1), as R chisq.test(simulate.p.value = TRUE).",
    "The p-value from the chi-square distribution (the default); test_method=\"fisher\".",
    "A Monte Carlo p-value needs no large expected counts (Hope 1968); R draws its random tables with Patefield's "
    "algorithm (Patefield 1981). With 9999 tables and a fixed seed the p-value can be repeated.",
    ("hope1968", "patefield1981"), "P3", "", "convention")
BASIS['table.compare_counts_of show="cells"'] = _b(
    "One row per cell with its count, its expected count and its standardised (adjusted) residual (statsmodels "
    "Table(shift_zeros=False).standardized_resids, as R chisq.test()$stdres); cells beyond 2 or -2 are named.",
    "Leave out show= for the test alone.",
    "The adjusted residual follows roughly the standard normal distribution when there is no link, so a cell beyond "
    "2 or -2 stands out (Haberman 1973). With many cells, some pass 2 by chance alone.",
    ("haberman1973",), "P3", "", "convention")
BASIS['table.compare_counts_of test_method="trend"'] = _b(
    "The Cochran-Armitage test for a trend in a percent across ordered groups, scored 1, 2, 3 ... in the order of "
    "in_order= (R prop.trend.test()).",
    "The chi-square test (the default), which ignores the order of the groups.",
    "When the groups have a natural order, a test of a straight-line trend in the percent asks one focused question "
    "and finds a steady rise or fall more easily than the general chi-square test (Cochran 1954; Armitage 1955).",
    ("cochran1954", "armitage1955"), "P3", "A yes/no column and in_order= are required.", "convention")
BASIS["table.count_each interval="] = _b(
    "Sison and Glaz's simultaneous intervals for all the percents at once (statsmodels "
    "multinomial_proportions_confint(method=\"sison-glaz\"), as R DescTools::MultinomCI()).",
    "interval= sets the level; leave it out for the counts and percents alone.",
    "Separate intervals for each share would together cover less than 95 %; Sison & Glaz 1995 give intervals that "
    "cover all the shares together, and May & Johnson 2000 found them good with many groups and small counts.",
    ("sison1995", "may2000"), "P2", "Needs in_percent=True.", "published")


# the statistics book, chapter 9: checking, comparing and choosing models (each DOI looked up in Crossref on
# 2026-12-15)
REFERENCES.update({
    "durbin1950": _ref("Durbin & Watson 1950", "Durbin J, Watson GS (1950). Testing for serial correlation in least "
                       "squares regression. I. Biometrika 37(3-4):409-428.", doi="10.1093/biomet/37.3-4.409"),
    "ramsey1969": _ref("Ramsey 1969", "Ramsey JB (1969). Tests for Specification Errors in Classical Linear "
                       "Least-Squares Regression Analysis. Journal of the Royal Statistical Society Series B 31(2):"
                       "350-371.", doi="10.1111/j.2517-6161.1969.tb00796.x"),
    "schwarz1978": _ref("Schwarz 1978", "Schwarz G (1978). Estimating the Dimension of a Model. The Annals of "
                        "Statistics 6(2):461-464.", doi="10.1214/aos/1176344136"),
    "wilks1938": _ref("Wilks 1938", "Wilks SS (1938). The Large-Sample Distribution of the Likelihood Ratio for "
                      "Testing Composite Hypotheses. The Annals of Mathematical Statistics 9(1):60-62.",
                      doi="10.1214/aoms/1177732360"),
    "fox1992": _ref("Fox & Monette 1992", "Fox J, Monette G (1992). Generalized Collinearity Diagnostics. Journal of "
                    "the American Statistical Association 87(417):178-183.", doi="10.1080/01621459.1992.10475190"),
    "brier1950": _ref("Brier 1950", "Brier GW (1950). Verification of forecasts expressed in terms of probability. "
                      "Monthly Weather Review 78(1):1-3.", doi="10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2"),
    "zou2005": _ref("Zou & Hastie 2005", "Zou H, Hastie T (2005). Regularization and Variable Selection Via the "
                    "Elastic Net. Journal of the Royal Statistical Society Series B 67(2):301-320.",
                    doi="10.1111/j.1467-9868.2005.00503.x"),
    "hoerl1970": _ref("Hoerl & Kennard 1970", "Hoerl AE, Kennard RW (1970). Ridge Regression: Biased Estimation for "
                      "Nonorthogonal Problems. Technometrics 12(1):55-67.", doi="10.1080/00401706.1970.10488634"),
    "babyak2004": _ref("Babyak 2004", "Babyak MA (2004). What You See May Not Be What You Get: A Brief, Nontechnical "
                       "Introduction to Overfitting in Regression-Type Models. Psychosomatic Medicine 66(3):411-421.",
                       doi="10.1097/01.psy.0000127692.23278.a9"),
    "hoaglin1978": _ref("Hoaglin & Welsch 1978", "Hoaglin DC, Welsch RE (1978). The Hat Matrix in Regression and "
                        "ANOVA. The American Statistician 32(1):17-22.", doi="10.1080/00031305.1978.10479237"),
})


# the statistics book, chapter 12: repeated measures and mixed models (each DOI looked up in Crossref on 2026-12-16)
REFERENCES.update({
    "laird1982": _ref("Laird & Ware 1982", "Laird NM, Ware JH (1982). Random-Effects Models for Longitudinal Data. "
                      "Biometrics 38(4):963-974.", doi="10.2307/2529876"),
    "nakagawa2013": _ref("Nakagawa & Schielzeth 2013", "Nakagawa S, Schielzeth H (2013). A general and simple method "
                         "for obtaining R2 from generalized linear mixed-effects models. Methods in Ecology and "
                         "Evolution 4(2):133-142.", doi="10.1111/j.2041-210x.2012.00261.x"),
    "robinson1991": _ref("Robinson 1991", "Robinson GK (1991). That BLUP is a Good Thing: The Estimation of Random "
                         "Effects. Statistical Science 6(1):15-32.", doi="10.1214/ss/1177011926"),
    "breslow1993": _ref("Breslow & Clayton 1993", "Breslow NE, Clayton DG (1993). Approximate Inference in Generalized "
                        "Linear Mixed Models. Journal of the American Statistical Association 88(421):9-25.",
                        doi="10.1080/01621459.1993.10594284"),
    "zeger1988": _ref("Zeger et al. 1988", "Zeger SL, Liang KY, Albert PS (1988). Models for Longitudinal Data: A "
                      "Generalized Estimating Equation Approach. Biometrics 44(4):1049-1060.", doi="10.2307/2531734"),
    "olejnik2003": _ref("Olejnik & Algina 2003", "Olejnik S, Algina J (2003). Generalized Eta and Omega Squared "
                        "Statistics: Measures of Effect Size for Some Common Research Designs. Psychological Methods "
                        "8(4):434-447.", doi="10.1037/1082-989X.8.4.434"),
    "quade1979": _ref("Quade 1979", "Quade D (1979). Using Weighted Rankings in the Analysis of Complete Blocks with "
                      "Additive Block Effects. Journal of the American Statistical Association 74(367):680-683.",
                      doi="10.1080/01621459.1979.10481670"),
    "page1963": _ref("Page 1963", "Page EB (1963). Ordered Hypotheses for Multiple Treatments: A Significance Test for "
                     "Linear Ranks. Journal of the American Statistical Association 58(301):216-230.",
                     doi="10.1080/01621459.1963.10500843"),
    "kendall1939": _ref("Kendall & Babington Smith 1939", "Kendall MG, Babington Smith B (1939). The Problem of m "
                        "Rankings. The Annals of Mathematical Statistics 10(3):275-287.",
                        doi="10.1214/aoms/1177732186"),
    "senn2002": _ref("Senn 2002", "Senn S (2002). Cross-over Trials in Clinical Research. 2nd ed. Wiley, "
                     "Chichester.", doi="10.1002/0470854596"),
})


# the statistics book, chapter 12: the choices of the new "same underneath" entries
BASIS['table.compare_matched_columns test_method="quade"'] = _b(
    "The Quade test (R stats::quade.test()): ranks within each row, weighted by the range of each row; rows with an "
    "empty cell are left out first.",
    "Leave out test_method= for the Friedman test; test_method=\"page\" for an ordered trend.",
    "Quade 1979 weights the rows by how much they vary, which suits complete blocks with additive block effects and "
    "few columns. R's own function, so the numbers agree with it.",
    ("quade1979",), "P3", "", "convention")
BASIS['table.compare_matched_columns test_method="page"'] = _b(
    "Page's test for a trend (SciPy page_trend_test(), the large-sample form unless SciPy chooses the exact one): "
    "values that rise from the first column given to the last.",
    "Leave out test_method= for the Friedman test, which looks for any difference; give the columns the other way "
    "round to look for a fall.",
    "Page 1963 gives the test of an order known beforehand, which has more power than Friedman's test when the "
    "order is right. SciPy's own method, as R crank::page.trend.test().",
    ("page1963",), "P3", "", "convention")
BASIS["table.compare_matched_columns with yes/no columns"] = _b(
    "Cochran's Q test (statsmodels cochrans_q(), as R DescTools::CochranQTest()) when every column holds two "
    "values; rows with an empty cell are left out.",
    "compare_before_and_after() for two columns (McNemar's test).",
    "Cochran 1950 gives the test for several matched yes/no columns; it is Friedman's test for two values.",
    ("cochran1950",), "P3", "", "convention")
BASIS["table.explain own_slope_for="] = _b(
    "Its own starting level and its own slope for each group, correlated, (1 + x | group), fitted by REML in R "
    "lme4.",
    "Leave out own_slope_for= for a random intercept only.",
    "Leaving out a slope that varies between groups makes its test too liberal (Schielzeth & Forstmeier 2009; "
    "Bolker et al. 2009); lme4 fits correlated slopes and levels by REML (Bates et al. 2015). A singular fit gets a "
    "note. The example is lme4's sleepstudy (Belenky et al. 2003).",
    ("bates2015", "bolker2009", "schielzeth2009", "belenky2003"), "P2", "A singular fit gets its own note.",
    "published")
BASIS["table.explain grouped_by= a list"] = _b(
    "Groups inside groups, (1 | school/class), fitted by REML with statsmodels MixedLM (a variance component for the "
    "inner groups), which reaches the same best fit as R lme4's lmer().",
    "crossed_with= when the groupings cross; one column in grouped_by= for one grouping.",
    "Nested groups each get their own level, so the inner groups are not mistaken for repeated outer groups "
    "(Pinheiro & Bates 2000; Bates et al. 2015).",
    ("pinheiro2000", "bates2015"), "P2", "Fewer than 5 groups get a note.", "published")
BASIS['table.explain p_value_by="kenward-roger"'] = _b(
    "t-tests with Kenward-Roger degrees of freedom and adjusted standard errors (R lmerTest contest(ddf = "
    "\"Kenward-Roger\") with pbkrtest vcovAdj()) instead of Wald z-tests; F tests of whole group columns the same way.",
    "p_value_by=\"satterthwaite\" for Satterthwaite degrees of freedom; leave out p_value_by= for Wald z-tests.",
    "Kenward & Roger 1997 adjust both the standard errors (for the uncertainty in the estimated variances) and the "
    "degrees of freedom of REML fits, which keeps the error rate near 5 % with few groups (Luke 2017). It needs the "
    "REML fit, which explain() always uses. pbkrtest (Halekoh & Højsgaard 2014) works with a matrix of rows by "
    "rows, so it is slow on large tables.",
    ("kenward1997", "luke2017", "halekoh2014"), "P5",
    "outcome=\"numbers\" with grouped_by= only; above 3000 rows a note points to p_value_by=\"satterthwaite\" "
    "(emmeans' pbkrtest.limit), with no stop.", "published")
BASIS['table.explain p_value_by="satterthwaite"'] = _b(
    "t-tests with Satterthwaite degrees of freedom (R lmerTest, its default) instead of Wald z-tests.",
    "Leave out p_value_by= for Wald z-tests.",
    "Satterthwaite and Kenward-Roger degrees of freedom keep the error rate near 5 % with few groups, where Wald "
    "z-tests do not (Luke 2017; Satterthwaite 1946).",
    ("luke2017", "satterthwaite1946"), "P5", "", "published")
BASIS['table.explain grouped_by= with outcome="yes or no"'] = _b(
    "A logistic mixed model with the Laplace approximation (R lme4::glmer(), its default).",
    "effects=\"for the whole population\" for population-average odds ratios (GEE).",
    "Generalised linear mixed models (Breslow & Clayton 1993) give effects within a typical group; lme4 fits them "
    "by the Laplace approximation by default (Bates et al. 2015; Bolker et al. 2009).",
    ("breslow1993", "bates2015", "bolker2009"), "P2", "A singular fit gets its own note.", "published")
BASIS['table.explain grouped_by= with outcome="counts"'] = _b(
    "A Poisson mixed model with the Laplace approximation (R lme4::glmer(), its default).",
    "effects=\"for the whole population\" for population-average rate ratios (GEE).",
    "Generalised linear mixed models (Breslow & Clayton 1993) give effects within a typical group; lme4 fits them "
    "by the Laplace approximation by default (Bates et al. 2015).",
    ("breslow1993", "bates2015"), "P2", "A singular fit gets its own note.", "published")
BASIS["table.compare_models grouped_by="] = _b(
    "Both mixed models refitted by maximum likelihood, then a likelihood-ratio test and AIC and BIC (as R anova() "
    "refits lme4 models).",
    "explain(p_value_by=\"satterthwaite\") for a test of each effect.",
    "REML likelihoods of models with different effects cannot be compared, so the models are refitted by maximum "
    "likelihood first (Pinheiro & Bates 2000; Bates et al. 2015).",
    ("pinheiro2000", "bates2015"), "P2", "Both models must use the same rows.", "published")
BASIS['table.explain within_groups="in time order"'] = _b(
    "An AR-1 working correlation in GEE, the rows of each group in table order (R geepack::geeglm(corstr = \"ar1\")).",
    "within_groups=\"alike\" (the default), \"independent\", \"by gap in time\" or \"each pair its own\".",
    "Neighbouring visits are usually more alike than distant ones; a working correlation near the truth gives sharper "
    "effects, and robust errors keep the inference valid when it is wrong (Liang & Zeger 1986). With a column that "
    "changes within a group, a working correlation other than independence can bias its effect (Pepe & Anderson "
    "1994).",
    ("liang1986", "pepe1994"), "P2", "Fewer than 20 groups get a note.", "published")

# the statistics book, chapter 10: other outcomes (each DOI looked up in Crossref on 2026-12-15)
REFERENCES.update({
    "heinze2002": _ref("Heinze & Schemper 2002", "Heinze G, Schemper M (2002). A solution to the problem of "
                       "separation in logistic regression. Statistics in Medicine 21(16):2409-2419.",
                       doi="10.1002/sim.1047"),
    "cribari2010": _ref("Cribari-Neto & Zeileis 2010", "Cribari-Neto F, Zeileis A (2010). Beta Regression in R. "
                        "Journal of Statistical Software 34(2):1-24.", doi="10.18637/jss.v034.i02"),
    "smithson2006": _ref("Smithson & Verkuilen 2006", "Smithson M, Verkuilen J (2006). A better lemon squeezer? "
                         "Maximum-likelihood regression with beta-distributed dependent variables. Psychological "
                         "Methods 11(1):54-71.", doi="10.1037/1082-989X.11.1.54"),
    # added in the chapter 10 fix round (each DOI looked up in Crossref on 2026-12-16)
    "koenker2009": _ref("Koenker & Yoon 2009", "Koenker R, Yoon J (2009). Parametric links for binary choice models: "
                        "a Fisherian-Bayesian colloquy. Journal of Econometrics 152(2):120-130.",
                        doi="10.1016/j.jeconom.2009.01.009"),
    "consul1992": _ref("Consul & Famoye 1992", "Consul PC, Famoye F (1992). Generalized Poisson regression model. "
                       "Communications in Statistics - Theory and Methods 21(1):89-109.",
                       doi="10.1080/03610929208830766"),
    "armstrong2014": _ref("Armstrong et al. 2014", "Armstrong BG, Gasparrini A, Tobias A (2014). Conditional Poisson "
                          "models: a flexible alternative to conditional logistic case cross-over analysis. BMC "
                          "Medical Research Methodology 14:122.", doi="10.1186/1471-2288-14-122"),
    "kosmidis2026": _ref("Kosmidis & Zeileis 2026", "Kosmidis I, Zeileis A (2026). Extended-support beta regression "
                         "for [0, 1] responses. Journal of the Royal Statistical Society Series C: Applied Statistics "
                         "75(1):139-157.", doi="10.1093/jrsssc/qlaf039"),
})

# the statistics book, chapter 14: resampling, many tests at once, and equivalence (each DOI looked up in Crossref on
# 2026-12-16)
REFERENCES.update({
    "benjamini2001": _ref("Benjamini & Yekutieli 2001", "Benjamini Y, Yekutieli D (2001). The control of the false "
                          "discovery rate in multiple testing under dependency. The Annals of Statistics "
                          "29(4):1165-1188.", doi="10.1214/aos/1013699998"),
    "rom1990": _ref("Rom 1990", "Rom DM (1990). A sequentially rejective test procedure based on a modified "
                    "Bonferroni inequality. Biometrika 77(3):663-665.", doi="10.1093/biomet/77.3.663"),
    "hochberg1988": _ref("Hochberg 1988", "Hochberg Y (1988). A sharper Bonferroni procedure for multiple tests of "
                         "significance. Biometrika 75(4):800-802.", doi="10.1093/biomet/75.4.800"),
    "hommel1988": _ref("Hommel 1988", "Hommel G (1988). A stagewise rejective multiple test procedure based on a "
                       "modified Bonferroni test. Biometrika 75(2):383-386.", doi="10.1093/biomet/75.2.383"),
    "walker2011": _ref("Walker & Nowacki 2011", "Walker E, Nowacki AS (2011). Understanding equivalence and "
                       "noninferiority testing. Journal of General Internal Medicine 26(2):192-196.",
                       doi="10.1007/s11606-010-1513-8"),
    "phipson2010": _ref("Phipson & Smyth 2010", "Phipson B, Smyth GK (2010). Permutation P-values should never be "
                        "zero: calculating exact P-values when permutations are randomly drawn. Statistical "
                        "Applications in Genetics and Molecular Biology 9(1):Article 39.",
                        doi="10.2202/1544-6115.1585"),
    "heard2018": _ref("Heard & Rubin-Delanchy 2018", "Heard NA, Rubin-Delanchy P (2018). Choosing between methods of "
                      "combining p-values. Biometrika 105(1):239-246.", doi="10.1093/biomet/asx076"),
    "hommel1989": _ref("Hommel 1989", "Hommel G (1989). A comparison of two modified Bonferroni procedures. "
                       "Biometrika 76(3):624-625.", doi="10.1093/biomet/76.3.624"),
    "jan2019": _ref("Jan & Shieh 2019", "Jan S-L, Shieh G (2019). On the extended Welch test for assessing equivalence "
                    "of standardized means. Statistics in Biopharmaceutical Research 12(3):344-351 (published online "
                    "2019, in print 2020).", doi="10.1080/19466315.2019.1654915"),
})
BASIS['table.find_interval_of test_method="percentile bootstrap"'] = _b(
    "The percentile interval: the middle 95 % of the summaries of the 9999 resamples (SciPy "
    "stats.bootstrap(method=\"percentile\"), as R boot::boot.ci(type = \"perc\")).",
    "Leave out test_method= for the BCa interval; \"reverse percentile bootstrap\" (R's \"basic\").",
    "The percentile interval is the simplest bootstrap interval. BCa corrects it for bias and skew and is usually "
    "more accurate (Efron 1987; DiCiccio & Efron 1996), so BCa stays the default; the percentile interval still "
    "gives an answer when the resampled summaries take too few different values for BCa.",
    ("efron1987", "diciccio1996"), "P2", "As the default: below 20 values a note says the interval is often too "
    "narrow.")
BASIS['table.compare_before_and_after p_value_by="shuffling"'] = _b(
    "The p-value from 9999 random swaps of the two values within each row (the sign of each change flipped at "
    "random, seed 1), exact when there are fewer arrangements than that; two-sided p twice the smaller side (SciPy "
    "permutation_test(permutation_type=\"samples\")).",
    "shuffles=, with_seed=; based_on=\"ranks\" for the Wilcoxon signed-rank test.",
    "Swapping the two values of a row is fair when, with no true change, a change up is as likely as the same "
    "change down: the changes are symmetric about 0 (Ernst 2004). The real data count as one of the shuffles, so the p-value is never 0 (Phipson & Smyth "
    "2010). 9999 swaps and seed 1 are simplydata's starting values.",
    ("ernst2004", "phipson2010"), "P5", "The average change only (based_on=\"averages\"); fewer than 99 shuffles "
    "are refused.", "starting value")
BASIS['table.find_correlation_between p_value_by="shuffling"'] = _b(
    "The p-value from 9999 random shuffles of one column against the other (seed 1), exact when there are fewer "
    "arrangements than that; two-sided p twice the smaller side (SciPy permutation_test(permutation_type="
    "\"pairings\")).",
    "shuffles=, with_seed=; interval_by=\"bootstrap\" for the interval.",
    "Shuffling the pairing tests that the two columns are unlinked without needing bell-shaped values (Ernst 2004). "
    "The real data count as one of the shuffles, so the p-value is never 0 (Phipson & Smyth 2010). 9999 shuffles "
    "and seed 1 are simplydata's starting values.",
    ("ernst2004", "phipson2010"), "P5", "Two columns only; fewer than 99 shuffles are refused.", "starting value")
BASIS["table.compare_before_and_after same_within="] = _b(
    "Two one-sided paired t-tests against the margin, the larger p-value counting, with the 90 % interval "
    "(statsmodels ttost_paired, as R TOSTER::t_TOST(paired = TRUE)).",
    "not_lower= or not_higher= for non-inferiority.",
    "'No evidence of a difference' is not evidence of no difference; the TOST procedure tests equivalence directly "
    "(Schuirmann 1987; Lakens 2017), and the 90 % interval inside the margin is the same decision as both 5 % tests.",
    ("schuirmann1987", "lakens2017"), "P2", "The margin must lie on both sides of 0; not with based_on= or "
    "p_value_by=.")
BASIS["table.compare_risks same_within=, not_higher="] = _b(
    "One one-sided Wald z-test of the risk difference against the margin (statsmodels test_proportions_2indep("
    "method=\"wald\")), with the one-sided 95 % interval, the end of the 90 % Wald interval (as R "
    "TOSTER::twoprop_test()).",
    "not_lower= for the other direction; leave out not_higher= for the two one-sided tests of equivalence.",
    "Non-inferiority is one one-sided test against a margin fixed before the data are seen (Walker & Nowacki 2011; "
    "Schuirmann 1987). The Wald form matches TOSTER; it is too narrow for small samples or risks near 0 or 100 % "
    "(Newcombe 1998). Medicine agencies usually ask for a one-sided test at 2.5 %, the end of the two-sided 95 % "
    "interval (ICH E9 1998); read the p-value against 0.025 then.",
    ("walker2011", "schuirmann1987", "newcombe1998", "ich_e9"), "P3",
    "Two groups only; a margin between 0 and 1 gets a note asking whether percentage points were meant.",
    "convention")
BASIS['table.combine_studies p_values= with test_method="stouffer"'] = _b(
    "Stouffer's z: each p-value turned into a z of the bell shape, the z's added and divided by the square root of "
    "their number (SciPy combine_pvalues(method=\"stouffer\")).",
    "test_method=\"fisher\" (the default); counts= weighs each study by the square root of its size.",
    "Each way of combining p-values is the most powerful against its own kind of effect, so the choice should "
    "follow the effect expected (Heard & Rubin-Delanchy 2018). Stouffer's z adds the evidence on the z scale, so "
    "one very small p-value counts for less than in Fisher's method.",
    ("heard2018",), "P3", "At least 2 p-values, each above 0 and at most 1.")

# book gaps, batch A (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17)
REFERENCES.update({
    "belsley1980": _ref("Belsley et al. 1980", "Belsley DA, Kuh E, Welsch RE (1980). Regression Diagnostics: "
                        "Identifying Influential Data and Sources of Collinearity (1st ed.). Wiley, New York.",
                        doi="10.1002/0471725153"),
    "mair2020": _ref("Mair & Wilcox 2020", "Mair P, Wilcox R (2020). Robust statistical methods in R using the WRS2 "
                     "package. Behavior Research Methods 52(2):464-488.", doi="10.3758/s13428-019-01246-w"),
    "wilcox2011": _ref("Wilcox & Tian 2011", "Wilcox RR, Tian TS (2011). Measuring effect size: a robust "
                       "heteroscedastic approach for two or more groups. Journal of Applied Statistics "
                       "38(7):1359-1368.", doi="10.1080/02664763.2010.498507"),
    "box1962": _ref("Box & Tidwell 1962", "Box GEP, Tidwell PW (1962). Transformation of the independent variables. "
                    "Technometrics 4(4):531-550.", doi="10.1080/00401706.1962.10490038"),
    "friendly1994": _ref("Friendly 1994", "Friendly M (1994). Mosaic displays for multi-way contingency tables. "
                         "Journal of the American Statistical Association 89(425):190-200.",
                         doi="10.1080/01621459.1994.10476460"),
})
BASIS['table.show_rows_that_pull_model show="all measures"'] = _b(
    "Every row in table order with DFBETAS (\"pull on <effect>\"), DFFITS (\"pull on own prediction\") and the "
    "covariance ratio (\"pull on errors\"): statsmodels OLSInfluence for outcome=\"numbers\", R "
    "influence.measures() for the other outcomes; the printout counts the rows beyond 2 / sqrt(n), 2 * sqrt(p / n) "
    "and |ratio - 1| above 3 * p / n.",
    "Leave out show= for the rows above Cook's 4 / n only.",
    "Cook's distance sums a row's pull over all effects; DFBETAS shows which effect it moves, DFFITS its own "
    "prediction and the covariance ratio the precision (Belsley, Kuh & Welsch 1980). Their cut-offs are rules of "
    "thumb from the same book, given to flag rows to look at, not to remove.",
    ("belsley1980", "cook1977"), "P5", "Not with grouped_by= (whole groups are checked there); the cut-offs are "
    "printed, not applied.", "published")
BASIS['table.compare_averages_of based_on="trimmed averages"'] = _b(
    "20 % trimmed averages: 2 groups by Yuen's test (SciPy ttest_ind(trim=0.2)), 3 or more by Wilcox's one-way "
    "ANOVA on trimmed averages (R WRS2::t1way(tr = 0.2)), with the explanatory measure of effect size and its "
    "bootstrap interval (100 resamples, seed 1).",
    "\"trimmed averages 10\" (or another percent below 50); based_on=\"ranks\"; the default, Welch's tests on "
    "averages.",
    "Trimmed averages keep the test's power when a few values are extreme or the tails are heavy, where the average "
    "loses it, and 20 % is the amount Wilcox recommends (Wilcox & Keselman 2003; Mair & Wilcox 2020). Yuen 1974 "
    "extends Welch's test to them; the explanatory effect size is Wilcox & Tian 2011's.",
    ("yuen1974", "wilcox2003", "mair2020", "wilcox2011"), "P3",
    "Not with test_method= (other than \"yuen\"), p_value_by=, same_within= or in_order=; 3 or more groups need R; "
    "a Winsorised spread of 0 stops with advice.", "published")
BASIS['table.compare_each_pair_of based_on="trimmed averages"'] = _b(
    "Each pair by Yuen's test of 20 % trimmed averages, R WRS2::lincon(tr = 0.2): intervals that hold for all the "
    "pairs at once, and p-values adjusted by Hochberg's method, lincon's own default.",
    "\"trimmed averages 10\"; based_on=\"ranks\"; the default, Welch's t-tests with Holm's adjustment.",
    "lincon is the follow-up WRS2 gives to the ANOVA on trimmed averages (Mair & Wilcox 2020). Its default, "
    "Hochberg's step-up method (Hochberg 1988), is kept so the numbers match WRS2; it differs from the Holm "
    "adjustment of the default pair tests, and the printout says so.",
    ("mair2020", "hochberg1988", "yuen1974"), "P3",
    "95 % intervals only; not with test_method=, against=, matched_by=, value=, show= or sides=.", "convention")
BASIS['table.compare_before_and_after based_on="trimmed averages"'] = _b(
    "Yuen's test for paired values on 20 % trimmed averages, R WRS2::yuend(after, before, tr = 0.2), two-sided, with "
    "its 95 % interval and the explanatory measure of effect size.",
    "\"trimmed averages 10\"; based_on=\"ranks\" (Wilcoxon signed-rank); the default, the paired t-test.",
    "The paired form of Yuen's trimmed test (Wilcox & Keselman 2003; Mair & Wilcox 2020) keeps its power when a few "
    "changes are extreme; it compares the trimmed averages of the two columns, allowing for the pairing.",
    ("yuen1974", "wilcox2003", "mair2020"), "P3",
    "Two-sided and 95 % only (yuend fixes both); columns of numbers only; a Winsorised spread of 0 stops with "
    "advice.", "convention")
BASIS["table.find_correlation_between allowing_for=, taken_out_of="] = _b(
    "The semi-partial (part) correlation from R ppcor::spcor.test(): allowing_for= is taken out of the column named "
    "in taken_out_of= only.",
    "Leave out taken_out_of= for the partial correlation (taken out of both columns).",
    "The semi-partial correlation, squared, is what one column adds to explaining the other on top of the third, "
    "which the partial correlation does not say (Kim 2015).",
    ("kim2015",), "P3", "taken_out_of= needs allowing_for= and must name one of the two columns.", "convention")
BASIS['table.check_model_of outcome="yes or no" (Box-Tidwell)'] = _b(
    "The Box-Tidwell check of a straight log-odds link: each number column of using= with every value above 0 gets "
    "the column times its log, all in one refit (statsmodels GLM Binomial, as R glm()), and its Wald z is the test.",
    "Draw the column against the log-odds, or fit a curve with curve_for= and with_knots= on explain().",
    "A logistic model assumes each number column is straight on the log-odds scale; the added x log(x) term tests "
    "that (Box & Tidwell 1962; Hosmer, Lemeshow & Sturdivant 2013).",
    ("box1962", "hosmer2013"), "P3", "Columns with 0 or below are left out with a note; only the columns that bend "
    "are named.", "published")
BASIS["draw_share_tiles"] = _b(
    "A mosaic plot from statsmodels graphics.mosaicplot.mosaic: one column of tiles for each x group, as wide as its "
    "share of the rows, the tiles as tall as each colour group's share in it, a gap of 0.01, no words on the tiles.",
    "draw_count_bars(stacked=True) for counts; compare_counts_of() for the test.",
    "Areas proportional to the counts show both the group sizes and the split inside each group, so a link between "
    "the two columns can show as tiles at different heights (Friendly 1994); so does chance, which the test checks.",
    ("friendly1994",), "P3", "Two group columns; a third stops with advice (one chart for each of its groups).",
    "convention")

# book gaps, batch B (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17)
REFERENCES.update({
    "bishop2007": _ref("Bishop et al. 2007", "Bishop YMM, Fienberg SE, Holland PW (2007). Discrete Multivariate "
                       "Analysis: Theory and Practice. Springer, New York (first published 1975).",
                       doi="10.1007/978-0-387-72806-3"),
    "cousineau2005": _ref("Cousineau 2005", "Cousineau D (2005). Confidence intervals in within-subject designs: A "
                          "simpler solution to Loftus and Masson's method. Tutorials in Quantitative Methods for "
                          "Psychology 1(1):42-45.", doi="10.20982/tqmp.01.1.p042"),
    "morey2008": _ref("Morey 2008", "Morey RD (2008). Confidence intervals from normalized data: A correction to "
                      "Cousineau (2005). Tutorials in Quantitative Methods for Psychology 4(2):61-64.",
                      doi="10.20982/tqmp.04.2.p061"),
    "venn1880": _ref("Venn 1880", "Venn J (1880). On the diagrammatic and mechanical representation of propositions and "
                     "reasonings. The London, Edinburgh, and Dublin Philosophical Magazine and Journal of Science "
                     "10(59):1-18.", doi="10.1080/14786448008626877"),
    "thompson2008si": _ref("Thompson & Taylor 2008", "Thompson A, Taylor BN (2008). Guide for the Use of the "
                           "International System of Units (SI). NIST Special Publication 811. National Institute of "
                           "Standards and Technology, Gaithersburg.", doi="10.6028/NIST.SP.811e2008"),
    "benshachar2020": _ref("Ben-Shachar et al. 2020", "Ben-Shachar MS, Ludecke D, Makowski D (2020). effectsize: "
                           "Estimation of effect size indices and standardized parameters. Journal of Open Source "
                           "Software 5(56):2815.", doi="10.21105/joss.02815"),
    "rosenthal1991": _ref("Rosenthal 1991", "Rosenthal R (1991). Meta-Analytic Procedures for Social Research, "
                          "revised edition. Sage, Newbury Park.", doi="10.4135/9781412984997"),
    "chinn2000": _ref("Chinn 2000", "Chinn S (2000). A simple method for converting an odds ratio to effect size for use "
                      "in meta-analysis. Statistics in Medicine 19(22):3127-3131.",
                      doi="10.1002/1097-0258(20001130)19:22<3127::AID-SIM784>3.0.CO;2-M"),
    # centring within groups (the statistics book, chapter 12; cited by table.explain grouped_by=)
    "enders2007": _ref("Enders & Tofighi 2007", "Enders CK, Tofighi D (2007). Centering predictor variables in "
                       "cross-sectional multilevel models: a new look at an old issue. Psychological Methods "
                       "12(2):121-138.", doi="10.1037/1082-989X.12.2.121"),
    "kreft1995": _ref("Kreft et al. 1995", "Kreft IGG, de Leeuw J, Aiken LS (1995). The effect of different forms of "
                      "centering in hierarchical linear models. Multivariate Behavioral Research 30(1):1-21.",
                      doi="10.1207/s15327906mbr3001_1"),
})
BASIS["table.compare_counts_of for_each_group_in= with a list of columns"] = _b(
    "A hierarchical loglinear analysis of the column and the group columns by backward elimination: from the model "
    "with every interaction (the saturated model), each interaction that is not part of a larger one still in the "
    "model is tested by the likelihood-ratio chi-square of R anova() of two nested R MASS::loglm() fits (fitted "
    "until the margins agree to 1e-10); the one with the largest p-value is taken out when that p-value is 0.05 or "
    "more, the model is fitted again, and the steps repeat until every interaction that could go has a p-value "
    "below 0.05. Before the steps, the joint tests of all interactions of K columns and more (K-way and higher); "
    "after them, the final model, every column named, with its likelihood-ratio and Pearson chi-square against the "
    "saturated model. The single columns stay in every model.",
    "Two columns at a time (the chi-square test, show=\"cells\"); explain(outcome=\"counts\") on a table of counts "
    "for one chosen model.",
    "Backward elimination one interaction at a time keeps the models hierarchical, so a term stays with every part "
    "it is made of, and an interaction is tested again once its neighbour is gone (Bishop, Fienberg & Holland 2007; "
    "loglm in Venables & Ripley 2002). Each step compares nested models by the likelihood-ratio chi-square, because "
    "differences of it between nested models follow the chi-square distribution and differences of Pearson's do "
    "not; Pearson's is given only for the fit of the final model. The single columns are kept because their counts "
    "are set by how the rows were collected, not by a link between columns. MASS's own loglm() stops its fitting at "
    "a margin difference of 0.1; a tighter 1e-10 gives the maximum-likelihood fit, the same deviances as a Poisson "
    "GLM.",
    ("bishop2007", "venables2002"), "P3",
    "Not with test_method=, show=, in_order=, p_value_by=, sides= or interval=; each column needs 2 values; cells "
    "below 5 rows get a note, and so does an empty combination of two columns (loglm does not lower the degrees of "
    "freedom for it).", "published")
BASIS["draw_error_bars matched_by="] = _b(
    "Within-subject bars from R Rmisc::summarySEwithin(): each subject's own average is taken out and the grand "
    "average put back (Cousineau 2005), and Morey's (2008) correction sqrt(k / (k - 1)) is applied, for the standard "
    "error or the 95 % confidence interval.",
    "Leave out matched_by= for the bars of independent rows.",
    "With the same subjects at every x, ordinary bars include the differences between subjects, which the comparison "
    "of the x groups does not depend on; the normalised bars leave them out, and Morey's correction makes their "
    "width right (Cousineau 2005; Morey 2008).",
    ("cousineau2005", "morey2008"), "P3",
    "\"standard deviation\" stops with advice; every subject needs one value at each x; not with column=.",
    "published")
BASIS["table.explain neighbours_alike_in_order_of= with grouped_by="] = _b(
    "A linear mixed model with neighbouring rows alike inside each group: R nlme::lme(random = ~ 1 | group, "
    "correlation = corAR1(form = ~ order | group)) by REML, corCAR1 when the gaps are uneven; own_slope_for= "
    "gives random = ~ slope | group. It is compared with the same mixed model without the correlation by anova().",
    "Leave out grouped_by= for generalised least squares (nlme::gls); leave out neighbours_alike_in_order_of= for "
    "the usual mixed model.",
    "Repeated readings of one unit are often more alike when close in time, beyond what the unit's own level "
    "explains; an AR(1) structure inside each group models that (Pinheiro & Bates 2000, chapter 5).",
    ("pinheiro2000",), "P3",
    "One column of groups; order values repeated inside a group are refused; a spread between groups of about 0 "
    "gets a note.", "convention")
BASIS["draw_shared_circles"] = _b(
    "A Venn diagram from matplotlib-venn (venn2, venn3): one circle for each colour group holding the different "
    "values of the column there, the parts sized by their counts and the counts written in.",
    "table.count_different_values_in(..., for_each_group_in=) for the counts alone.",
    "Overlapping circles show at once which values the groups share and which are their own (Venn 1880); sizing the "
    "parts by their counts keeps the picture honest about how many.",
    ("venn1880",), "P3", "2 or 3 groups; more stop with advice; needs the extra simplydata[venn].", "convention")
BASIS["table.change_unit_in"] = _b(
    "Temperatures by SciPy scipy.constants.convert_temperature; other units by the exact factor of SymPy "
    "sympy.physics.units.convert_to (1 mile = 1.609344 km, 1 inch = 2.54 cm, as NIST gives them).",
    "numbers.change_unit for numbers outside a table; change_column(\"x * 1.8 + 32\") for a formula of your own.",
    "Exact factors avoid rounding a factor by hand, and SymPy's definitions follow the SI and NIST SP 811 values "
    "(Thompson & Taylor 2008; Meurer et al. 2017). SymPy's nautical mile is not the international one, so nautical "
    "miles and knots are left out.",
    ("thompson2008si", "meurer2017", "virtanen2020"), "P3",
    "Units of different kinds stop and list the units of the same kind; lengths, masses and the rest need SymPy "
    "(simplydata[exact]).", "published")
BASIS["nums.change_unit"] = _b(
    "The same as table.change_unit_in: SciPy convert_temperature for temperatures, the exact SymPy convert_to factor "
    "for the other units.",
    "table.change_unit_in for a column of a table.",
    "The same parents and the same NIST factors as table.change_unit_in (Thompson & Taylor 2008).",
    ("thompson2008si", "meurer2017"), "P3", "Units of different kinds stop and list the units of the same kind.",
    "published")
BASIS["sdata.find_correlation_from"] = _b(
    "r from a reported statistic by R effectsize: t_to_r (r = t / sqrt(t^2 + df), 95 % interval from the noncentral "
    "t), z_to_r (r = z / sqrt(z^2 + rows), 95 % interval from the normal z), d_to_r (r = d / sqrt(d^2 + 4)) and "
    "oddsratio_to_r (the log odds ratio times sqrt(3) / pi as d, then r).",
    "table.find_correlation_between when the rows are at hand.",
    "These are the usual conversions of meta-analysis (Ben-Shachar et al. 2020); d and the odds ratio take two "
    "groups of the same size, and the odds ratio also a logistic distribution in each group (Chinn 2000), which the "
    "printout says. effectsize's z / sqrt(z^2 + rows) keeps r between -1 and 1; Rosenthal's (1991) z / sqrt(rows), "
    "used in many textbooks, gives a slightly larger r (z = 2.1 on 40 rows: 0.332 against 0.315), which the "
    "printout also says.",
    ("benshachar2020", "chinn2000", "rosenthal1991"), "P3", "Exactly one of t=, z=, d=, odds_ratio=; t= needs degrees_of_freedom=, "
    "z= needs rows=.", "convention")

# book gaps, batch C (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17)
REFERENCES.update({
    "olsson1979": _ref("Olsson 1979", "Olsson U (1979). Maximum likelihood estimation of the polychoric correlation "
                       "coefficient. Psychometrika 44(4):443-460.", doi="10.1007/BF02296207"),
    "olsson1982": _ref("Olsson et al. 1982", "Olsson U, Drasgow F, Dorans NJ (1982). The polyserial correlation "
                       "coefficient. Psychometrika 47(3):337-347.", doi="10.1007/BF02294164"),
    "hartley1950": _ref("Hartley 1950", "Hartley HO (1950). The maximum F-ratio as a short-cut test for heterogeneity "
                        "of variance. Biometrika 37(3/4):308-312.", doi="10.1093/biomet/37.3-4.308"),
})
BASIS['table.compare_averages_of based_on="trimmed averages", for_each_group_in= a list'] = _b(
    "2 group columns: Wilcox's two-way ANOVA on 20 % trimmed averages, R WRS2::t2way(tr = 0.2); 3: the three-way "
    "form, WRS2::t3way; each effect and each interaction gets its Q statistic and WRS2's p-value.",
    "\"trimmed averages 10\"; the default, the ANOVA table of explain(..., table_of_tests=\"type 2\") on averages.",
    "The factorial tests on trimmed averages keep their power when a few values are extreme or the spreads differ, "
    "and are the ones WRS2 gives for these designs (Mair & Wilcox 2020). WRS2 works their p-values out in steps of "
    "0.001, so 0.001 stands for 0.001 or less, and the printout says so.",
    ("mair2020", "wilcox2003"), "P3",
    "2 or 3 group columns, every combination with at least 2 values; 95 % and two-sided only; the pairs stop with "
    "advice (one group column at a time, or find_model_averages_of(..., within_each_group_in=)).", "convention")
BASIS['table.compare_averages_of based_on="trimmed averages", matched_by='] = _b(
    "Wilcox's repeated-measures ANOVA on 20 % trimmed averages, R WRS2::rmanova(tr = 0.2), its degrees of freedom "
    "corrected by WRS2's own estimate from the Winsorised values; names that are not in every group are left out "
    "first, with a note.",
    "\"trimmed averages 10\"; the default, the repeated-measures ANOVA on averages with the Greenhouse-Geisser "
    "correction; compare_matched_columns for ranks.",
    "The test compares the trimmed averages of the same people in every group, and corrects its degrees of freedom "
    "for unequal links between the groups, so it needs no separate check of sphericity (Mair & Wilcox 2020).",
    ("mair2020", "wilcox2003"), "P3",
    "One matched column; a second group column must be a between column (two matched columns stop with advice); "
    "one row for each name in each group.", "convention")
BASIS['table.compare_each_pair_of based_on="trimmed averages", matched_by='] = _b(
    "Each pair by the 20 % trimmed average of each person's differences, R WRS2::rmmcp(tr = 0.2): intervals with "
    "Bonferroni's adjustment, as rmmcp, and p-values adjusted by Hochberg's method (R p.adjust).",
    "\"trimmed averages 10\"; the default, paired t-tests with Holm's adjustment.",
    "rmmcp is the follow-up WRS2 gives to the repeated-measures test on trimmed averages (Mair & Wilcox 2020). Its "
    "own significance column intends Rom's step-up method (Rom 1990), but in WRS2 1.1.7 the step that sets its "
    "critical values reads the group numbers, not the p-values, so simplydata does not use them and adjusts the "
    "p-values with Hochberg's method (Hochberg 1988; R p.adjust), which holds under the same conditions and is a "
    "little more careful. The printout says so, and that it differs from the Holm adjustment of the other pair "
    "tests.",
    ("mair2020", "rom1990", "hochberg1988"), "P5", "95 % intervals only; one group column (a mixed design stops with advice).",
    "starting value")
BASIS['table.compare_averages_of based_on="trimmed averages", matched_by=, for_each_group_in= a list'] = _b(
    "A mixed design on 20 % trimmed averages, R WRS2::bwtrim(tr = 0.2): the between column, the matched column and "
    "their interaction, each with its Q statistic; rows are sorted first so each person sits at the same place in "
    "every group.",
    "\"trimmed averages 10\"; the default, the mixed ANOVA on averages.",
    "bwtrim is WRS2's test for one column between people and one within them (Mair & Wilcox 2020).",
    ("mair2020",), "P3",
    "One between and one matched column; two matched columns stop with advice, and so do the pairs (WRS2's "
    "follow-ups for this design use M-estimators, not trimmed averages); between groups with different numbers of "
    "people stop with advice, because WRS2 1.1.7 bwtrim() then uses the size of the first group for every group.",
    "convention")
BASIS["table.compare_averages_of allowing_for="] = _b(
    "Two groups compared on 20 % trimmed averages at up to 5 points of the other column, R WRS2::ancova(tr = 0.2): "
    "taken from the larger group, the lowest and highest where both groups have at least 12 rows close by (within "
    "one R mad(), the median absolute deviation times 1.4826) and 3 spread by rank between them, a point that comes "
    "twice kept once; intervals that hold for all the points at once, and p-values not adjusted.",
    "p_value_by=\"bootstrap\" (WRS2::ancboot); explain(\"marks\", using=[\"breakfast\", \"hours\"], "
    "table_of_tests=\"type 2\") for the ANCOVA on averages.",
    "The robust ANCOVA makes no assumption that the line of the other column is straight or the same in both "
    "groups: it compares the groups only where both have rows close by (Mair & Wilcox 2020).",
    ("mair2020",), "P3",
    "Only with based_on=\"trimmed averages\" (on averages it stops with the explain advice); 2 groups and one other "
    "column; 95 % and two-sided only; too few rows close by stops with the reason.", "convention")
BASIS['table.compare_averages_of p_value_by="bootstrap"'] = _b(
    "A bootstrap test of 20 % trimmed averages, 599 resamples (resamples=) with R seed 1 (with_seed=): 2 groups R "
    "WRS2::yuenbt, 3 or more WRS2::t1waybt; with allowing_for= WRS2::ancboot, which always uses a fixed seed of its "
    "own, so with_seed= stops there with advice.",
    "p_value_by=\"formula\" (the default); another seed or number of resamples.",
    "The bootstrap-t keeps the error rate closer to the one asked for than the formula when groups are small and "
    "skewed (Mair & Wilcox 2020); 599 is WRS2's own number. The result is random, so the seed is fixed and printed.",
    ("mair2020", "wilcox2003"), "P3",
    "Only with based_on=\"trimmed averages\"; one group column; resamples= a whole number above 0; 95 % only.",
    "published")
BASIS['table.find_correlation_between test_method="hidden bell curves"'] = _b(
    "The correlation of the bell-shaped scales taken to lie behind ordered groups, by maximum likelihood with its "
    "standard error: two groups columns R polycor::polychor (tetrachoric for two values each), a number column and "
    "a groups column polycor::polyserial (biserial for two values).",
    "test_method=\"spearman\" or \"kendall\", which need no hidden scale.",
    "When ordered answers are cut from a hidden bell-shaped scale, the polychoric and polyserial correlations "
    "estimate the correlation of the scales themselves (Olsson 1979; Olsson, Drasgow & Dorans 1982); polycor's "
    "chi-square checks that the scales are bell-shaped together.",
    ("olsson1979", "olsson1982"), "P3",
    "Ordered categories (turn_into_categories(..., in_order=)) or two values; unordered text and two number columns "
    "stop with advice; no sides=, interval= or allowing_for=.", "convention")
BASIS['table.compare_spreads_of test_method="biggest over smallest spread"'] = _b(
    "Hartley's Fmax, the biggest variance over the smallest, with its p-value from Hartley's distribution, R "
    "PMCMRplus::hartleyTest.",
    "Leave out test_method= for Levene's test (no R, any group sizes).",
    "Hartley's ratio is the classic quick check of equal spreads in groups of the same size (Hartley 1950); like "
    "Bartlett's it assumes bell-shaped values, so Levene's test, in the form of Brown & Forsythe 1974, stays the "
    "default.",
    ("hartley1950", "brown1974"), "P3", "Groups of the same size only; groups with no spread stop with advice.",
    "convention")

# book gaps, batch D (design BOOK_GAPS_DESIGN_2026-12-17, approved by Manish 2026-12-17)
REFERENCES.update({
    "henze1990": _ref("Henze & Zirkler 1990", "Henze N, Zirkler B (1990). A class of invariant consistent tests for "
                      "multivariate normality. Communications in Statistics - Theory and Methods 19(10):3595-3617.",
                      doi="10.1080/03610929008830400"),
    "mardia1970": _ref("Mardia 1970", "Mardia KV (1970). Measures of multivariate skewness and kurtosis with "
                       "applications. Biometrika 57(3):519-530.", doi="10.1093/biomet/57.3.519"),
    "royston1983": _ref("Royston 1983", "Royston JP (1983). Some techniques for assessing multivariate normality based "
                        "on the Shapiro-Wilk W. Applied Statistics 32(2):121-133.", doi="10.2307/2347291"),
    "royston1992": _ref("Royston 1992", "Royston P (1992). Approximating the Shapiro-Wilk W-test for non-normality. "
                        "Statistics and Computing 2(3):117-119.", doi="10.1007/BF01891203"),
    "korkmaz2014": _ref("Korkmaz et al. 2014", "Korkmaz S, Goksuluk D, Zararsiz G (2014). MVN: An R package for "
                        "assessing multivariate normality. The R Journal 6(2):151-162.", doi="10.32614/RJ-2014-031"),
    # the statistics book's entries for batch D (DOI looked up in Crossref, the OpenStax pages read, 2026-12-19)
    "austin2004": _ref("Austin & Tu 2004", "Austin PC, Tu JV (2004). Automated variable selection methods for logistic "
                       "regression produced unstable models for predicting acute myocardial infarction mortality. "
                       "Journal of Clinical Epidemiology 57(11):1138-1146.", doi="10.1016/j.jclinepi.2004.04.003"),
    "kirk2023": _ref("Kirk 2023", "Kirk D (2023). Contemporary Mathematics (1st ed.), section 1.2, Subsets. OpenStax, "
                     "Houston, TX.", url="https://openstax.org/books/contemporary-mathematics/pages/1-2-subsets"),
    "strang2016": _ref("Strang & Herman 2016", "Strang G, Herman E (2016). Calculus Volume 2 (1st ed.), section 2.4, "
                       "Arc Length of a Curve and Surface Area. OpenStax, Houston, TX.",
                       url="https://openstax.org/books/calculus-volume-2/pages/2-4-arc-length-of-a-curve-and-surface-area"),
    # the source of MVN's default test (its 6.x code and reference manual: mvn(mvn_test = "hz"); read 2026-12-20)
    "r_mvn": _ref("R MVN manual", "Korkmaz S, Goksuluk D, Zararsiz G. MVN: Multivariate Normality Tests, version 6 "
                  "(R package reference manual, CRAN): mvn(), whose mvn_test is \"hz\" by default.",
                  url="https://CRAN.R-project.org/package=MVN"),
})
BASIS["table.compare_shape_to a list of columns"] = _b(
    "The Henze-Zirkler test of the columns together (R MVN::hz(), MVN's own default, the test MVN::mvn(mvn_test = "
    "\"hz\") runs), on the rows with every cell given.",
    "test_method=\"mardia\" (Mardia's multivariate skewness and kurtosis, two tests, MVN::mardia()) or \"royston\" "
    "(the Shapiro-Wilk test of each column joined into one, MVN::royston(), 4 to 2000 rows); one column at a time "
    "with the one-column tests.",
    "Henze-Zirkler's test is consistent against every alternative and does not change with the units of the columns "
    "(Henze & Zirkler 1990), and it is the default of MVN::mvn() (the MVN 6 reference manual; the package is "
    "described in Korkmaz et al. 2014). Mardia's test looks at skewness and "
    "kurtosis separately (Mardia 1970); Royston's extends Shapiro-Wilk to several columns (Royston 1983, with the "
    "approximation of Royston 1992). The MVN functions are called directly because MVN::mvn() with tidy = TRUE "
    "rounds its results to 3 digits.",
    ("henze1990", "r_mvn", "korkmaz2014", "mardia1970", "royston1983", "royston1992"), "P2",
    "Two or more number columns, each once; more rows than columns; a column with the same value in every row stops; a "
    "column that is a straight-line mix of the others (checked on the columns put on one scale) stops (MVN's "
    "solve(tol = 1e-25) would let it through with meaningless numbers); Royston outside 4 to 2000 rows stops; for_each_group_in=, samples= and with_seed= stop with advice; needs MVN 6.0 or newer.",
    "published")
BASIS['table.find_columns_that_predict test_method="step by step"'] = _b(
    "Stepwise selection by AIC: R stats::step(direction = \"both\", k = 2) from the model with every using= column "
    "(lm, or glm for outcome=\"yes or no\" and \"counts\"), the same steps as MASS::stepAIC(); each step and the "
    "final model's effects with their p-values (summary()).",
    "The lasso (the default), which shrinks instead of choosing in steps; the elastic net.",
    "Stepwise selection by AIC is the textbook procedure (Akaike 1974; Venables & Ripley 2002), and direction = "
    "\"both\" lets a column taken out come back. Its p-values and effects are biased after the search, because the "
    "same data chose the columns (Whittingham et al. 2006; Harrell 2015), which the printout says, pointing to the "
    "lasso; and the columns it keeps can change a lot from sample to sample (Austin & Tu 2004).",
    ("akaike1974", "venables2002", "whittingham2006", "harrell2015", "austin2004"), "P3",
    "At least two columns in using=; with_seed= stops (there is no random part); a text column goes in or out as "
    "one term.", "convention")
# the statistics book's entries for batch D (chapter 2): the textbook sources of the power set and the length of a curve
BASIS['sdata.list_ways_to_choose how_many="all sizes"'] = _b(
    "Every subset, from the empty one to the whole, in SymPy's order: subsets(things, k) for k = 0 to n (the "
    "power set); the ways are counted first (SymPy Pow, 2**n).",
    "A single size with how_many= a number; sdata.count_ways_to_choose(\"all sizes\", out_of=n) counts without "
    "listing.",
    "A set of n things has 2**n subsets, the empty set and the whole set among them (Kirk 2023); SymPy's subsets "
    "and FiniteSet.powerset() list them (Meurer et al. 2017).",
    ("kirk2023", "meurer2017"), "P3",
    "More than 100,000 ways stop, with the count words named; a table of more than 1,000,000 cells (16 things) "
    "stops, asking for fewer things.", "convention")
BASIS["f.find_length_of_curve"] = _b(
    "The exact length of y = f(x) between the two ends: SymPy line_integrate of 1 along Curve([x, f(x)]), which "
    "adds up the length element sqrt(1 + f'(x)**2).",
    "When SymPy finds no exact length, it stops and gives the sdata.find_area_under call that adds up the same "
    "length element as a decimal.",
    "The length of a curve is the integral of sqrt(1 + f'(x)**2) from a to b, for a curve whose slope is smooth "
    "(Strang & Herman 2016, theorem 2.4); SymPy builds and integrates that element itself (Meurer et al. 2017).",
    ("strang2016", "meurer2017"), "P3",
    "One letter; between= with the low end first and finite ends; breaks, corners and ends where the formula is not "
    "a real number stop with advice.", "convention")
