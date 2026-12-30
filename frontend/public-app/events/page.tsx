import {Suspense} from 'react';
import {PublicEvents} from '@/components/PublicEvents';
// Only scripts/build-static.mjs copies public-app/ over app/, so the private service keeps its own /events.
export const metadata={title:'近期產業事件'};
export default function Page(){return <Suspense fallback={<p role="status">正在讀取事件…</p>}><PublicEvents/></Suspense>}
