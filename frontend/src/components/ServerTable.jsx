import React, { useCallback, useEffect, useRef, useState } from 'react';
import { DataTable } from './DataTable.jsx';

// Server searches before pagination; only a preference, never rows, is stored.
export function useServerTable(initial, url, owner) {
  const [data, setData] = useState(initial);
  const [query, setQuery] = useState(initial.query);
  const [role, setRole] = useState(initial.role);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);
  const active = useRef(null);
  const current = useRef(initial);
  const preference = 'vc:full-table:v1:' + owner + ':' + url;

  const load = useCallback(async ({q,r,all,page,append=false}) => {
    active.current?.abort();
    const controller = new AbortController();
    active.current = controller;
    setBusy(true);
    setError(false);
    try {
      const endpoint = new URL(url, location.origin);
      endpoint.searchParams.set('table_owner', owner);
      if (q) endpoint.searchParams.set('q', q);
      if (r) endpoint.searchParams.set('role', r);
      if (all) endpoint.searchParams.set('all', '1');
      else if (page) endpoint.searchParams.set('page', String(page));
      const response = await fetch(endpoint, {headers:{'X-VC-Table-Format':'json'},signal:controller.signal});
      if (!response.ok || response.redirected) throw new Error('Table request failed');
      const result = await response.json();
      if (!Array.isArray(result.rows) || !Number.isInteger(result.total) ||
          (all && (result.nextPage !== null || result.rows.length !== result.total))) throw new Error('Incomplete table response');
      if (active.current !== controller) return;
      if (append) result.rows = [...new Map([...current.current.rows,...result.rows].map(row=>[row.id,row])).values()];
      current.current = result;
      setData(result);
      if (all && !q && !r) {
        try {localStorage.setItem(preference,'1');} catch {}
      }
    } catch (err) {
      if (active.current === controller && err.name !== 'AbortError') setError(true);
    } finally {
      if (active.current === controller) {active.current=null;setBusy(false);}
    }
  },[url,owner,preference]);

  const normalized=query.trim().replace(/\s+/g,' ').slice(0,255);
  useEffect(()=>{
    active.current?.abort();
    active.current=null;
    if (normalized===current.current.query && role===current.current.role) {setBusy(false);return;}
    setBusy(true);
    const timer=setTimeout(()=>load({q:normalized,r:role,all:true}),200);
    return ()=>clearTimeout(timer);
  },[normalized,role,load]);
  useEffect(()=>{
    try {
      if (localStorage.getItem(preference)==='1' && initial.nextPage) load({q:initial.query,r:initial.role,all:true});
    } catch {}
    return ()=>{active.current?.abort();active.current=null;};
  },[load,preference]);

  const all=()=>load({q:normalized,r:role,all:true});
  const more=()=>{
    if (!active.current && data.nextPage && normalized===data.query && role===data.role)
      load({q:data.query,r:data.role,page:data.nextPage,append:true});
  };
  return {data,query,setQuery,role,setRole,busy,error,all,more,stale:normalized!==data.query||role!==data.role};
}

function initialFilter(type) {
  if(type==='number') return {type,min:null,max:null};
  if(type==='set') return {type,mode:'include',picked:new Set()};
  return {type:'values',excluded:new Set()};
}

