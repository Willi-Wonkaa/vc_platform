import React, { useCallback, useState } from 'react';
import { Action } from '../components.jsx';
import { PageHeader, AppearanceIcon } from '../components/Content.jsx';
import { AchievementCard, AchievementPopup } from '../components/Achievement.jsx';

export default function Achievements({ title, profileUrl, minecraft, earned, total, groups }) {
  const [card,setCard]=useState(null);
  const close=useCallback(()=>setCard(null),[]);
  return <>
    <PageHeader title={title} subtitle={'Получено ' + earned + ' из ' + total}
      icon={<AppearanceIcon minecraft={minecraft} name="award" fallback="🏅" />}>
      <Action href={profileUrl} secondary>← В профиль</Action>
    </PageHeader>
    {groups.map((group, index) => <div key={index} className="card achievement-group-card">
      <h3 className="achievement-group-title">{group.title}</h3>
      <div className="achievement-grid">{group.items.map((card, i) => <AchievementCard key={i} card={card} onOpen={setCard} />)}</div>
    </div>)}
    {!groups.length && <div className="card"><p style={{ color: 'var(--text-secondary)', margin: 0 }}>Достижений пока нет.</p></div>}
    <AchievementPopup card={card} onClose={close} />
  </>;
}
