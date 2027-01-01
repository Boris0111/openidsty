"""Reindex preserved events against published stable identities; no fetching or publishing."""
import argparse,json
from collections import defaultdict
from sqlalchemy import select,text
from sqlalchemy.orm import Session
from .research_db import writer_engine
from .models import Event,Source
from .source_ingestion import company_mappings,company_matcher,link_events

SAMPLES=5


def reindex(engine=None,after=0,limit=100000):
    engine=engine or writer_engine();last=after;count=0
    with engine.connect().execution_options(isolation_level='AUTOCOMMIT') as guard:
        if not guard.execute(text('SELECT pg_try_advisory_lock(38109081)')).scalar_one():return {'status':'skipped_overlap'}
        try:
            with Session(engine) as session:
                release=session.execute(text("SELECT h.release_id FROM research.release_head h JOIN research.research_releases r USING(release_id) WHERE r.status='published'")).scalar_one_or_none()
                if not release:return {'status':'no_published_release','indexed':0}
                mapping=company_mappings(session,release);matcher=company_matcher(session,release)
                definitions={source.id:{**(source.data or {}),'id':source.id} for source in session.scalars(select(Source))}
                while count<limit:
                    batch=list(session.scalars(select(Event).where(Event.id>last).order_by(Event.id).limit(min(500,limit-count)).with_for_update()))
                    if not batch:break
                    grouped=defaultdict(list)
                    for event in batch:grouped[event.source_id].append(event)
                    for sid,events in grouped.items():link_events(session,definitions.get(sid,{'id':sid}),None,mapping,release,events=events,matcher=matcher)
                    last=batch[-1].id;count+=len(batch);session.commit()
                more=session.execute(select(Event.id).where(Event.id>last).limit(1)).first() is not None
                return {'status':'complete' if not more else 'partial','indexed':count,'last_id':last,'truncated':more,'mapping_release_id':str(release)}
        finally:
            try:guard.execute(text('SELECT pg_advisory_unlock(38109081)'))
            except Exception:guard.invalidate()


def compare(engine=None):
    """What reindexing would change in the companies mentioned, per company; the transaction is read-only."""
    with Session(engine or writer_engine()) as session:
        session.execute(text('SET TRANSACTION READ ONLY'))
        release=session.execute(text("SELECT h.release_id FROM research.release_head h JOIN research.research_releases r USING(release_id) WHERE r.status='published'")).scalar_one_or_none()
        if not release:return {'status':'no_published_release','companies':[]}
        mapping,matcher=company_mappings(session,release),company_matcher(session,release)
        names=dict(session.execute(text("SELECT entity_id,name FROM research.entity_snapshots WHERE release_id=:release AND kind='company'"),{'release':release}).all())
        current=defaultdict(set)
        for event_id,company in session.execute(text("SELECT event_id,entity_id FROM research.event_entity_links WHERE relevance='mention'")):
            if company in names:current[event_id].add(company)
        rows=defaultdict(lambda:{'before':0,'after':0,'added':0,'removed':0,'added_samples':[],'removed_samples':[],'ticker_only':[]})
        checked=changed=0
        for event in session.execute(select(Event.id,Event.ticker,Event.title,Event.body).order_by(Event.id.desc()).execution_options(yield_per=500)):
            subject=mapping.get(event.ticker)
            found={company:terms for company,terms in matcher.find(event.title+' '+event.body).items() if company!=subject}
            before=current.get(event.id,set());checked+=1;changed+=before!=set(found)
            for company in before|set(found):
                row=rows[company];row['before']+=company in before;row['after']+=company in found
                for change,members in (('added',set(found)-before),('removed',before-set(found))):
                    if company in members:
                        row[change]+=1
                        if len(row[change+'_samples'])<SAMPLES:row[change+'_samples'].append(event.title)
                # A letter ticker is the weakest evidence, so every event that rests on one alone is listed.
                if company in found and all(term.isalpha() and term in matcher.tickers for term in found[company]):row['ticker_only'].append(event.title)
        companies=[{'id':company,'name':names[company],**row} for company,row in rows.items()]
        return {'status':'complete','events':checked,'events_changed':changed,'mapping_release_id':str(release),
            'companies':sorted(companies,key=lambda row:(-row['added']-row['removed'],row['id']))}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--after',type=int,default=0);parser.add_argument('--limit',type=int,default=100000)
    parser.add_argument('--compare',action='store_true',help='report the company mentions that would change, without writing')
    args=parser.parse_args()
    if args.after<0 or not 1<=args.limit<=100000:parser.error('after must be nonnegative and limit 1..100000')
    if args.compare:print(json.dumps(compare(),ensure_ascii=False,indent=2));return
    print(json.dumps(reindex(after=args.after,limit=args.limit)))


if __name__=='__main__':main()
