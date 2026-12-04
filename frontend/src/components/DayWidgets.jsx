import React, { useRef, useState } from 'react';
import { ChipSelect } from './ChipSelect.jsx';

// Date and server-rendered pie charts retain their existing contracts.
export function DayPicker({ day }) {
  return <form method="get" className="day-dash-form">
    <div className="field"><label htmlFor="day-dash-day">День</label>
      <input type="text" id="day-dash-day" name="day" defaultValue={day} data-datepicker="" data-dp-popup="" autoComplete="off" />
    </div><button type="submit" className="btn">Показать</button>
  </form>;
}


export function DayBars({ chart }) {
  const [selected,setSelected]=useState(()=>chart.functions.map(fn=>String(fn.id)));
  const [tip,setTip]=useState(null);
  const box=useRef(null);
  const model=window.VCDayBars.layout(chart,selected);
  function show(event,bar,keyboard=false) {
    const bounds=box.current.getBoundingClientRect();
    const rect=event.currentTarget.getBoundingClientRect();
    const x=keyboard?rect.left+rect.width/2:event.clientX;
    const y=keyboard?rect.top:event.clientY;
    setTip({text:bar.tip,left:x-bounds.left+box.current.scrollLeft+12,top:y-bounds.top+box.current.scrollTop-10});
  }
  return <>
    <div className="field"><ChipSelect id="day-fn-select" options={chart.functions} value={selected}
      onChange={next=>{setSelected(next);setTip(null);}} label="Показывать функции" empty="Не выбрано — графики пусты" /></div>
    <div className="daybars-legend" aria-hidden="true">
      <span><i className="daybars-swatch daybars-swatch--expected" />Ожидается</span>
      <span><i className="daybars-swatch daybars-swatch--arrived" />Пришли (чек-ин)</span>
      <span><i className="daybars-swatch daybars-swatch--ate" />Поели</span>
    </div>
    <div className="daybars" ref={box}>
      {!model.groups.length?<p className="event-dash-muted">Выберите хотя бы одну функцию.</p>:
      <svg viewBox={'0 0 '+model.width+' '+model.height} width={model.width} height={model.height} role="img" aria-label="Ожидается, пришли и поели по функциям">
        <line x1={0} x2={model.width} y1={model.baseline} y2={model.baseline} className="daybars-axis"/>
        {model.groups.map(group=><g key={group.id} className="daybars-group">
          {group.bars.map(bar=><React.Fragment key={bar.key}>
            <rect x={bar.x} y={bar.y} width={bar.width} height={bar.height} rx={3} className={'daybars-bar daybars-bar--'+bar.key} tabIndex={0}
              onMouseMove={e=>show(e,bar)} onMouseLeave={()=>setTip(null)} onFocus={e=>show(e,bar,true)} onBlur={()=>setTip(null)}><title>{bar.tip}</title></rect>
            <text x={bar.x+bar.width/2} y={bar.labelY} textAnchor="middle" className="daybars-value">{bar.value}</text>
          </React.Fragment>)}
          <text x={group.center} y={model.baseline+16} textAnchor="middle" className="daybars-label">
            {group.lines.map((line,i)=><tspan key={i} x={group.center} dy={i?14:0}>{line}</tspan>)}<title>{group.label}</title>
          </text>
        </g>)}
      </svg>}
      <div className="daybars-tip" hidden={!tip} style={tip?{left:tip.left,top:tip.top}:undefined}>{tip?.text}</div>
    </div>
  </>;
}
export function PieCharts({ html }) {
  // Only server-generated pie_chart() SVG; no arbitrary response HTML.
  return <div className="pie-charts" dangerouslySetInnerHTML={{ __html: html.join('') }} />;
}

