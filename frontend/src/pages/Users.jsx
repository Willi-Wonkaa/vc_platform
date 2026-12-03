import React from 'react';
import { Pill } from '../components.jsx';
import { TelegramLink } from '../components/Content.jsx';
import { ServerTable } from '../components/ServerTable.jsx';

const text=(key,label)=>({key,label,sortValue:r=>r[key],render:r=>r[key]??'—'});
const columns=[
  {...text('last','Фамилия'),render:r=><a href={r.href} className={'role-badge '+(r.blacklisted?'role-blacklist':r.role==='manager'?'role-manager':r.role==='team_lead'?'role-team-lead':'role-volunteer')}>{r.last||'—'}</a>},
  text('first','Имя'),text('middle','Отчество'),
  {...text('age','Возраст'),filterType:'number',filterValue:r=>r.age??''},
  {key:'role',label:'Роль',sortValue:r=>r.role==='manager'?2:r.role==='team_lead'?1:0,filterType:'values',
    filterValue:r=>r.roleLabel+(r.blacklisted?'Чёрный список':''),render:r=><><Pill tone={r.roleTone}>{r.roleLabel}</Pill>{r.blacklisted&&<Pill tone="danger">Чёрный список</Pill>}</>},
  {...text('telegram','Telegram'),render:r=><TelegramLink name={r.telegram}/>},
  {...text('contacts','Способ связи'),filterType:'set',filterValue:r=>r.contacts},
  {key:'lastDay',label:'Посл. мероприятие',cellClass:'mono',sortValue:r=>r.lastDaySort,render:r=>r.lastDay},
  {key:'hours',label:<>Часов<br/><span className="th-sub">сезон / всё время</span></>,mobileLabel:'Часов (сезон / всё)',headerClass:'col-center',cellClass:'col-center mono',sortValue:r=>r.hours,filterType:'number',filterValue:r=>r.hours,render:r=>r.hoursDisplay},
  {key:'events',label:<>Мероприятия<br/><span className="th-sub">сезон / всё время</span></>,mobileLabel:'Мероприятия (сезон / всё)',headerClass:'col-center',cellClass:'col-center mono',sortValue:r=>r.events,filterType:'number',filterValue:r=>r.events,render:r=><>{r.eventsDisplay} <span className="muted" title="смены: сезон / всё">· {r.shiftsDisplay} см.</span></>},
];
const roles=[{value:'',label:'Все роли'},{value:'volunteer',label:'Волонтёры'},{value:'team_lead',label:'Тим-лидеры'},{value:'manager',label:'Менеджеры'}];

export default function Users({url,owner,bird,...initial}) {
  return <><h1>Пользователи</h1><div className="mc-ornament-anchor" data-mc-ornament="bird">
    <ServerTable {...{initial,url,owner,columns,roles}} id="users-table" tableClass="users-table"
      cardStyle={{padding:0,overflow:'hidden'}} placeholder="Поиск по фамилии, имени, отчеству, Telegram…"/>
    {bird&&<img className="mc-table-bird" src={bird} alt="" aria-hidden="true"/>}
  </div></>;
}
