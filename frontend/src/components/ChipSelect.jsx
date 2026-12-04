import React, { useEffect, useRef, useState } from 'react';

// Local, static choices. Dynamic options and remote people remain on the
// canonical legacy adapter until their separate migration. For >40 options
// reuse the same shared picker, including its search and pagination.
export function ChipSelect({ id, options, label, empty = 'Ничего не выбрано',
  name, defaultValue, value, onChange, single = false }) {
  const items = options.map(option => ({
    value: String(option.value ?? option.id), label: option.label, closed: !!option.closed,
  }));
  const [local, setLocal] = useState(() => (defaultValue ?? []).map(String));
  const selected = value === undefined ? local : value.map(String);
  const latest = useRef(selected);
  latest.current = selected;
  const token = useRef({});
  const select = useRef(null);
  const pending = useRef(false);
  const isModal = items.length > window.SELECT_INLINE_MAX;
  const chosen = items.filter(item => selected.includes(item.value));
  const available = items.filter(item => !selected.includes(item.value));
  function change(itemValue, on) {
    const prev = latest.current;
    const next = on ? (single ? [itemValue] : [...new Set([...prev,itemValue])]) : prev.filter(v=>v!==itemValue);
    latest.current=next;
    pending.current=true;
    if (value === undefined) setLocal(next);
    onChange?.(next);
  }
  useEffect(()=>{
    if(pending.current && select.current) {
      pending.current=false;
      select.current.dispatchEvent(new CustomEvent('chips:change',{bubbles:true}));
    }
  },[selected.join('\u0000')]);
  useEffect(()=>()=>{ window.closeSelectModalFor?.(token.current); },[]);
  function open() {
    const getSelected=()=>items.filter(item=>latest.current.includes(item.value));
    window.ensureSelectModal().open({
      token:token.current, single,
      candidates:query=>items.filter(item=>!latest.current.includes(item.value)&&(!query||window.searchMatches(item.label,query))),
      onPick:item=>change(item.value,true),
      selectedItems:getSelected,
      onUnpick:v=>change(v,false),
    });
  }
  const color=item=>item.closed?'cat-chip--closed':window.chipColorClass(item.value);
  return <>
    {label && <label htmlFor={id}>{label}</label>}
    <div className={'category-chips'+(isModal?' chips--modal':'')}>
      <div className="cat-chips-row" data-chips-selected="">
        {chosen.length?chosen.map(item=><span key={item.value} className={'cat-chip '+color(item)}>
          <span className="cat-chip-label">{item.label}</span><button type="button" className="cat-chip-x" aria-label="Убрать" onClick={()=>change(item.value,false)}>×</button>
        </span>):<span className="cat-chips-empty">{empty}</span>}
      </div>
      {isModal?<button type="button" className="cat-chip cat-chip--add cat-chip--pick" onClick={open}>
        <span className="cat-chip-label">Выбрать из списка…</span><span className="cat-chip-plus">+</span>
      </button>:<div className="cat-chips-available-wrap"><div className="cat-chips-row" data-chips-available="">
        {available.map(item=><button key={item.value} type="button" className={'cat-chip cat-chip--add '+color(item)} onClick={()=>change(item.value,true)}>
          <span className="cat-chip-label">{item.label}</span><span className="cat-chip-plus">+</span>
        </button>)}
      </div></div>}
    </div>
    <select ref={select} multiple hidden id={id} name={name} value={selected} onChange={e=>{
      const next=Array.from(e.target.selectedOptions,o=>o.value);
      if(value===undefined)setLocal(next);
      onChange?.(next);
    }}>
      {items.map(item=><option key={item.value} value={item.value}>{item.label}</option>)}
    </select>
  </>;
}
