import {Suspense} from 'react';
import {RackExplorer} from '@/components/RackExplorer';
import './rack.css';

export const metadata = {title: 'GB300 NVL72 機櫃圖解'};

export default function RackPage() {
  return <Suspense fallback={<p role="status">正在讀取機櫃…</p>}><RackExplorer/></Suspense>;
}
