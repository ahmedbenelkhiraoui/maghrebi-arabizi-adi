"""Offline internal consistency checks. No predictions or corpus files needed."""
from collections import defaultdict
import csv
from math import isclose, isfinite
from pathlib import Path
from statistics import mean

from baseline import CMAP, rule_translit

DATA = Path(__file__).resolve().parent / 'results'
SIZES = {'myc_latin':4439, 'narabizi':1286, 'tunizi':2949}


def read(filename, folder=DATA):
    with (folder / (filename+'.csv')).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def check(ok, description):
    if not ok:
        raise ValueError(description)


def same(x, y, label):
    check(isclose(float(x), float(y), rel_tol=0, abs_tol=1e-11), (label, x, y))


def holm(ps):
    remaining = len(ps)
    out = [0.0] * remaining
    largest = 0.0
    for i in sorted(range(remaining), key=ps.__getitem__):
        check(0 <= ps[i] <= 1, "Invalid p-value")
        largest = max(largest, ps[i] * remaining)
        out[i] = min(1, largest)
        remaining -= 1
    return out


def verify():
    check(len(CMAP)==52 and rule_translit('عحقّ غ؟')=='379 gh?', 'Baseline')
    metrics = {}
    matched = 0
    for row in read('metrics'):
        key = tuple(row[k] for k in ('table','condition','scope','quantity'))
        value = float(row['full'])
        check(key not in metrics and isfinite(value), key)
        metrics[key] = value
        if row['saved']:
            check(abs(value - float(row['saved'])) < 0.0000500001, key)
            matched += 1
    check((len(metrics),matched)==(2104,1074),'Metric inventory')
    print(f'{len(metrics)} metrics, {matched} earlier rounded values checked')
    conditions = sorted(c for t,c,k,q in metrics if t=='Table 9' and q=='macro_recall')
    check(len(conditions)==19, 'Condition count')
    scores = {}
    for c in conditions:
        for k,n in SIZES.items():
            total = metrics['counts',c,k,'total']
            correct = metrics['counts',c,k,'correct']
            same(total,n*(1 if c=='SVM' else 5), (c,k))
            check(0 <= correct <= total and correct.is_integer(), (c,k))
            scores[c,k] = correct/total
            same(scores[c,k],metrics['Table 9',c,k,'mean'], (c,k))
        scores[c,'combined'] = mean(scores[c,k] for k in SIZES)
        same(scores[c,'combined'],metrics['Table 9',c,'combined','macro_recall'],c)
    print('Combined macro recall from counts, three observed countries')
    for c in ('C0','C2','C4','S0-dz','F'):
        print(f"  {c:8} {scores[c,'combined']:.3f}")
    for corpus in ('qadi_test','nadi23_test'):
        def f(c,script):
            return metrics['Table 9',c,corpus+'_'+script,'mean']
        check(f('S0-dz','az') < min(f('C4','az'),f('C2','az')), corpus)
        print(f"{corpus} C0 macro-F1 {f('C0','ar'):.3f} -> {f('C0','az'):.3f}")
    groups = defaultdict(list)
    for name in ('main_tests','direct_tests','script_tests'):
        for row in read(name):
            if name=='direct_tests':
                a,b = row['comparison'].split(' - ')
                k = row['scope']
                diff = scores[a,k]-scores[b,k]
                same(diff,metrics['direct tests',row['comparison'],k,'difference'],(a,b,k))
            groups[row.get('family',name)].append((float(row['p_add1']),row['p_holm_add1']))
    check(sorted(map(len,groups.values()))==[8,18,18,18,27,32,36,63], 'Test families')
    bins = {(r['dataset'],r['condition'],int(r['bin_index'])): r for r in read('density_recall')}
    check(len(bins)==48,'Density bin count')
    decisions = {}
    for row in read('density_tests'):
        ds,c,method = (row[k] for k in ('dataset','condition','method'))
        sizes = [341,395,331,219] if ds=='narabizi' else [1242,184,35,18]
        check([int(bins[ds,c,j]['n']) for j in range(4)]==sizes, (ds,c))
        gap = float(bins[ds,c,0]['recall']) - float(bins[ds,c,3]['recall'])
        same(gap,row['gap'],(ds,c,method))
        m = min(int(row['n_le0']),int(row['n_ge0']))
        p = min(1,2*(1+m)/10001)
        same(p,row['p_add1'],(ds,c,method))
        groups[method].append((p,row['holm']))
        sig = float(row['holm']) < .05
        check(sig == (row['significant']=='True'),(ds,c,method))
        check(sig == decisions.setdefault((ds,c),sig),'Sensitivity decision')
    check(len(decisions)==12 and len(groups['original'])==len(groups['paired'])==12,'Density test families')
    for name,rows in groups.items():
        for v,(_,saved) in zip(holm([p for p,_ in rows]),rows):
            same(v,saved,name)
    print('PASS: 19 conditions, 232 primary/secondary tests and 12 paired sensitivity tests.')


