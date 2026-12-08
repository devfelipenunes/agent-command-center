import unittest
from acc.live import Notion,GitHub,LiveRouter,APIError
from acc.core import Result
ID='a'*32
class Fake:
    def __init__(self): self.calls=[]
    def __call__(self,m,u,h,b=None):
        self.calls.append((m,u,b))
        if 'notion.com' in u:
            if u.endswith('/search'): return {'results':[{'id':ID,'properties':{'Name':{'type':'title','title':[{'plain_text':'Atlas'}]}}}],'has_more':False}
            return {'results':[{'id':'b','type':'to_do','to_do':{'checked':False,'rich_text':[{'plain_text':'Test'}]}}],'has_more':False}
        if '/user/repos?' in u: return [{'full_name':'demo/atlas','name':'atlas'}]
        if '/issues?' in u: return [{'number':1,'title':'Issue'},{'number':2,'pull_request':{}}]
        if '/pulls?' in u: return [{'number':2,'title':'PR'}]
        return {'full_name':'demo/atlas','open_issues_count':2}
class LiveTests(unittest.TestCase):
    def setUp(self): self.f=Fake(); self.r=LiveRouter([Notion('fake',self.f),GitHub('fake',self.f)])
    def test_notion_menu(self): self.assertEqual(self.r.handle('Notion Atlas').menu.options[0].id,'pending')
    def test_github_menu(self): self.assertEqual(self.r.handle('GitHub Atlas').menu.options[0].id,'issues')
    def test_notion_read(self): self.assertEqual(self.r.execute(self.r.handle('Notion Atlas pendencias'))['rows'][0]['text'],'Test')
    def test_github_read(self): self.assertEqual(len(self.r.execute(self.r.handle('GitHub Atlas issues'))),1)
    def test_pr_read(self): self.assertEqual(self.r.execute(self.r.handle('GitHub Atlas prs'))[0]['number'],2)
    def test_forged_write(self):
        with self.assertRaises(APIError): self.r.execute(Result('read-plan',provider='github',entity='demo/atlas',action='delete'))
    def test_forged_entity(self):
        with self.assertRaises(APIError): self.r.execute(Result('read-plan',provider='github',entity='private/other',action='status'))
    def test_no_mutating_calls(self):
        self.r.handle('Notion Atlas'); self.r.execute(self.r.handle('1'))
        self.assertTrue(all(m=='GET' or u.endswith('/search') for m,u,b in self.f.calls))
    def test_path_injection(self):
        with self.assertRaises(APIError): GitHub('fake',self.f).path('../repo')
    def test_notion_invalid_id(self):
        with self.assertRaises(APIError): Notion('fake',self.f).blocks('../secret')
    def test_cursor_loop(self):
        n=Notion('fake',lambda *a:{'results':[],'has_more':True,'next_cursor':'same'})
        with self.assertRaises(APIError): n.provider()
    def test_pagination(self):
        n=Notion('fake',lambda m,u,h,b:{'results':[{'id':'2'}] if b.get('start_cursor') else [{'id':'1'}],'has_more':not b.get('start_cursor'),'next_cursor':'next'})
        self.assertEqual(len(n.pages('POST','search')),2)
