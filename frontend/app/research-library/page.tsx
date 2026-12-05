import {Suspense} from 'react';
import {ResearchLibrary} from '@/components/ResearchLibrary';
import './library.css';

export const metadata = {title: '研究圖書館'};

export default function ResearchLibraryPage() {
  return <Suspense fallback={<p role="status">正在讀取研究圖書館…</p>}><ResearchLibrary/></Suspense>;
}
