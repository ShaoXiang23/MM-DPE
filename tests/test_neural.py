"""Independent brute-force checks of the structured posterior and Bayes action."""
import importlib.util
import itertools
import unittest
import numpy as np
from helpers import package_arrays

HAS_TORCH=importlib.util.find_spec('torch') is not None


@unittest.skipUnless(HAS_TORCH,'PyTorch not installed; neural tests not executed')
class NeuralTests(unittest.TestCase):
    def test_posterior_against_enumeration(self):
        import torch
        from mm_dpe.decoding import posterior_moments
        rng=np.random.default_rng(8)
        for k in range(1,7):
            m=rng.normal(size=(4,k));draft=rng.random((4,k))>.5;edit=rng.random((4,k))>.3
            valid=np.ones((4,k),bool);edit[draft.sum(1)>3]=True
            prior=rng.normal(size=(4,4))
            ip,cp=posterior_moments(torch.tensor(m),torch.tensor(valid),torch.tensor(prior),torch.tensor(draft),torch.tensor(edit))
            allsets=np.array(list(itertools.product([False,True],repeat=k)))
            for b in range(4):
                legal=(allsets.sum(1)<=3)&((allsets[:,~edit[b]])==draft[b,~edit[b]]).all(1)
                s=allsets[legal];score=s@m[b]+prior[b,s.sum(1)];p=np.exp(score-score.max());p/=p.sum()
                np.testing.assert_allclose(ip[b],p@s,rtol=1e-11,atol=1e-11)
                np.testing.assert_allclose(cp[b],np.array([p[s.sum(1)==j].sum() for j in range(4)]),atol=1e-11)

    def test_bayes_risk_exhaustive(self):
        from mm_dpe.decoding import minimum_risk
        rng=np.random.default_rng(18);k=5
        states=np.array([s for s in itertools.product([0,1],repeat=k) if sum(s)<=3])
        posterior=rng.uniform(size=len(states));posterior/=posterior.sum()
        ip=posterior@states;cp=np.array([posterior[states.sum(1)==j].sum() for j in range(4)])
        chosen,risk=minimum_risk(ip[None],cp[None])
        expected=np.array([np.sum(posterior*(np.maximum(states.sum(1),a.sum())-(states*a).sum(1))) for a in states])
        self.assertAlmostEqual(risk[0],expected.min(),places=12)
        self.assertAlmostEqual(float(np.sum(posterior*(np.maximum(states.sum(1),chosen.sum())-(states*chosen).sum(1)))),expected.min(),places=12)

    def test_editor_shapes_and_candidate_permutation(self):
        import torch
        from mm_dpe.models.editor import ConfidenceEditor
        torch.set_num_threads(1);torch.manual_seed(4)
        a,_=package_arrays()
        from mm_dpe.inputs import FIELDS
        b={name:torch.from_numpy(a[name]) for name in FIELDS}
        net=ConfidenceEditor().eval()
        # Nonzero final readout makes this a substantive equivariance check.
        with torch.no_grad():net.output[-1].weight.normal_(0,.03)
        self.assertEqual(sum(p.numel() for p in net.parameters()),1215299)
        with torch.inference_mode():m,l=net(b)
        self.assertEqual(tuple(l.shape),(3,3,16,3));self.assertTrue(torch.isfinite(l).all())
        perm=[2,0,1]
        candidate_fields={'draft','candidate_mask','prototype_vectors','prototype_present','primary_similarity','secondary_similarity','secondary_rank','editable','X','context','context_valid','primary_probability'}
        swapped={name:value[:,perm] if name in candidate_fields else value for name,value in b.items()}
        with torch.inference_mode():m2,_=net(swapped)
        torch.testing.assert_close(m2,m[:,perm],rtol=2e-5,atol=2e-6)


if __name__=='__main__':unittest.main()