function FilterControl({column,filter,onChange,rows}) {
  const type=column.filterType;
  const current=filter||initialFilter(type);
  const values=[...new Set(rows.flatMap(row=>type==='set'?window.VCTableOrder.cellSet(column.filterValue(row)):[String(column.filterValue(row)??'')]))].sort((a,b)=>a.localeCompare(b,'ru'));
  function toggle(key,value,checked) {
    const next=new Set(current[key]);
    if(checked) next.add(value);else next.delete(value);
    onChange({...current,[key]:next});
  }
  return <details className="server-table-filter">
    <summary>{column.mobileLabel||column.label}</summary>
    <button type="button" className="btn secondary btn-sm" onClick={()=>onChange(initialFilter(type))}>Сбросить</button>
    {type==='number'?<div className="rtt-filter-range">
      {[['min','от'],['max','до']].map(([key,label])=><label key={key}>{label} <input type="number" step="any"
        value={current[key]??''} onChange={e=>onChange({...current,[key]:e.target.value===''?null:Number(e.target.value)})}/></label>)}
    </div>:<>
      {type==='set'&&<div className="rtt-filter-modes">{['include','exclude'].map(mode=><label key={mode}>
        <input type="radio" name={'filter-'+column.key} checked={current.mode===mode} onChange={()=>onChange({...current,mode})}/>
        {mode==='include'?'Есть любой из':'Нет ни одного из'}</label>)}</div>}
      {type==='values'&&<button type="button" className="btn secondary btn-sm" onClick={()=>onChange({...current,excluded:new Set(values)})}>Снять все</button>}
      <div className="rtt-filter-list">{values.map(value=><label key={value}>
        <input type="checkbox" checked={type==='set'?current.picked.has(value):!current.excluded.has(value)}
          onChange={e=>toggle(type==='set'?'picked':'excluded',value,type==='set'?e.target.checked:!e.target.checked)}/> {value||'(пусто)'}</label>)}</div>
    </>}
  </details>;
}

export function ServerTable({initial,url,owner,columns,id,placeholder,roles,tableClass,cardStyle}) {
  const state=useServerTable(initial,url,owner);
  const [filters,setFilters]=useState({});
  const sentinel=useRef(null);
  const {data,busy,error,stale}=state;
  useEffect(()=>{
    if(!sentinel.current||!data.nextPage||busy||error||stale||!window.IntersectionObserver)return;
    const observer=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting))state.more();},{rootMargin:'400px'});
    observer.observe(sentinel.current);
    return ()=>observer.disconnect();
  },[data,busy,error,stale]);
  const order=window.VCTableOrder;
  const available=columns.filter(c=>c.filterType);
  const complete=!data.nextPage&&data.rows.length===data.total&&!stale;
  const passes=row=>available.every(c=>!filters[c.key]||order.passesFilter(c.filterValue(row),filters[c.key]));
  const active=Object.values(filters).some(order.filterActive);
  const rows=stale?[]:data.rows;
  return <>
    <form className="card table-search-bar" method="get" action={url} onSubmit={e=>{e.preventDefault();state.all();}}>
      <input type="search" name="q" value={state.query} maxLength={255} placeholder={placeholder} aria-label={placeholder} onChange={e=>state.setQuery(e.target.value)}/>
      <select name="role" aria-label="Фильтр по роли" value={state.role} onChange={e=>state.setRole(e.target.value)}>
        {roles.map(r=><option key={r.value} value={r.value}>{r.label}</option>)}
      </select><button type="submit" className="btn secondary">Найти</button>
    </form>
    <DataTable {...{id,columns,tableClass,cardStyle}} rows={rows} rowFilter={complete?passes:undefined} busy={busy}
      emptyText={busy?'Поиск по всей базе…':error?'Не удалось загрузить таблицу.':'Совпадений не найдено.'}
      toolbar={<>
        <div className="table-load-tools">
          <span role="status">{error?'Не удалось загрузить. Повторите загрузку.':busy?'Загрузка…':'Найдено: '+data.total+' · Показано: '+data.rows.length}</span>
          {(!complete||error)&&<button type="button" className="btn secondary btn-sm" disabled={busy} onClick={state.all}>Подгрузить всё</button>}
          {data.nextPage&&!error&&!stale&&<button type="button" className="btn secondary btn-sm" disabled={busy} onClick={state.more}>Показать ещё</button>}
        </div>
        <div className="report-tools">{!complete?<button type="button" className="btn secondary btn-sm" disabled={busy} onClick={state.all}>Загрузить все для фильтров</button>:
          <div className="rtt-cols">{available.map(column=><FilterControl key={column.key} {...{column,rows}} filter={filters[column.key]}
            onChange={value=>setFilters(previous=>({...previous,[column.key]:value}))}/>)}
            {active&&<><span role="status">По фильтрам: {rows.filter(passes).length}</span><button type="button" className="btn secondary btn-sm" onClick={()=>setFilters({})}>Сбросить фильтры</button></>}
          </div>}</div>
      </>} afterTable={<div ref={sentinel} className="infinite-scroll-sentinel"/>}/>
  </>;
}
