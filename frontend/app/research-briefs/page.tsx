import {ResearchDaily} from '@/components/ResearchDaily';
import './briefs.css';

export const metadata = {title: '每日研究簡報'};

export default function ResearchBriefsPage() {
  return <div className="briefs">
    <header><h1>每日研究簡報</h1></header>
    <ResearchDaily/>
  </div>;
}
