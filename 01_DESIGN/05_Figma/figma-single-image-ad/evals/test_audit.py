"""Offline regression tests. Fixtures are synthetic, never Figma evidence."""
import copy
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('audit_layers', Path(__file__).resolve().parents[1] / 'scripts/audit_layers.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AuditTests(unittest.TestCase):
    def setUp(self):
        def node(key, kind, **extra):
            return dict(id=key, type=kind, name=key, width=100, height=100, visible=True, opacity=1, locked=False, children=[], **extra)
        self.text = node('t', 'TEXT', characters='Uma ideia clara', hasMissingFont=False)
        self.product = node('p', 'RECTANGLE')
        self.bg = node('b', 'RECTANGLE')
        root = node('f', 'FRAME')
        root.update(width=1080, height=1350, children=[self.bg, self.product, self.text])
        self.snapshot = dict(source='synthetic-test', root=root)
        self.manifest = dict(frameId='f', width=1080, height=1350, texts=[dict(role='headline', ids=['t'], expected='Uma ideia clara')], separateElements=[dict(role='produto', id='p'), dict(role='cenario', id='b')])

    def result(self):
        return module.audit(self.snapshot, self.manifest)

    def test_native_layers_pass_only_structure(self):
        r=self.result()
        self.assertTrue(r['structuralPassed'])
        self.assertFalse(r['deliveryApproved'])
        self.assertTrue(r['visualReviewRequired'])
        self.assertFalse(r['provenanceAuthenticated'])

    def test_flattened_headline_fails(self):
        self.text['type']='RECTANGLE'
        self.assertFalse(self.result()['structuralPassed'])

    def test_invisible_text_fails(self):
        self.text['opacity']=0
        self.assertFalse(self.result()['structuralPassed'])

    def test_hidden_parent_fails(self):
        self.snapshot['root']['visible']=False
        self.assertFalse(self.result()['structuralPassed'])

    def test_locked_parent_fails(self):
        self.snapshot['root']['locked']=True
        self.assertFalse(self.result()['structuralPassed'])

    def test_copy_changed_fails(self):
        self.text['characters']='Uma ideia melhor'
        self.assertFalse(self.result()['structuralPassed'])

    def test_linebreak_does_not_change_copy(self):
        self.text['characters']='Uma ideia\nclara'
        self.assertTrue(self.result()['structuralPassed'])

    def test_missing_font_fails(self):
        self.text['hasMissingFont']=True
        self.assertFalse(self.result()['structuralPassed'])

    def test_unverified_font_fails(self):
        del self.text['hasMissingFont']
        self.assertFalse(self.result()['structuralPassed'])

    def test_shared_image_node_fails(self):
        self.manifest['separateElements'][1]['id']='p'
        self.assertFalse(self.result()['structuralPassed'])

    def test_nested_objects_not_independent(self):
        self.snapshot['root']['children'].remove(self.product)
        self.bg['children'].append(self.product)
        self.assertFalse(self.result()['structuralPassed'])

    def test_wrong_dimensions_fails(self):
        self.snapshot['root']['height']=1080
        self.assertFalse(self.result()['structuralPassed'])

    def test_missing_id_fails(self):
        self.manifest['texts'][0]['ids']=['missing']
        self.assertFalse(self.result()['structuralPassed'])

    def test_empty_manifest_inconclusive(self):
        self.manifest.update(texts=[], separateElements=[])
        self.assertFalse(self.result()['structuralPassed'])

    def test_fake_live_label_cannot_approve_delivery(self):
        self.snapshot['source']='figma-live'
        self.assertFalse(self.result()['deliveryApproved'])
        self.assertFalse(self.result()['provenanceAuthenticated'])


if __name__ == '__main__':
    unittest.main()
