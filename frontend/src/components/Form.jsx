import React from 'react';

// Django's native POST/redirect/validation contract is unchanged. No credential
// values are persisted in React state or sent to a different endpoint.
export function Form({ csrfToken, next, children, action, ...attributes }) {
  return (
    <form method="post" action={action || undefined} {...attributes}>
      <input type="hidden" name="csrfmiddlewaretoken" value={csrfToken} />
      {next && <input type="hidden" name="next" value={next} />}
      {children}
    </form>
  );
}

export function ConfirmedForm({ question, ...props }) {
  return <Form {...props} onSubmit={event => {
    if (question && !window.confirm(question)) event.preventDefault();
  }} />;
}

export function FormErrors({ errors = [], className = 'field-error' }) {
  return errors.length ? <div className={className} role="alert">{errors.map((error, i) => <div key={i}>{error}</div>)}</div> : null;
}

// Transitional adapter: only Django's own BoundField.as_widget() output enters
// this isolated subtree. React never renders its children; the existing date,
// phone and password initializers own them. Never use for arbitrary API HTML.
export function DjangoWidget({ field, as: Wrapper = 'div' }) {
  return <Wrapper style={{ display: 'contents' }} dangerouslySetInnerHTML={{ __html: field.widgetHtml }} />;
}

export function FormField({ field, markRequired = false, afterWidget, help }) {
  if (!field) return null;
  return (
    <div className="field">
      <label htmlFor={field.id}>{field.label}</label>
      {markRequired && field.required && <span style={{ color: 'var(--danger, #d33)' }}>*</span>}
      {afterWidget ? <div style={{ display: 'flex', gap: 8 }}><DjangoWidget field={field} />{afterWidget}</div> : <DjangoWidget field={field} />}
      {help && <div style={{ color: 'var(--text-tertiary)', fontSize: 12 }}>{help}</div>}
      <FormErrors errors={field.errors} />
    </div>
  );
}

export function SubmitButton({ children }) {
  return <button type="submit" className="btn" style={{ width: '100%', justifyContent: 'center' }}>{children}</button>;
}
