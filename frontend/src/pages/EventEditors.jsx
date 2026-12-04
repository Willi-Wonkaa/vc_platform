import React from 'react';
import { DjangoWidget, Form, FormErrors } from '../components/Form.jsx';
import { AddReference, ChipsField, Field } from './OperationalForms.jsx';

const rowStyle = { display: 'flex', gap: 12 };
const flexField = { flex: 1 };
const staffingId = 'volunteer-needed-options';
const sheetSteps = [
  '1. Загрузите XLSX на Google Диск и откройте его в Google Таблицах. Для файла Excel выберите «Файл → Сохранить как Google Таблицы».',
  '2. Нужная вкладка должна называться «Смены».',
  '3. В «Настройках доступа» выберите «Все, у кого есть ссылка → Читатель».',
  '4. Скопируйте адрес таблицы из браузера.',
  '5. Нажмите «Связать таблицу», вставьте ссылку и сохраните.',
  '6. Для отправки изменений подключите JSON-ключ через «Настроить Google» и выдайте указанному там аккаунту доступ редактора. Затем нажмите «Отправить в Google», чтобы сохранить служебные ID. Дальше используйте кнопки обмена.',
];

export function SheetHelp() {
  return <span className="fap-help" tabIndex={0} role="img"
    aria-label="Как связать таблицу. Подробная инструкция — на странице настройки таблицы."
    title={sheetSteps.join('\n')}>?</span>;
}

function OptionsList({ id, values }) {
  return <datalist id={id}>{[...new Set(values)].map(value => <option key={value} value={value} />)}</datalist>;
}

function RolePlan({ pool, needed, field }) {
  return <div className="role-plan" data-role-plan="" data-role-pool={pool} data-role-plan-needed={needed}>
    <div className="role-plan-head">Роли в смене <span className="field-hint">— необязательно: без уточнения будет 1 тим-лидер, остальные волонтёры</span></div>
    <div data-role-plan-rows="" />
    <button type="button" className="btn secondary btn-sm" data-role-plan-add="">＋ Роль</button>
    <div className="role-plan-sum" data-role-plan-sum="" />
    {field && <DjangoWidget field={field} />}
  </div>;
}

function Location({ field }) {
  return <div className="field"><label htmlFor={field.id}>{field.label}:</label>
    <div className="select-with-add"><DjangoWidget field={field} />
      <button type="button" className="btn secondary add-ref-btn" data-add-ref="location"
        data-target={field.id} aria-label="Новая локация">＋</button>
    </div><FormErrors errors={field.errors} />
  </div>;
}

function Submit({ children }) {
  return <div className="event-form-actions"><button type="submit" className="btn">{children}</button></div>;
}

export function EventGroupEditor({ csrfToken, fields, errors, dobroHelp, letterHelp, submit }) {
  return <Form csrfToken={csrfToken} encType="multipart/form-data" data-modal-form="">
    <FormErrors errors={errors} className="form-errors" />
    <Field field={fields.title} /><Field field={fields.dobro_ru_link} help={dobroHelp} />
    <Field field={fields.letter} help={letterHelp} />
    <ChipsField field={fields.managers} empty="Менеджеры не назначены" available="Доступные менеджеры" instruction="" />
    <Field field={fields.workbook} help="Позиции, смены и ответственные будут созданы из вкладки «Смены»." />
    <div className="field">
      <div className="fap-label-row"><label htmlFor={fields.google_url.id}>{fields.google_url.label}:</label><SheetHelp /></div>
      <DjangoWidget field={fields.google_url} /><FormErrors errors={fields.google_url.errors} />
      <span className="event-dash-muted">Выберите один источник: файл или ссылку. Можно добавить таблицу позже.</span>
    </div>
    <button type="submit" className="btn">{submit}</button>
  </Form>;
}

export function EventShiftEditor({ csrfToken, fields, errors, rolePool, staffing, submit }) {
  return <Form csrfToken={csrfToken} data-modal-form="" className="event-form">
    <FormErrors errors={errors} className="form-errors" />
    <Field field={fields.day} />
    <div className="field-row" style={rowStyle}>
      <Field field={fields.start_time} style={flexField} /><Field field={fields.end_time} style={flexField} />
    </div>
    <Location field={fields.location} />
    <Field field={fields.volunteer_needed} /><OptionsList id={staffingId} values={staffing} />
    <OptionsList id="role-pool-shift" values={rolePool} />
    <RolePlan pool="role-pool-shift" needed="[name=volunteer_needed]" field={fields.role_plan} />
    <Field field={fields.recruit_status} /><Submit>{submit}</Submit>
  </Form>;
}

function FunctionOptions({ label, options }) {
  return <optgroup label={label}>{options.map(([value, title, categories]) =>
    <option key={value} value={value} data-default-categories={categories}>{title}</option>)}</optgroup>;
}

