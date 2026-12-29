"""Derive coded analysis variables from the extraction form by fixed keyword rules."""
import csv, re, sys
def has(t, *pats): return any(re.search(p, t, re.I) for p in pats)
def yn(b): return 'Yes' if b else 'No'
def is_nr(v): return v.strip().upper() in ('NR', '', 'NOT REPORTED') or v.strip().upper().startswith('NR ')

SITES = [('Lung', r'lung|NSCLC'), ('Breast', r'breast'), ('Brain', r'brain|glioma|glioblastoma'),
         ('Colorectal', r'colorectal|colon|rectal'), ('Liver', r'liver|hepato'),
         ('Head and neck', r'head\s*(&|and)\s*neck|oral|nasopharyn|laryn'), ('Gastric', r'gastric|stomach'),
         ('Esophageal', r'esophag|oesophag'), ('Pancreatic', r'pancrea'), ('Cervical', r'cervical'),
         ('Ovarian', r'ovarian'), ('Bladder', r'bladder'), ('Kidney', r'kidney|renal')]

# Themes of the limitations that authors state about their own study (column "Limitation").
# A study is counted under a theme when any of its stated limitations matches the pattern.
LIMITATION_THEMES = [
    ('No external, multicentre or prospective validation', r'external validation|externally|prospective|multi-?cent|independent (non-public |institutional )?(cohort|validation)|cross-cohort|internal (validation|split)|no .*validation|needs? .*validation|single-cohort validation|large-scale validation'),
    ('Missing predictors', r'omission|omit|absence of|lack(s|ing)? (of )?(genetic|genomic|molecular|treatment|comorbid|clinical|real|detailed)|missing (chemo|treatment|comorbid|detailed|variables)|exclu(sion|des) of (genetic|other|post)|no (patient-level|surgeon)|biomarker|not (include|available)|incomplete .*treatment|lacks? .*(data|variables|covariates)|missing .*(marker|dosage|comorbid)'),
    ('Retrospective design or selection bias', r'retrospective|selection bias|observational'),
    ('Limited generalisability or population diversity', r'generali[sz]|divers|ethnic|ancestry|race|population|geograph|u\.s\.|china|chinese|asian|european|western|demographic'),
    ('Small sample size', r'small (sample|number|validation|cohort|,)|limited sample|sample size|underpowered|moderate sample|limited dataset scale|few(er)? (events|cases)|low .*event'),
    ('Limited data types', r'modalit|single-scale|ct-only|only .* data types|multimodal|multi-omics|imaging|wsi input|paired'),
    ('Single centre or single data source', r'single[- ]cent|single[- ]institution|single (retrospective )?(database|dataset|cohort)|one cent|only\b.*\b(tcga|seer)|(tcga|seer)[^;]*only|same database'),
    ('Follow-up, endpoint or censoring', r'follow-up|endpoint|non-cancer death|competing|censor|immature|time-varying|longitudinal|proportional hazards|ph assumption'),
    ('Computational cost', r'computation|training (time|cost)|resource'),
    ('Missing data or data quality', r'missing(ness| data)|high missing|batch effect|data quality|miscod|misclass|heterogene|inconsistent|incomplete|noise|scanner|protocol'),
    ('Calibration or evaluation metrics', r'calibrat|confidence interval|time-dependent auc|tauc|c-index'),
    ('Interpretability', r'black[- ]box|interpretab|explainab|opacity|opaque|attribution'),
    ('Scope limited to one cancer type or setting', r'single cancer type|evaluated only on|restricted to (a single|nsclc)|only on\b|other cancer types|proof-of-concept|single-language')]

def code_limitations(text):
    """Return the coded limitation variables for one study."""
    o = {}
    stated = not re.search(r'no explicit limitation', text, re.I)   # entries so marked hold the extractor's notes, not the authors'
    o['Limitations stated by authors'] = yn(stated)
    items = [s.strip() for s in text.split(';') if s.strip()] if stated else []
    o['Limitations stated (n)'] = str(len(items)) if stated else 'NA'
    for name, pat in LIMITATION_THEMES:
        o['Limitation: ' + name] = (yn(any(re.search(pat, s, re.I) for s in items)) if stated else 'NA')
    o['Limitation: Specific to the model or method'] = (yn(any(not any(re.search(pat, s, re.I) for _, pat in LIMITATION_THEMES) for s in items)) if stated else 'NA')
    return o

