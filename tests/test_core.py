import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
from mm_dpe.demo import make_demo,synthetic_case
from mm_dpe.inputs import validate_arrays,load_package
from mm_dpe.io import rttm_text
from helpers import package_arrays


class CoreTests(unittest.TestCase):
    def test_rttm_preserves_partial_sample_and_merges(self):
        text=rttm_text('x',['A'],[0,160,321,500],[[True],[True],[False]])
        self.assertEqual(len(text.splitlines()),1)
        self.assertIn('0.02006250',text)

    def test_package_roundtrip_and_no_pickle(self):
        a,meta=package_arrays()
        with tempfile.TemporaryDirectory() as root:
            root=Path(root);np.savez(root/'x.npz',**a);(root/'x.json').write_text(json.dumps(meta))
            got,other=load_package(root/'x.npz',root/'x.json')
            self.assertEqual(other,meta)
            for key in a:np.testing.assert_array_equal(got[key],a[key])

    def test_reference_field_rejected(self):
        a,meta=package_arrays();a['truth']=a['draft'].copy()
        with self.assertRaises(ValueError):validate_arrays(a,meta)

    def test_bad_geometry_and_prior_rejected(self):
        a,meta=package_arrays();a['owned_intervals'][1,0]=[0,1920]
        with self.assertRaises(ValueError):validate_arrays(a,meta)
        a,meta=package_arrays();a['primary_count'][0,0]=0
        with self.assertRaises(ValueError):validate_arrays(a,meta)

    def test_demo_offline_and_immutable_output(self):
        with tempfile.TemporaryDirectory() as root:
            result=make_demo(Path(root)/'demo')
            self.assertTrue(result['synthetic']);self.assertFalse(result['model_inference'])
            source=Path(result['demo']).read_text(encoding='utf-8')
            self.assertNotIn('https://',source);self.assertNotIn('fetch(',source)
            self.assertTrue((Path(root)/'demo/edited.rttm').is_file())
            with self.assertRaises(FileExistsError):make_demo(Path(root)/'demo')


if __name__=='__main__':unittest.main()

