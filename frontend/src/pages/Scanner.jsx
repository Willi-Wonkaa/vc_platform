import React from 'react';
import { PageHeader } from '../components/Content.jsx';
import { Form } from '../components/Form.jsx';

export default function Scanner({ operatorId, csrfToken, grants }) {
  return <>
    <PageHeader title="Сканер QR">
      {grants && <a href={grants.addUrl} className="btn secondary" data-modal="" data-modal-title="Доступ к сканеру">Выдать доступ</a>}
    </PageHeader>
    <div className="card qr-scanner" data-qr-scanner="" data-operator-id={operatorId}>
      <input type="hidden" name="csrfmiddlewaretoken" value={csrfToken} />
      <video data-qr-video="" playsInline muted hidden />
      <div className="qr-scanner-actions">
        <button type="button" className="btn" data-qr-start="">Включить камеру</button>
        <button type="button" className="btn secondary" data-qr-stop="" hidden>Выключить камеру</button>
        <label className="btn secondary">Выбрать фото QR<input type="file" data-qr-file="" accept="image/*" hidden /></label>
      </div>
      <p data-qr-status="" role="status">Наведите камеру на QR-код участника или выберите его фото.</p>
    </div>
    {grants && <div className="card">
      <h2>Отдельный доступ к сканеру</h2>
      {grants.rows.map(row => <div key={row.revokeUrl} className="qr-grant-row">
        <span>{row.label}</span>
        <Form csrfToken={csrfToken} action={row.revokeUrl}>
          <button className="btn secondary btn-sm" type="submit">Отозвать</button>
        </Form>
      </div>)}
      {grants.rows.length === 0 && <p>Отдельных назначений пока нет.</p>}
    </div>}
  </>;
}
