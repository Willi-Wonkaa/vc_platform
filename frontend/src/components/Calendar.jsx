import React, { useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';

const dates = () => window.CalendarUtils;
const firstMonth = date => new Date(date.getFullYear(), date.getMonth(), 1);
const shiftMonth = (date, step) => new Date(date.getFullYear(), date.getMonth() + step, 1);

function MonthGrid({view, onView, classes, onPick, years = false, hidden = false}) {
  const [yearOpen, setYearOpen] = useState(false);
  const yearList = useRef(null);
  const {year,month,offset,days} = dates().monthGrid(view);
  const currentYear = new Date().getFullYear();
  useEffect(() => {
    if (yearOpen) yearList.current?.querySelector('.selected')?.scrollIntoView({block:'center'});
  }, [yearOpen]);
  return <div className="cal datepicker-inline" hidden={hidden}>
    <div className="cal-head">
      <button type="button" title="Предыдущий месяц" onClick={()=>onView(shiftMonth(view,-1))}>‹</button>
      <span className="cal-head-title">{dates().MONTHS[month]} {years ?
        <button type="button" className="cal-year-btn" aria-expanded={yearOpen} onClick={()=>setYearOpen(v=>!v)}>{year}</button> : year}</span>
      <button type="button" title="Следующий месяц" onClick={()=>onView(shiftMonth(view,1))}>›</button>
    </div>
    {years && <div ref={yearList} className="cal-year-list" hidden={!yearOpen}>
      {Array.from({length:106},(_,i)=>currentYear+5-i).map(y=><div key={y} role="button" tabIndex={0}
        className={'cal-year-option'+(year===y?' selected':'')} onClick={()=>onView(new Date(y,month,1))}
        onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();onView(new Date(y,month,1));}}}>{y}</div>)}
    </div>}
    <div className="cal-grid">
      {dates().DOW.map(d=><div key={d} className="dow">{d}</div>)}
      {Array.from({length:offset},(_,i)=><div key={'empty'+i} className="day empty"/>)}
      {days.map(d=><div key={dates().toISO(d)} role="button" tabIndex={0} aria-label={dates().fmt(d)}
        className={['day',...classes(d),dates().sameDay(d,new Date())?'today':''].filter(Boolean).join(' ')}
        onClick={()=>onPick(d)} onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();onPick(d);}}}>{d.getDate()}</div>)}
    </div>
  </div>;
}

function useOutside(open, close, contains) {
  useEffect(()=>{
    if(!open)return;
    function click(e){if(!contains(e.target))close();}
    function key(e){if(e.key==='Escape')close();}
    document.addEventListener('click',click);
    document.addEventListener('keydown',key);
    return ()=>{
      document.removeEventListener('click',click);
      document.removeEventListener('keydown',key);
    };
  },[open,close,contains]);
}

// ISO is the submitted value; the visible popup input is deliberately unnamed.
export function DatePicker({id,name,defaultValue='',popup=false,keepEmpty=false,yearsAgo=0,
  placeholder='ДД.ММ.ГГГГ',required=false,disabled=false,ariaLabel,onChange}) {
  const [fallback] = useState(()=>{
    const d=new Date();d.setHours(0,0,0,0);
    if(yearsAgo)d.setFullYear(d.getFullYear()-yearsAgo);
    return d;
  });
  const [selected,setSelected] = useState(()=>dates().parseInput(defaultValue)||(keepEmpty?null:fallback));
  const [view,setView] = useState(()=>firstMonth(selected||fallback));
  const [open,setOpen] = useState(false);
  const wrap=useRef(null), input=useRef(null), hidden=useRef(null);
  const iso=selected?dates().toISO(selected):'';
  useOutside(popup&&open,()=>setOpen(false),target=>wrap.current?.contains(target));

  function commit(date,close=true) {
    const value=date?dates().toISO(date):'';
    setSelected(date);
    if(date)setView(firstMonth(date));
    if(input.current){
      input.current.value=date?dates().fmt(date):'';
      input.current.setCustomValidity('');
    }
    if(hidden.current){
      hidden.current.value=value;
      hidden.current.dataset.isoValue=value;
      hidden.current.dispatchEvent(new Event('change',{bubbles:true}));
    }
    if(close)setOpen(false);
    onChange?.(value);
  }
  function validate(raw) {
    const parsed=dates().parseInput(raw);
    const valid=!!parsed||(!raw.trim()&&keepEmpty&&!required);
    input.current?.setCustomValidity(valid?'':'Дата в формате ДД.ММ.ГГГГ');
    return {parsed,valid};
  }
  return <div ref={wrap} className={'datepicker-wrap'+(popup?' datepicker-popup':'')}>
    {popup?<input ref={input} id={id} type="text" defaultValue={selected?dates().fmt(selected):''}
      placeholder={placeholder} inputMode="numeric" autoComplete="off" aria-label={ariaLabel}
      required={required} disabled={disabled} onFocus={()=>setOpen(true)} onClick={()=>setOpen(true)}
      onInput={e=>validate(e.currentTarget.value)}
      onBlur={e=>{const {parsed,valid}=validate(e.currentTarget.value);if(valid&&(!dates().sameDay(parsed,selected)||(!parsed&&selected)))commit(parsed,false);}}
      onKeyDown={e=>{if(e.key==='Enter'){const {parsed,valid}=validate(e.currentTarget.value);if(valid)commit(parsed);else{e.preventDefault();input.current.reportValidity();}}}}/>:
      <span className="pill neutral datepicker-value"><span className="dot"/><span className="mono">{selected?dates().fmt(selected):'Дата не указана'}</span></span>}
    <MonthGrid view={view} onView={setView} years hidden={popup&&!open}
      classes={d=>dates().sameDay(d,selected)?['selected']:[]} onPick={d=>{if(!disabled)commit(d);}}/>
    <input ref={hidden} id={popup?undefined:id} type="hidden" name={name} defaultValue={iso} disabled={disabled}/>
    {keepEmpty&&<button type="button" className="btn secondary small" disabled={!selected||disabled} onClick={()=>commit(null)}>Очистить дату</button>}
  </div>;
}

