import React from 'react';
import { DjangoWidget } from '../components/Form.jsx';

function ErrorList({ errors, id, nonField = false }) {
  if (!errors.length) return null;
  return <ul id={id || undefined} className={'errorlist' + (nonField ? ' nonfield' : '')}>
    {errors.map((error, index) => <li key={index}>{error}</li>)}
  </ul>;
}

function Field({ field }) {
  const control = <>
    <DjangoWidget field={field} as={field.fieldset ? 'div' : 'span'} />
    {field.help && <span className="helptext" id={field.helpId || undefined}>{field.help}</span>}
  </>;
  const caption = field.label && (/[.?!:]$/.test(field.label) ? field.label : field.label + ':');
  return <>
    <ErrorList errors={field.errors} id={field.helpId && field.helpId.replace(/_helptext$/, '_error')} />
    {field.fieldset ? <fieldset className={field.cssClass || undefined}>
      {caption && <legend>{caption}</legend>}{control}
    </fieldset> : <p className={field.cssClass || undefined}>
      {caption && <label htmlFor={field.id || undefined}>{caption}</label>}{control}
    </p>}
  </>;
}

export function Fields({ fields, hidden, errors }) {
  return <>
    <ErrorList errors={errors} nonField />
    {fields.map(field => <Field key={field.name} field={field} />)}
    {hidden.map(field => <DjangoWidget key={field.name} field={field} />)}
  </>;
}

export function ModalForm({ csrfToken, enctype, fields, hidden, errors, button }) {
  return <form method="post" encType={enctype} data-modal-form="">
    <input type="hidden" name="csrfmiddlewaretoken" value={csrfToken} />
    <Fields {...{ fields, hidden, errors }} />
    <div className="modal-footer-actions" style={{ display: 'flex', justifyContent: 'flex-end', gap: 10, marginTop: '1rem' }}>
      <button type="submit" className="btn">{button}</button>
    </div>
  </form>;
}

export default function StandaloneForm({ title, maxWidth, ...form }) {
  return <>
    <h1>{title}</h1>
    <div className="card" style={maxWidth ? { maxWidth } : undefined}>
      <ModalForm {...form} />
    </div>
  </>;
}

export function ExcelImport({ csrfToken, action, enctype, fixedEvent, fields, hidden, errors }) {
  return <>
    <h1>Импорт заявок из Excel</h1>
    {fixedEvent && <div className="card">
      <p style={{ margin: 0 }}>Загрузка на мероприятие: <b>{fixedEvent.title}</b> — колонка «Мероприятие» в файле будет проигнорирована, все заявки пойдут именно на него.</p>
    </div>}
    <div className="card" style={{ maxWidth: 500 }}>
      <form method="post" encType={enctype} action={action}>
        <input type="hidden" name="csrfmiddlewaretoken" value={csrfToken} />
        {fixedEvent && <input type="hidden" name="event" value={fixedEvent.id} />}
        <Fields {...{ fields, hidden, errors }} />
        <button type="submit" className="btn">Загрузить и посмотреть превью</button>
      </form>
    </div>
  </>;
}