function FunctionField({ choice, fields, ownFunctions, otherFunctions, rolePool, positionPools }) {
  return <div className="field">
    <label htmlFor={choice.id}>{choice.label}:</label>
    <select id={choice.id} name={choice.name} defaultValue={choice.value} data-function-pool-select=""
      data-title-input={fields.title.id} data-new-function={fields.function_name.id} data-categories-select={fields.categories.id}>
      <option value="">— выберите функцию —</option>
      {ownFunctions.length > 0 && <FunctionOptions label="Функции мероприятия" options={ownFunctions} />}
      <FunctionOptions label="Пул функций" options={otherFunctions} />
      <option value="new">＋ Новая функция</option>
    </select>
    <FormErrors errors={choice.errors} />
    <div className="field-hint">Функция — блок мероприятия со своими сменами. В каждой смене можно уточнить, сколько людей на какую роль.</div>
    <div data-new-function-field="" hidden><Field field={fields.function_name} /></div>
    <OptionsList id="role-pool-default" values={rolePool} />
    {positionPools.map(pool => <OptionsList key={pool.id} id={'position-pool-' + pool.id} values={pool.names} />)}
  </div>;
}

function ShiftListEditor({ staffing, shiftErrors, errors }) {
  return <><hr className="form-divider" /><h3 style={{ marginTop: 0 }}>Смены мероприятия</h3>
    <p className="field-hint" style={{ marginTop: -8 }}>У мероприятия должна быть хотя бы одна смена.</p>
    <FormErrors errors={errors.filter(error => error.includes('смену'))} className="form-errors" />
    <input type="hidden" name="shifts_json" data-shift-chips-json="" defaultValue="[]" />
    <div className="field"><label htmlFor="position-shift-day">Дата</label>
      <input id="position-shift-day" type="text" data-shift-day="" data-datepicker="" autoComplete="off" />
    </div>
    <div className="field-row" style={{ ...rowStyle, alignItems: 'flex-end' }}>
      <div className="field" style={flexField}><label htmlFor="position-shift-start">Время начала</label>
        <input id="position-shift-start" type="text" data-shift-start="" data-timepicker="" autoComplete="off" defaultValue="10:00" />
      </div>
      <div className="field" style={flexField}><label htmlFor="position-shift-end">Время окончания</label>
        <input id="position-shift-end" type="text" data-shift-end="" data-timepicker="" autoComplete="off" defaultValue="18:00" />
      </div>
      <div className="field" style={flexField}><label htmlFor="position-shift-needed">Нужно волонтёров</label>
        <input id="position-shift-needed" type="number" data-shift-needed="" defaultValue="1" min={1} list={staffingId} />
      </div>
      <button type="button" className="btn secondary shift-add-btn" data-shift-add="" title="Добавить смену" aria-label="Добавить смену">＋</button>
    </div>
    <RolePlan pool="role-pool-default" needed="[data-shift-needed]" /><OptionsList id={staffingId} values={staffing} />
    <div className="field-error" data-shift-error="" hidden />
    {shiftErrors.map(error => <div key={error.number} className="field-error">Смена {error.number}: {error.text}</div>)}
    <div className="field-hint" style={{ marginTop: 8 }}>Добавленные смены:</div>
    <div className="shift-chips-row" data-shift-chips-selected="" />
  </>;
}

export function PositionEditor({ csrfToken, fields, errors, function: choice, ownFunctions, otherFunctions,
  rolePool, positionPools, staffing, shiftErrors, needsShift, closing, submit }) {
  return <Form csrfToken={csrfToken} data-modal-form="" className="event-form">
    <FormErrors errors={errors} className="form-errors" /><Field field={fields.event_group} />
    <FunctionField {...{ choice, fields, ownFunctions, otherFunctions, rolePool, positionPools }} />
    <ChipsField field={fields.categories} label="Категории" available="Доступные категории" empty="Категории не выбраны"
      hint="Проставляются сами по выбранной функции — можно поменять.">
      <AddReference kind="category" field={fields.categories}>＋ Новая категория</AddReference>
    </ChipsField>
    {needsShift ? <DjangoWidget field={fields.title} /> : <Field field={fields.title} />}
    <Field field={fields.description} />
    <ChipsField field={fields.perks} label="Плюшки" available="Доступные плюшки" empty="Плюшки не выбраны">
      <AddReference kind="perk" field={fields.perks}>＋ Новая плюшка</AddReference>
    </ChipsField>
    <ChipsField field={fields.requirements} label="Требования к волонтёрам" available="Доступные требования" empty="Требований нет">
      <AddReference kind="requirement" field={fields.requirements}>＋ Новое требование</AddReference>
    </ChipsField>
    <ChipsField field={fields.team_leads} label="Тим-лидеры" available="Доступные пользователи" empty="Тим-лидеры не назначены"
      instruction="нажмите, чтобы назначить" hint={needsShift && 'Если не выбрать никого, тим-лидером назначитесь вы сами.'} />
    <ChipsField field={fields.manager} label="Ответственный менеджер" available="Доступные менеджеры" empty="Менеджер не выбран"
      instruction="нажмите, чтобы назначить" single />
    <Location field={fields.location} />
    {needsShift && <ShiftListEditor {...{ staffing, shiftErrors, errors }} />}
    <Field field={fields.chat_link} />
    {closing && <><hr className="form-divider" /><Field field={fields.people_helped} />
      <Field field={fields.internal_comment} /><Field field={fields.letter} /></>}
    <Submit>{submit}</Submit>
  </Form>;
}