export function DateRangePicker({start,end,startId,endId}) {
  const [range,setRange]=useState(()=>{
    const today=new Date();today.setHours(0,0,0,0);
    const a=dates().parseInput(start)||today,b=dates().parseInput(end)||a;
    return {start:a<=b?a:b,end:a<=b?b:a,pickingEnd:false};
  });
  const [left,setLeft]=useState(()=>firstMonth(range.start));
  const [right,setRight]=useState(()=>dates().sameDay(firstMonth(range.start),firstMonth(range.end))?shiftMonth(firstMonth(range.start),1):firstMonth(range.end));
  const from=useRef(null), to=useRef(null);
  function pick(day){
    const next=dates().rangeClick(range.start,range.pickingEnd,day);
    setRange(next);
    from.current.value=dates().toISO(next.start);
    to.current.value=dates().toISO(next.end);
    // Existing report controller must only receive change on the second click.
    if(!next.pickingEnd)from.current.dispatchEvent(new Event('change',{bubbles:true}));
  }
  function classes(day){
    const a=dates().sameDay(day,range.start),b=dates().sameDay(day,range.end);
    return [a?'range-start':'',b?'range-end':'',!a&&!b&&day>range.start&&day<range.end?'in-range':''];
  }
  return <div className="rs-cal-pair">
    {[[left,setLeft,'С'],[right,setRight,'По']].map(([view,setView,label])=><div key={label} className="datepicker-wrap range-pair-cal">
      <div className="range-pair-label">{label}</div><MonthGrid {...{view,onView:setView,classes,onPick:pick}}/>
    </div>)}
    <input ref={from} type="text" hidden id={startId} defaultValue={dates().toISO(range.start)}/>
    <input ref={to} type="text" hidden id={endId} defaultValue={dates().toISO(range.end)}/>
  </div>;
}

export function TimePicker({id,name,defaultValue='',disabled=false}) {
  const [value,setValue]=useState(defaultValue);
  const [open,setOpen]=useState(false);
  const [position,setPosition]=useState({});
  const input=useRef(null),list=useRef(null);
  function reposition(){
    const rect=input.current?.getBoundingClientRect();
    if(rect)setPosition({left:rect.left,top:rect.bottom+6,width:rect.width});
  }
  useOutside(open,()=>setOpen(false),target=>input.current===target||list.current?.contains(target));
  useEffect(()=>{
    if(!open)return;
    reposition();
    list.current?.querySelector('.selected')?.scrollIntoView({block:'center'});
    window.addEventListener('scroll',reposition,true);
    window.addEventListener('resize',reposition);
    const backdrop=document.getElementById('modal-backdrop');
    const close=()=>setOpen(false);
    backdrop?.addEventListener('modal:closed',close);
    return ()=>{
      window.removeEventListener('scroll',reposition,true);
      window.removeEventListener('resize',reposition);
      backdrop?.removeEventListener('modal:closed',close);
    };
  },[open]);
  function pick(next){
    setValue(next);input.current.value=next;
    input.current.dispatchEvent(new Event('change',{bubbles:true}));
    setOpen(false);
  }
  return <div className="timepicker-wrap">
    <input ref={input} id={id} name={name} type="text" className="timepicker-input" autoComplete="off"
      defaultValue={value} readOnly disabled={disabled} aria-expanded={open}
      onClick={()=>{reposition();setOpen(v=>!v);}} onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();reposition();setOpen(v=>!v);}}}/>
    {open&&createPortal(<div ref={list} className="timepicker-list" data-react-timepicker="" style={position}>
      {dates().timeOptions().map(option=><div key={option} role="button" tabIndex={0}
        className={'timepicker-option'+(value===option?' selected':'')} onClick={()=>pick(option)}
        onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();pick(option);}}}>{option}</div>)}
    </div>,document.body)}
  </div>;
}
