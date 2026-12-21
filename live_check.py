"""Run only on your own deployed instance. Does not create accounts or mutate data."""
import asyncio, sys, time
import aiohttp


async def main(url):
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=100)) as session:
        async def score():
            async with session.get(url+'/api/matches') as r:
                return (await r.json())['matches'][0]['score']['seq']
        first = await score()
        async def connect(n):
            return await session.ws_connect(url+'/ws?matchId=demo&since='+str(n))
        async def ball(ws):
            while True:
                b = await ws.receive_json(timeout=7)
                if b['type']=='ball':
                    return b
        sockets = await asyncio.gather(*(connect(first) for _ in range(50)))
        cutoff = await score()
        async def watch(ws):
            latency = []
            for seq in range(first+1,cutoff+6):
                b = await ball(ws)
                assert b['seq']==seq, (seq,b['seq'])
                if seq>cutoff:
                    latency.append(time.time()*1000-b['at'])
            await ws.close()
            return max(latency)
        worst = max(await asyncio.gather(*(watch(ws) for ws in sockets)))
        print(f'50 clients × 5 live deliveries. Max {worst:.1f} ms. Assumes synchronized clocks.')
        await asyncio.sleep(6)
        async with session.ws_connect(url+'/ws?matchId=demo&since='+str(cutoff+5)) as ws:
            for seq in range(cutoff+6,cutoff+9):
                assert (await ball(ws))['seq']==seq
        print('Reconnect OK')
        assert 0<=worst<1000, 'Check clock sync, network and server latency'


if __name__=='__main__':
    asyncio.run(main(sys.argv[1].rstrip('/')))
