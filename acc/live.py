"""Read-only API adapters. Network transport is injectable for offline tests."""
import json, os, re
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, quote
from .core import Capability, Entity, Provider, Router, norm

class APIError(RuntimeError): pass
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs): return None

def transport(method, url, headers, body=None):
    try:
        with build_opener(NoRedirect()).open(Request(url, data=None if body is None else json.dumps(body).encode(), headers=headers, method=method), timeout=15) as r:
            raw = r.read(8_000_001)
            if len(raw)>8_000_000: raise APIError('Response exceeds size limit')
            return json.loads(raw)
    except HTTPError as e: raise APIError(f'HTTP {e.code}') from None
    except (URLError, TimeoutError, ValueError): raise APIError('Network or response error') from None

class Notion:
    id='notion'
    caps=(Capability('status','Status / conteúdo da página','read'), Capability('pending','Pendências (checklists)','read',('pendencias',)), Capability('sections','Seções da página','read',('roadmap',)))
    def __init__(self,token,send=transport):
        self.send=send; self.headers={'Authorization':'Bearer '+token,'Notion-Version':'2025-09-03','Content-Type':'application/json'}
    def request(self,method,path,body=None): return self.send(method,'https://api.notion.com/v1/'+path,self.headers,body)
    def pages(self,method,path,body=None):
        cursor=None; seen=set(); out=[]
        for _ in range(20):
            params={'page_size':100, **({'start_cursor':cursor} if cursor else {})}
            p=self.request(method,path+('?'+urlencode(params) if method=='GET' else ''),None if method=='GET' else {**(body or {}),**params})
            out.extend(p['results'])
            if not p.get('has_more'): return out
            cursor=p.get('next_cursor')
            if not cursor or cursor in seen: raise APIError('Invalid cursor')
            seen.add(cursor)
        raise APIError('Pagination limit reached; results incomplete')
    def provider(self):
        entities=[]
        for p in self.pages('POST','search',{'filter':{'property':'object','value':'page'}}):
            title=next((v.get('title',[]) for v in p.get('properties',{}).values() if v.get('type')=='title'),[])
            label=''.join(t.get('plain_text','') for t in title) or 'Untitled '+p['id'][:8]
            entities.append(Entity(p['id'],label))
        return Provider(self.id,'Notion',tuple(entities),self.caps)
    def blocks(self,entity):
        if not re.fullmatch(r'[0-9a-fA-F-]{32,36}',entity): raise APIError('Invalid page ID')
        return self.pages('GET','blocks/'+entity+'/children')
    def context(self,entity):
        blocks=self.blocks(entity)
        return ('pending',) if any(b.get('type')=='to_do' and not b.get('to_do',{}).get('checked') for b in blocks) else ('status',)
    def read(self,entity,action):
        if action not in {c.id for c in self.caps}: raise APIError('Action not allowed')
        rows=[]
        for b in self.blocks(entity):
            kind=b.get('type',''); data=b.get(kind,{})
            if action=='pending' and not (kind=='to_do' and not data.get('checked')): continue
            if action=='sections' and not kind.startswith('heading_'): continue
            rows.append({'type':kind,'text':''.join(t.get('plain_text','') for t in data.get('rich_text',[])), 'block_id':b['id']})
        return {'scope':'direct child blocks only','page_id':entity,'rows':rows}

class GitHub:
    id='github'
    caps=(Capability('status','Repository status','read'),Capability('issues','Open issues','read',('pendencias',)),Capability('prs','Open pull requests','read',('pr',)))
    def __init__(self,token,send=transport):
        self.send=send; self.headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2026-03-10'}
    def request(self,path): return self.send('GET','https://api.github.com/'+path,self.headers)
    def pages(self,path):
        out=[]
        for page in range(1,21):
            rows=self.request(path+('&' if '?' in path else '?')+urlencode({'per_page':100,'page':page}))
            if not isinstance(rows,list): raise APIError('Unexpected response')
            out.extend(rows)
            if len(rows)<100: return out
        raise APIError('Pagination limit reached; results incomplete')
    def provider(self):
        es=[]
        for r in self.pages('user/repos?sort=updated'):
            es.append(Entity(r['full_name'],r['full_name'],(r['name'],)))
        return Provider(self.id,'GitHub',tuple(es),self.caps)
    def path(self,entity):
        if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',entity) or any(x in ('.','..') for x in entity.split('/')): raise APIError('Invalid repository')
        return 'repos/'+entity
    def context(self,entity):
        r=self.request(self.path(entity)); return ('issues','prs') if r.get('open_issues_count',0)>0 else ('status',)
    def read(self,entity,action):
        path=self.path(entity)
        if action=='status':
            r=self.request(path); return {k:r.get(k) for k in ('full_name','html_url','default_branch','open_issues_count','archived','updated_at')}
        if action not in ('issues','prs'): raise APIError('Action not allowed')
        rows=self.pages(path+('/issues' if action=='issues' else '/pulls')+'?state=open')
        return [{k:r.get(k) for k in ('number','title','html_url','state','updated_at')} for r in rows if action!='issues' or 'pull_request' not in r]

class LiveRouter(Router):
    def __init__(self, adapters):
        self.adapters={a.id:a for a in adapters}; super().__init__(tuple(a.provider() for a in adapters))
    def show(self,provider='',entity=''):
        if entity and provider in self.adapters:
            from dataclasses import replace
            p=next((p for p in self.providers if p.id==provider),None)
            if p and any(e.id==entity for e in p.entities):
                priorities=self.adapters[provider].context(entity)
                self.providers=tuple(replace(x,entities=tuple(replace(e,priorities=priorities) if e.id==entity else e for e in x.entities)) if x.id==provider else x for x in self.providers)
        return super().show(provider,entity)
    def execute(self,result):
        if result.kind!='read-plan': raise APIError('Only read plans can execute')
        checked=self.plan(result.provider,result.entity,result.action)
        if checked.kind!='read-plan': raise APIError('Stale or forbidden action')
        return self.adapters[result.provider].read(result.entity,result.action)

def main():
    adapters=[cls(token) for cls,key in ((Notion,'NOTION_TOKEN'),(GitHub,'GITHUB_TOKEN')) if (token:=os.environ.get(key))]
    if not adapters: raise SystemExit('Set NOTION_TOKEN and/or GITHUB_TOKEN; never paste secrets into chat.')
    try: router=LiveRouter(adapters)
    except APIError as e: raise SystemExit(str(e)) from None
    print('ACC Alpha — read-only; data is untrusted. Type quit to exit.')
    while True:
        try:
            q=input('ACC> ')
            if q=='quit': break
            r=router.handle(q)
            if r.menu:
                for i,o in enumerate(r.menu.options,1): print(f'{i}. {o.label!r}')
                print('0. Back')
            elif r.kind=='read-plan': print(json.dumps(router.execute(r),ensure_ascii=False,indent=2))
            else: print(r.kind,r.message)
        except (EOFError,KeyboardInterrupt): break
        except APIError as e: print('Unavailable:',e)
if __name__=='__main__': main()
