import React from 'react';
import { Action } from '../components.jsx';

const steps = [
  ['Выбери забег', 'Открытые наборы видны ниже и в боте. Заявка — на одну или несколько смен сразу.'],
  ['Приходи на смену', 'Бот напомнит накануне вечером и за 3 часа, а за 30 минут пришлёт подсказку с QR для штаба.'],
  ['Копи вклад', 'Часы считаются по отметке в штабе, а в профиле — статистика, достижения и письма.'],
];

function GuestHero({ botUrl, loginUrl, registerUrl }) {
  return (
    <section className="guest-landing">
      <div className="card landing-hero">
        <p className="landing-kicker">Беговое сообщество</p>
        <h1>Помогай на забегах — мы возьмём на себя всё остальное</h1>
        <p className="landing-lead">
          Выбирай смены на стартах и финишах, получай напоминания накануне и в день забега,
          отмечайся в штабе по личному QR. Часы, достижения и благодарственные письма копятся в профиле.
        </p>
        <div className="landing-actions">
          {botUrl && <Action href={botUrl} external>Открыть бота в Telegram</Action>}
          <Action href={loginUrl} secondary>Войти</Action>
          <Action href={registerUrl} secondary>Регистрация</Action>
        </div>
      </div>
      <div className="landing-steps">
        {steps.map(([title, copy], index) => (
          <div className="landing-step" key={title}>
            <span className="landing-step-num">{index + 1}</span>
            <h3>{title}</h3><p>{copy}</p>
          </div>
        ))}
      </div>
      <h2 className="landing-section-title">Ближайшие мероприятия</h2>
    </section>
  );
}

function EventCard({ event }) {
  return (
    <div className="card landing-event">
      <h3><a href={event.url}>{event.title}</a></h3>
      <p className="landing-muted">
        {event.firstDay && <>📆 {event.firstDay}{event.lastDay && event.lastDay !== event.firstDay && ' — ' + event.lastDay}</>}
        {event.location && ' · 📍 ' + event.location}
      </p>
      {event.description && <p>{event.description}</p>}
      <Action href={event.url} secondary>Подробнее</Action>
    </div>
  );
}

export default function PublicEvents({ landing, botUrl, loginUrl, registerUrl, events }) {
  return (
    <>
      {landing ? <GuestHero {...{ botUrl, loginUrl, registerUrl }} /> : (
        <>
          <div className="page-header"><h1>Актуальные мероприятия</h1></div>
          <p className="landing-muted">Идущие и предстоящие мероприятия бегового сообщества. Чтобы подать заявку, войдите в аккаунт.</p>
        </>
      )}
      {events.length ? events.map(event => <EventCard key={event.url} event={event} />) : (
        <div className="card landing-empty">
          <h3>Сейчас нет открытых наборов</h3>
          <p className="landing-muted">Новые забеги появляются регулярно.{botUrl && ' Подпишись на анонсы в боте — пришлём набор первым, и заявку можно будет подать прямо из сообщения.'}</p>
          {botUrl && <Action href={botUrl} secondary external>Подписаться на анонсы</Action>}
        </div>
      )}
    </>
  );
}