def macro_f1(row):
    labels = ('MA','DZ','TN','LY')
    out = []
    for a in labels:
        gold = sum(int(row[f'{a}>{b}']) for b in labels)
        predicted = sum(int(row[f'{b}>{a}']) for b in labels)
        out.append(2*int(row[f'{a}>{a}'])/(gold+predicted) if gold+predicted else 0)
    return mean(out)


def recall(row):
    labels = ('MA','DZ','TN','LY')
    correct = sum(int(row[f'{a}>{a}']) for a in labels)
    return correct/sum(int(row[f'{a}>{b}']) for a in labels for b in labels)


def verify_separate_accounts():
    folder = DATA / 'separate_accounts'
    runs = defaultdict(list)
    for row in read('confusion_counts',folder):
        score = macro_f1 if row['set'].startswith(('qadi','nadi')) else recall
        runs[row['condition'],row['set']].append(score(row))
    scores = {}
    for row in read('metrics',folder):
        c = row['condition']
        for k in ('qadi_ar','qadi_az','nadi23_ar','nadi23_az','myc_arabic','myc_latin','myc_mixed','narabizi','tunizi'):
            check(len(runs[c,k])==5,(c,k))
            scores[c,k] = mean(runs[c,k])
        scores[c,'gap'] = scores[c,'qadi_ar']-scores[c,'qadi_az']
        scores[c,'combined'] = mean(scores[c,k] for k in SIZES)
        for k in ('qadi_ar','qadi_az','gap','nadi23_ar','nadi23_az','myc_arabic','myc_latin','myc_mixed','narabizi','tunizi','combined'):
            same(scores[c,k],row[k],(c,k))
    check(len(scores)==16*11,'Conditions with separate accounts')
    families = defaultdict(list)
    for row in read('tests',folder):
        a,_,b = row['comparison'].partition(' - ')
        k = row['scope']
        same(scores[a,k]-(scores[b,k] if b else 0),row['difference'],(a,b,k))
        low,high = map(float,row['CI95'].strip('[]').split(','))
        check(low <= float(row['difference']) <= high,(a,b,k))
        families[row['family']].append((float(row['p']),row['p_holm']))
    check(sorted(map(len,families.values()))==[2,3,8,11,14],'Families with separate accounts')
    for name,rows in families.items():
        for x,(_,saved) in zip(holm([p for p,_ in rows]),rows):
            same(x,saved,name)
    check(len(read('trainings',folder))==60,'Trainings')
    print(f"QADI with separate accounts, C0 macro-F1 {scores['C0','qadi_ar']:.3f} -> {scores['C0','qadi_az']:.3f}")
    print('PASS: 16 conditions and 38 tests with separate accounts.')


def verify_annotations():
    folder = DATA.parent / 'annotations'
    rows = read('acceptability_250',folder)
    check(len(rows)==250 and len({r['text_id'] for r in rows})==250,'Judged texts')
    for r in rows:
        check(all(r['accepted_'+c] in ('yes','no','unsure') for c in ('MA','DZ','TN','LY')),r['text_id'])
    own = lambda qadi,answer: sum(r['accepted_'+r['corpus_label']]==answer for r in rows if (r['corpus']=='qadi_test')==qadi)
    check([own(False,'yes'),own(False,'no'),own(True,'yes'),own(True,'no')]==[121,4,61,32],'Label country')
    errors = [r['plausible_MA'] for r in read('errors_60',folder)]
    check([errors.count(a) for a in ('yes','no','unsure')]==[19,13,28],'Counted errors')
    print('PASS: 250 judged texts and 60 counted errors.')


if __name__=='__main__':
    verify()
    verify_separate_accounts()
    verify_annotations()
