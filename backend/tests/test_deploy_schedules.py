import asyncio
from prefect.deployments.runner import RunnerDeployment
from app import deploy


def test_registered_schedules_are_bounded_and_direct_deployments_have_none(monkeypatch):
    applied={}
    class Client:
        async def __aenter__(self):return self
        async def __aexit__(self,*args):pass
        async def read_work_pool(self,name):assert name=='industryflow'
    async def apply(self,work_pool_name=None,**kwargs):applied[self.flow_name+'/'+self.name]=self
    monkeypatch.setattr(deploy,'get_client',lambda:Client())
    monkeypatch.setattr(RunnerDeployment,'apply',apply)
    asyncio.run(deploy.configure())
    schedules={name:[getattr(s.schedule,'cron',None) or s.schedule.interval.total_seconds() for s in row.schedules or []]
        for name,row in applied.items()}
    assert schedules=={'official-information/hourly':['7 * * * *'],
        'research-publication/publish':[],'research-publication-reconciliation/minute':[900],
        'source-updates/refresh':[],'source-reconciliation/minute':[900]}
    assert all(row.concurrency_limit==1 for row in applied.values())
