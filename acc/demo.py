from .core import Capability, Entity, Provider, Router


def fixture():
    status = Capability('status', 'Status', 'read')
    pending = Capability('pending', 'Pendências', 'read', aliases=('pendencias', 'blockers'))
    write = Capability('update', 'Atualizar documentação', 'write', ('atualizar',))
    return Router((
        Provider('notion','Notion',(Entity('atlas','Atlas',('atl',),('pending',)),Entity('apollo','Apollo')), (status,pending,write)),
        Provider('github','GitHub',(Entity('atlas','Atlas'),), (Capability('prs','Pull requests','read',aliases=('pr',)), status)),
        Provider('calendar','Google Calendar',(Entity('personal','Personal'),), (Capability('upcoming','Upcoming','read'),), ('agenda',)),
        Provider('gmail','Gmail',(Entity('inbox','Inbox'),), (Capability('unread','Unread','read'),Capability('send','Send','write'))),
        Provider('drive','Google Drive',(Entity('documents','Documents'),), (Capability('files','Files','read'),)),
        Provider('vercel','Vercel',(Entity('atlas','Atlas'),), (Capability('deployments','Deployments','read'),)),
    ))


def main():
    router = fixture()
    print('ACC demo — fictional data; no external access. Type quit to exit.')
    while True:
        try: command = input('ACC> ')
        except (EOFError, KeyboardInterrupt): break
        if command == 'quit': break
        result = router.handle(command)
        if result.menu:
            print(f'[{result.menu.provider or "Workspace"}/{result.menu.entity}]')
            for i, opt in enumerate(result.menu.options, 1):
                print(f'{i}. {opt.label}' + (' [review required]' if opt.effect != 'read' else ''))
            if result.menu.provider: print('0. Back')
        else: print(result.kind, result.provider, result.entity, result.action, result.message)

if __name__ == '__main__': main()