def code(r):
    o = {'Study Id': r['Study Id'], 'Year': r['Year'].strip()}
    o['Publication type'] = r['Publication type'].strip().capitalize()
    c = r['Country'].strip(); o['Country'] = 'USA' if c == 'United States' else c
    # cancer
    ct = r['Cancer type']
    if has(ct, r'pan[- ]?cancer|multi-cancer'): o['Cancer scope'], o['Cancer site'] = 'Multiple cancers', 'Multiple'
    else:
        main = re.sub(r'\(Also evaluated.*', '', ct)
        hit = [s for s, p in SITES if has(main, p)]
        o['Cancer scope'] = 'Single cancer' if hit else 'Not specified'
        o['Cancer site'] = hit[0] if len(hit) == 1 else ('Not specified' if not hit else ' / '.join(hit))
    # data source
    ds = r['Data source'] + ' || ' + r['Dataset(s)']
    pub = has(ds, r'public|TCGA|GDC|SEER|TCIA|METABRIC|CPTAC|ICGC|GEO\b|GSE\d|cBioPortal|NLST|repositor|registry|consortium|Xena')
    inst = has(ds, r'institution|in[- ]house|hospital|medical records|biobank|cancer center|centre|clinical centers|Institutional')
    o['Data source type'] = 'Public and institutional' if pub and inst else 'Public only' if pub else 'Institutional only' if inst else 'Unclear'
    o['Uses TCGA'] = yn(has(ds, r'TCGA|GDC|Genomic Data Commons'))
    o['Uses SEER'] = yn(has(ds, r'SEER|Surveillance, Epidemiology'))
    # modalities (whole cell)
    m = re.sub(r'\([^()]*\)', ' ', re.sub(r'\([^()]*\)', ' ', r['Data modalities']))
    m = re.sub(r'\(.*$', ' ', m)
    f = {'Clinical': has(m, r'clinical|demograph|EHR|epidemiolog'),
         'Pathology WSI': has(m, r'WSI|whole[- ]slide|H&E|histopatholog|patholog(y|ical) image|pathology-derived'),
         'Radiology imaging': has(m, r'\bCT\b|MRI|PET\b|ultrasound|mammograph|X ray|radiomic|radiolog'),
         'Molecular or omics': has(m, r'genom|transcriptom|RNA|methylation|protein|proteom|metabolom|biomarker'),
         'Other': has(m, r'geographical|public health')}
    for k, v in f.items(): o['Modality: ' + k] = yn(v)
    n = sum(f.values()); o['Modality groups (n)'] = n; o['Multimodal'] = yn(n >= 2)
    # endpoint
    e = r['Survival endpoint']
    o['Endpoint: OS'] = yn(has(e, r'\bOS\b|overall survival'))
    o['Endpoint: DSS/CSS'] = yn(has(e, r'\bDSS\b|\bCSS\b|specific'))
    o['Endpoint: DFS/RFS/PFI'] = yn(has(e, r'\bDFS\b|\bRFS\b|\bDFI\b|\bPFI\b|disease-free|recurrence-free|progression'))
    o['Endpoint unclear or NR'] = yn(has(e, r'^\s*(UNCLEAR|NR)'))
    # outcome formulation
    of = r['Outcome formulation']
    if has(of, r'^\s*UNCLEAR'): cat = 'Unclear'
    elif has(of, r'discrete'): cat = 'Discrete-time'
    elif has(of, r'continuous risk score'): cat = 'Continuous risk score'
    elif has(of, r'continuous[- ]time|RSF predicts survival'): cat = 'Continuous-time likelihood'
    else: cat = 'Other'
    o['Outcome formulation (coded)'] = cat
    o['Classification component'] = yn(has(of, r'classif|binary'))
    # model families
    mf = r['Model family']
    g = {'Cox or penalised Cox': has(mf, r'cox|semi-parametric|linear model|statistical'),
         'Tree ensemble or boosting': has(mf, r'tree|boosting|random survival forest|RSF'),
         'Support vector machine': has(mf, r'support vector|SVM'),
         'Parametric or AFT': has(mf, r'parametric survival|\bAFT\b|accelerated failure|parametric models'),
         'Tabular neural network': has(mf, r'tabular neural|DeepSurv|self-normalizing|autoencoder'),
         'CNN': has(mf, r'\bCNN\b'), 'Transformer': has(mf, r'transformer'),
         'MIL': has(mf, r'\bMIL\b|multiple instance'), 'Graph neural network': has(mf, r'graph neural'),
         'Recurrent neural network': has(mf, r'recurrent')}
    for k, v in g.items(): o['Model: ' + k] = yn(v)
    o['Model: any deep learning'] = yn(has(mf, r'deep|neural|CNN|transformer|MIL|autoencoder|foundation model'))
    # external validation
    ev = r['External validation'].strip()
    o['External validation (coded)'] = ('Yes' if ev.lower().startswith('yes') else 'Partial' if ev.lower().startswith('partial')
        else 'No' if ev.lower() == 'no' else 'Unclear' if ev.upper().startswith('UNCLEAR') else 'Not reported')
    # metrics
    mt = r['Metrics reported']
    o['Metric: C-index'] = yn(has(mt, r"C-index|Harrell|Uno|concordance|Ctd|consistency index"))
    o['Metric: C-index variant stated'] = ('Uno/IPCW' if has(mt, r"Uno|IPCW") else '') 
    v = []
    if has(mt, r"Harrell"): v.append('Harrell')
    if has(mt, r"Uno|IPCW"): v.append('Uno/IPCW')
    if has(mt, r"Antolini|time-dependent c|time-dependent concordance"): v.append('Time-dependent')
    o['Metric: C-index variant stated'] = '; '.join(v) if v else ('Unspecified' if o['Metric: C-index'] == 'Yes' else 'NA')
    o['Metric: time-dependent or integrated AUC'] = yn(has(mt, r'time[- ]dependent AUC|integrated AUC|iAUC|tAUC|\d-year AUC|AUC\(t\)'))
    o['Metric: AUC without a stated time horizon'] = yn(has(mt, r'ROC AUC|AUC \(binary\)|ROC-AUC|AUROC|(^|;)\s*AUC\s*(;|$)|AUC \(Area|AUC/ROC|Accuracy, AUC'))
    o['Metric: Brier or IBS'] = yn(has(mt, r'brier|IBS|prediction error'))
    o['Metric: calibration curve'] = yn(has(mt, r'calibration curve|hosmer'))
    o['Metric: log-rank or Kaplan-Meier'] = yn(has(mt, r'log[- ]rank|kaplan'))
    o['Metric: hazard ratio'] = yn(has(mt, r'hazard ratio'))
    o['Metric: decision curve'] = yn(has(mt, r'decision curve|DCA'))
    o['Metric: classification measures'] = yn(has(mt, r'accuracy|F1|sensitivity|specificity|precision|recall|PPV|NPV|confusion'))
    # calibration column
    cr = r['Calibration reported'].strip()
    o['Calibration reported (coded)'] = 'Yes' if cr.lower().startswith('yes') else 'No' if cr.lower() == 'no' else 'Not reported'
    o['Calibration: curve'] = yn(has(cr, r'calibration curve|calibration plot|hosmer|slope'))
    o['Calibration: Brier or IBS'] = yn(has(cr, r'brier|IBS'))
    # availability
    ca = r['Code availability'].strip()
    o['Code availability (coded)'] = ('Public' if has(ca, r'^public') else 'On request' if has(ca, r'request')
        else 'No' if ca.lower() == 'no' else 'Not reported')
    da = r['Data availability'].strip()
    p = has(da, r'public'); q = has(da, r'request|restricted|not available')
    o['Data availability (coded)'] = ('Public and restricted' if p and q else 'Public' if p else 'Restricted or on request' if q
        else 'No' if da.lower() == 'no' else 'Not reported')
    # fusion
    fs = r['Fusion strategy'].strip()
    if fs.lower() == 'none': o['Fusion (coded)'] = 'None'
    elif fs.upper().startswith('UNCLEAR'): o['Fusion (coded)'] = 'Unclear'
    else:
        lv = [n for n, pt in (('Early', r'early'), ('Intermediate', r'intermediate'), ('Late', r'late|decision-level')) if has(fs, pt)]
        o['Fusion (coded)'] = ' + '.join(lv) if lv else 'Feature-level (level not stated)'
    # censoring handling
    ch = r['Censoring handling']
    o['Censoring: Cox partial likelihood'] = yn(has(ch, r'partial likelihood|cox'))
    o['Censoring: discrete-time likelihood'] = yn(has(ch, r'discrete'))
    o['Censoring: tree splitting'] = yn(has(ch, r'log[- ]rank|tree split|minimal depth'))
    o['Censoring: ranking or other loss'] = yn(has(ch, r'rank|contrastive|parametric|bayesian|quantile|self-supervised|MSE'))
    o['Censoring handling not reported'] = yn(is_nr(ch))
    # missing modality
    mm = r['Missing-modality handling'].strip()
    o['Missing-modality handling (coded)'] = ('Not reported' if is_nr(mm) else 'Complete case analysis' if mm.lower().startswith('complete case')
        else 'Method described')
    # reporting indicators
    for col, name in (('Censoring rate', 'Censoring rate reported'), ('Number of events', 'Number of events reported'),
                      ('Follow up duration', 'Follow-up reported'), ('Hyperparameter tuning', 'Hyperparameter tuning described'),
                      ('Sample size', 'Sample size reported')):
        o[name] = yn(not is_nr(r[col]))
    o['Prior knowledge used'] = yn(r['Prior knowledge'].strip().lower() not in ('none', 'nr', ''))
    ex = r['Explainability method']
    o['Explainability: SHAP'] = yn(has(ex, r'SHAP'))
    o['Explainability: attention or saliency maps'] = yn(has(ex, r'attention|grad-cam|saliency|integrated gradients|heatmap|activation map'))
    o['Explainability: feature importance or coefficients'] = yn(has(ex, r'importance|coefficient|hazard ratio|nomogram|mean decrease'))
    o['Explainability: none reported'] = yn(is_nr(ex))
    o.update(code_limitations(r.get('Limitation', '')))
    o['Eligible for comparative analysis'] = r['Eligible for comparative analysis'].strip()
    return o

if __name__ == '__main__':
    X = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))
    out = [code(r) for r in X]
    with open(sys.argv[2], 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator='\n'); w.writeheader(); w.writerows(out)
    print(len(out), 'studies,', len(out[0]), 'columns')
