import unittest
import numpy as np
from analysis import density, metrics
from baseline import CMAP, rule_translit
from verify import holm, macro_f1, recall


class AnalysisTest(unittest.TestCase):
    def test_map(self):
        self.assertEqual(len(CMAP),52)
        self.assertEqual(rule_translit("قَلب شّ خ؟،؛ A9"),"9alb ch kh?,; A9")
        self.assertEqual(rule_translit("أإ ي ث ع ح"),"ai i t 3 7")
        self.assertEqual(rule_translit("".join(CMAP)),"".join(CMAP.values()))

    def test_pooled(self):
        p = [np.eye(4)[[j]*n][None,:,:] for j,n in [(0,5),(1,3),(3,1)]]
        for balanced in (False,True):
            v = metrics.pooled(p,balanced)
            np.testing.assert_allclose(v['recall'],[[1,1,0]])
            np.testing.assert_allclose(v['macro_recall'],[2/3])

    def test_statistics(self):
        y = np.arange(4)
        p = np.stack([y]*5)
        obs,d = metrics.bootstrap_paired(p,p,y,metrics.macro_f1,B=10)
        self.assertEqual(obs,0)
        self.assertEqual(metrics.summarize_family([d])[0][1:],(1,1))
        self.assertAlmostEqual(metrics.p_add1(np.ones(10000)),2/10001)
        np.testing.assert_allclose(holm([.05,.01,.02]),[.05,.03,.04])
        obs,d = metrics.bootstrap_distinct_items(p,y,p[:,:2],y[:2],B=10)
        self.assertEqual(obs,0)
        self.assertTrue((d==0).all())

    def test_counts(self):
        labels = ('MA','DZ','TN','LY')
        row = {f'{a}>{b}':int(a==b) for a in labels for b in labels}
        self.assertEqual((macro_f1(row),recall(row)),(1,1))
        row['MA>MA'],row['MA>DZ'] = 0,1
        self.assertAlmostEqual(macro_f1(row),(0+2/3+1+1)/4)
        self.assertAlmostEqual(recall(row),.75)

    def test_density(self):
        lines = ['# text = sample','1\t_\t_\t_\t_\t_\t_\t_\t_\tLangO=fr',
                 '2\t_\t_\t_\t_\t_\t_\t_\t_\tlango=fr']
        _,n,fr,extra,_=next(density.parse_ud('\n'.join(lines)))
        self.assertEqual((n,fr,extra),(2,1,1))
        np.testing.assert_array_equal(density.density_bins([0,.01,.25,.5,1]),[0,1,1,2,3])
        keys=['narabizi','myc_mixed']
        idx={k:np.repeat(np.arange(4),2) for k in keys}
        x={k:np.zeros((6,5,8),int) for k in keys}
        for k in keys:
            x[k][:,:,:2]=1
        tests,means=density.evaluate(idx,x,B=32)
        self.assertEqual((len(tests),len(means)),(24,48))
        self.assertTrue((tests.gap==1).all())
