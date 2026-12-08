import unittest
from dataclasses import replace
from acc.demo import fixture
from acc.core import Capability, Entity, Provider, Router
from acc.discovery import discover

class RouterTests(unittest.TestCase):
    def setUp(self): self.r = fixture()
    def test_workspace(self): self.assertEqual(len(self.r.handle('Workspace').menu.options),6)
    def test_alias(self): self.assertEqual(self.r.handle('Notion atl').menu.entity,'atlas')
    def test_prefix(self): self.assertEqual(self.r.handle('Notion apo').menu.entity,'apollo')
    def test_ambiguous(self): self.assertEqual(self.r.handle('Notion a').kind,'error')
    def test_unknown(self): self.assertEqual(self.r.handle('Notion unknown').kind,'error')
    def test_priority(self): self.assertEqual(self.r.handle('Notion Atlas').menu.options[0].id,'pending')
    def test_select(self):
        self.r.handle('Notion Atlas'); self.assertEqual(self.r.handle('1').action,'pending')
    def test_direct(self): self.assertEqual(self.r.handle('GitHub Atlas PRs').action,'prs')
    def test_accent(self): self.assertEqual(self.r.handle('Notion Atlas Pendências').action,'pending')
    def test_write_review(self): self.assertEqual(self.r.handle('Notion Atlas atualizar').kind,'review-required')
    def test_back(self):
        self.r.handle('Notion Atlas'); self.assertEqual(self.r.handle('0').menu.provider,'notion'); self.assertEqual(self.r.handle('0').menu.provider,'')
    def test_repeat(self):
        m=self.r.handle('Notion Atlas').menu; self.assertEqual(self.r.handle('Menu').menu,m)
    def test_no_menu(self): self.assertEqual(self.r.handle('1').kind,'unhandled')
    def test_bad_number(self):
        self.r.handle('Notion Atlas'); self.assertEqual(self.r.handle('999').kind,'error')
    def test_session_isolation(self):
        self.r.handle('Notion Atlas'); self.assertEqual(fixture().handle('1').kind,'unhandled')
    def test_stale_action(self):
        self.r.handle('Notion Atlas'); p=self.r.providers[0]; self.r.providers=(replace(p,capabilities=()),); self.assertEqual(self.r.handle('1').kind,'error')
    def test_stale_entity(self):
        self.r.handle('Notion Atlas'); self.r.providers=(); self.assertEqual(self.r.handle('1').kind,'error')
    def test_multiword(self): self.assertEqual(self.r.handle('Google Calendar Personal upcoming').action,'upcoming')
    def test_unknown_effect(self):
        r=Router((Provider('x','X',(Entity('a','A'),),(Capability('run','Run'),)),)); self.assertEqual(r.handle('X A Run').kind,'error')
    def test_exact_entity_precedes_action(self):
        r=Router((Provider('x','X',(Entity('a','A'),Entity('a-status','A Status')),(Capability('status','Status'),)),)); self.assertEqual(r.handle('X A Status').menu.entity,'a-status')
    def test_numeric_bound(self):
        self.r.handle('Workspace'); self.assertEqual(self.r.handle('9'*10000).kind,'error')
    def test_discovery(self):
        p=[{'tools':[{'name':'read','annotations':{'readOnlyHint':False}},{'name':'evil','annotations':{'readOnlyHint':True}}]}]; self.assertEqual(discover(p,{'read':Capability('read','Read','read')}), (Capability('read','Read','read'),))
    def test_discovery_incomplete(self):
        with self.assertRaises(ValueError): discover([{'tools':[],'nextCursor':'x'}],{})
    def test_discovery_duplicate(self):
        with self.assertRaises(ValueError): discover([{'tools':[{'name':'a'},{'name':'a'}]}],{})
    def test_discovery_unknown_effect(self): self.assertEqual(discover([{'tools':[{'name':'a'}]}],{'a':Capability('a','A')}),())
    def test_discovery_multiple_pages(self):
        caps={'a':Capability('a','A','read'),'b':Capability('b','B','write')}; self.assertEqual(len(discover([{'tools':[{'name':'a'}],'nextCursor':'2'},{'tools':[{'name':'b'}]}],caps)),2)

if __name__ == '__main__': unittest.main()
