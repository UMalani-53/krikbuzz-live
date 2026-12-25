"""Local integration test. Uses an isolated in-memory database."""
import asyncio, os, time, secrets
from aiohttp.test_utils import TestClient, TestServer
from engine import delivery, points, facts

pw = secrets.token_urlsafe()
os.environ.update(DB_PATH=':memory:',LLM_KEY='',ADMIN_EMAIL='admin@example.org',ADMIN_PASSWORD=pw)
import server
import random
random.seed(42)


def unit():
    ball = None
    for x in ['Wd','Nb','4','6','0','1','W','2']:
        ball = delivery(ball,x)
    assert (ball['overs'],ball['runs'],ball['rate'],ball['wickets'])==('1.0',15,15,1)
    assert [points('0-5',x) for x in (5,6,10,11)]==[10,3,3,0]
    ball = None
    for _ in range(120):
        ball = delivery(ball,'0')
    assert ball['ended']
    ball = delivery(ball,'1')
    assert ball['done'] and ball['target']==1
    assert delivery(ball,'W')['game']==2
    print('Cricket and scoring OK')


async def check():
    base = '/api/matches/demo'
    async with TestClient(TestServer(server.app)) as c:
        async def post(path,data,token='',status=200):
            r = await c.post(path,json=data,headers={'Authorization':'Bearer '+token})
            result = await r.json()
            assert r.status==status,(path,r.status,result)
            return result
        async def get(path):
            return await (await c.get(path)).json()
        assert await get('/api/health')=={'status':'ok'}
        fan = dict(email='fan@example.org',password=pw)
        registered = await post('/api/auth/signup',dict(**fan,name='Fan',role='admin'))
        assert registered['user']['role']=='fan'
        token = (await post('/api/auth/login',fan))['token']
        admin = (await post('/api/auth/login',dict(email='admin@example.org',password=pw)))['token']
        await post(base+'/simulate',{},token,403)
        await post(base+'/simulate',{},admin)
        pred = dict(innings=1,over=2,bucket='6-10')
        await post(base+'/predictions',pred,token)
        await post(base+'/predictions',pred,token,409)
        await post(base+'/predictions',dict(pred,over=1),token,409)
        while server.last['legal']<12:
            server.tick()
        assert (await get(base+'/leaderboard'))['leaderboard'][0]['points']==points('6-10',server.last['overRuns'])
        assert (await post(base+'/ask',{'question':'Who is the top scorer?'},token))['answer']==facts((await get(base+'/balls'))['balls'])['top']
        assert 'cannot' in (await post(base+'/ask',{'question':'Who will win?'},token))['answer']
        for q in ["Who is the leading batter?", "- Who is the leading batter?", "Who’s the leading batter?", "•  Who is  the leading batter?"]:
            result=await post(base+'/ask',{'question':q},token)
            balls=(await get(base+'/balls'))['balls']
            assert result['answer']==facts([b for b in balls if b['seq']<=result['seq']])['top']
        print('4 leading batter variants OK without model')
        cursor = (await get('/api/matches'))['matches'][0]['score']['seq']
        async def connect(seq):
            return await c.ws_connect('/ws?matchId=demo&since='+str(seq))
        sockets = await asyncio.gather(*(connect(cursor) for _ in range(50)))
        async def receive(ws,kind='ball'):
            while True:
                msg = await ws.receive_json(timeout=5)
                if msg['type']==kind:
                    return msg
        async def watch(ws):
            delays=[]
            for i in range(1,4):
                b=await receive(ws)
                assert b['seq']==cursor+i
                delays.append(time.time()*1000-b['at'])
            return max(delays)
        worst = max(await asyncio.gather(*(watch(ws) for ws in sockets)))
        print(f'50 clients × 3 scheduled balls. Worst local delay {worst:.1f} ms')
        assert worst<1000
        await asyncio.gather(*(ws.close() for ws in sockets))
        for _ in range(3):
            server.tick()
        seq=cursor+3
        replay=await connect(seq)
        server.tick()
        stored=(await get(base+'/balls?since='+str(seq)))['balls']
        assert len(stored)>=4
        for i,b in enumerate(stored,1):
            assert (await receive(replay))['seq']==b['seq']==seq+i
        await post(base+'/chat',dict(text='you idiot'),token,422)
        for _ in range(4):
            await post(base+'/chat',dict(text='Go Hawks'),token)
        assert (await receive(replay,'chat'))['text']=='Go Hawks'
        await post(base+'/chat',dict(text='one more'),token,429)
        await replay.close()
        async def fake_model(system,data):
            if 'abuse' in system:
                return 'BLOCK'
            if 'lines' in data:
                return 'C'
            if 'choices' in data:
                return 'ABABAABAB'
            return 'top'
        server.model = fake_model
        os.environ['LLM_KEY']='mock'
        await post(base+'/chat',dict(text='Test'),admin,422)
        answer=await post(base+'/ask',dict(question='Who has the most runs so far?'),token)
        assert answer['aiConfirmed'] and 'match high' in answer['answer']
        await server.prepare_ai()
        await server.commentary(server.last)
        assert server.last['ai'] and server.last['commentarySource']=='per_ball_ai'
        os.environ['COMMENTARY_MODE']='per_ball'
        await server.commentary(server.last)
        assert 'Score ' in server.last['commentary']
        await post('/api/auth/logout',{},token)
        await post(base+'/ask',dict(question='Score?'),token,401)
        for path in ['/','/sw.js','/manifest.webmanifest','/cricket.svg']:
            assert (await c.get(path)).status==200
        for path in ['/.env','/match.db','/server.py']:
            assert (await c.get(path)).status==404
        print('Mock model, offline assets and logout checks OK')
        print('Auth, roles, picks, Q&A fallback, replay, chat and rate limits OK')


if __name__=='__main__':
    unit()
    asyncio.run(check())
