import React from 'react';
import { createRoot } from 'react-dom/client';
import { flushSync } from 'react-dom';

function ModalHeader({title}) {
  return <>
    <h3 id="modal-title">{title}</h3>
    <button type="button" className="modal-close" id="modal-close" aria-label="Закрыть"
      onClick={()=>window.closeModal()}>✕</button>
  </>;
}

// The outer backdrop and body slot deliberately stay stable: QR and legacy
// partials subscribe to that exact node and have not yet migrated. React owns
// the header alone; the initial HTML is restored if mounting fails.
export function mountModalChrome() {
  const title=document.getElementById('modal-title');
  const host=title?.parentElement;
  if(!host || window.VCModalChrome) return;
  const fallback=Array.from(host.childNodes);
  let root;
  try {
    root=createRoot(host);
    const render=text=>root.render(<ModalHeader title={text}/>);
    flushSync(()=>render(title.textContent||''));
    window.modalTitle=document.getElementById('modal-title');
    window.modalClose=document.getElementById('modal-close');
    window.VCModalChrome={setTitle:render};
  } catch(error) {
    root?.unmount();
    host.replaceChildren(...fallback);
    console.error('RUNC modal header could not mount.',error);
  }
}
