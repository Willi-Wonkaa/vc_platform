import React from 'react';
import { DjangoWidget, Form } from '../components/Form.jsx';

function FontUpload() {
  return <div className="le-font-upload" data-le-font-upload="" hidden>
    <label className="le-font-file-label">
      <span data-le-font-filename="">Выберите файл .ttf или .otf</span>
      <input type="file" accept=".ttf,.otf" data-le-font-file="" hidden />
    </label>
    <input type="text" data-le-font-name="" placeholder="Название шрифта (для списка)" style={{ marginTop: 6 }} />
    <div style={{ display: 'flex', gap: 8, marginTop: 6 }}>
      <button type="button" className="btn btn-sm" data-le-font-submit="">Загрузить</button>
      <button type="button" className="btn secondary btn-sm" data-le-font-cancel="">Отмена</button>
    </div>
    <div className="field-error" data-le-font-error="" hidden style={{ marginTop: 6 }} />
  </div>;
}

function FieldProperties() {
  return <aside className="le-props card" data-le-props="" hidden>
    <h3 style={{ marginTop: 0 }}>Свойства поля</h3>
    <div className="field"><label>Тип поля</label><div data-le-prop-type="" className="le-prop-type" /></div>
    <div className="field">
      <label htmlFor="le-font">Шрифт</label><select id="le-font" data-le-prop-font="" />
      <button type="button" className="link-btn" data-le-upload-font-toggle="" style={{ marginTop: 4 }}>＋ Загрузить свой шрифт</button>
      <FontUpload />
    </div>
    <div className="field-row" style={{ display: 'flex', gap: 12 }}>
      <div className="field" style={{ flex: 1 }}><label htmlFor="le-size">Размер, pt</label>
        <input id="le-size" type="number" min={6} max={200} step={1} data-le-prop-size="" />
      </div>
      <div className="field" style={{ flex: 1 }}><label htmlFor="le-color">Цвет</label><input id="le-color" type="color" data-le-prop-color="" /></div>
    </div>
    <div className="field"><label htmlFor="le-align">Выравнивание</label><select id="le-align" data-le-prop-align="">
      <option value="left">По левому краю</option><option value="center">По центру</option><option value="right">По правому краю</option>
    </select></div>
    <div className="field"><label data-le-sample-label="" htmlFor="le-text">Текст блока</label>
      <textarea id="le-text" rows={2} data-le-prop-sample="" placeholder="Впишите текст — увидите его в блоке" />
      <div className="field-hint" data-le-sample-hint="" />
    </div>
    <button type="button" className="btn danger btn-sm" data-le-delete-field="">Удалить поле</button>
  </aside>;
}

function BackgroundUpload({ csrfToken, uploadUrl, file, replace }) {
  return <div className="card" style={{ maxWidth: 640, marginTop: replace ? 16 : undefined }}>
    <h3>{replace ? 'Заменить PDF-фон' : 'Шаг 1. Загрузите PDF-фон'}</h3>
    {!replace && <p className="field-hint">Оформленный макет письма (как из Figma, экспорт в PDF, одна страница). Поверх него разместите поля.</p>}
    <Form csrfToken={csrfToken} action={uploadUrl} encType="multipart/form-data">
      <div className="field">{!replace && <label htmlFor={file.id}>{file.label}:</label>}<DjangoWidget field={file} /></div>
      <button type="submit" className={replace ? 'btn secondary btn-sm' : 'btn'}>{replace ? 'Загрузить новый фон' : 'Загрузить фон'}</button>
    </Form>
  </div>;
}

function Editor({ editor, children }) {
  const { background, save, preview, fontUpload, fontFile, height, fonts, fieldKeys, fields } = editor;
  return <div className="letter-editor" data-letter-editor="" data-bg-url={background} data-save-url={save}
    data-preview-url={preview} data-font-upload-url={fontUpload} data-font-file-url={fontFile} data-page-height={height}
    data-fonts={JSON.stringify(fonts)} data-field-keys={JSON.stringify(fieldKeys)} data-fields={JSON.stringify(fields)}>
    <div className="le-toolbar">
      <span className="le-toolbar-label">Добавить поле:</span>
      {Object.entries(fieldKeys).map(([key, label]) => <button type="button" key={key} className="btn secondary btn-sm" data-le-add={key}>＋ {label}</button>)}
      <span className="le-toolbar-spacer" />
      <button type="button" className="btn" data-le-save="">💾 Сохранить</button>
      <a href={preview} target="_blank" rel="noopener" className="btn secondary" data-le-preview="">👁 Превью PDF</a>
      <span className="le-save-status" data-le-status="" hidden />
    </div>
    <div className="le-workspace">
      <div className="le-stage-wrap"><div className="le-stage" data-le-stage="">
        <img className="le-bg" data-le-bg="" alt="Фон письма" /><div className="le-fields-layer" data-le-fields="" />
      </div></div>
      <FieldProperties />
    </div>
    <p className="field-hint" style={{ marginTop: 12 }}>Перетаскивайте поле мышью, тяните за угол — меняйте размер рамки (в её границах
      переносится текст). Кликните по полю, чтобы задать шрифт/размер/цвет справа. Не забудьте «Сохранить».</p>
    {children}
  </div>;
}

export default function LetterEditor({ title, backUrl, uploadUrl, csrfToken, file, editor }) {
  return <>
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
      <h1 style={{ margin: 0 }}>Редактор письма: {title}</h1><a href={backUrl} className="btn secondary">← К шаблонам</a>
    </div>
    {editor ? <>
      <Editor editor={editor}><BackgroundUpload {...{ csrfToken, uploadUrl, file }} replace /></Editor>
      <Form csrfToken={csrfToken} data-le-font-form="" hidden encType="multipart/form-data" />
    </> : <BackgroundUpload {...{ csrfToken, uploadUrl, file }} />}
  </>;
}
