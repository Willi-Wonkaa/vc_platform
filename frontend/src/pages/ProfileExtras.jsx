import React from 'react';
import { Action } from '../components.jsx';
import { Form, FormErrors, FormField } from '../components/Form.jsx';
import { PageHeader, AppearanceIcon, PostAction } from '../components/Content.jsx';

export function CompleteProfile({ fields, errors, csrfToken, next }) {
  return <div className="card" style={{ maxWidth: 420, margin: '3rem auto' }}>
    <h2>Заполните профиль</h2>
    <p style={{ color: 'var(--text-secondary)', fontSize: '.9rem' }}>Чтобы подавать заявки на мероприятия, укажите имя. Остальные поля — по желанию.</p>
    <Form {...{csrfToken, next}}>
      <FormErrors errors={errors} className="form-errors" />
      {fields.map(field => <FormField key={field.name} field={field} />)}
      <div className="event-form-actions"><button type="submit" className="btn">Сохранить</button></div>
    </Form>
  </div>;
}

export function PeriodStatCard({ card }) {
  return <div className={'stat-card' + (card.empty ? ' stat-card--empty' : '')}>
    <div className="stat-card-head"><div className="stat-card-title">{card.title}</div><div className="stat-card-subtitle">{card.subtitle}</div></div>
    {card.empty ? <div className="stat-card-empty-note">Без активности</div> : <>
      <div className="stat-card-numbers">{card.numbers.map(number => <div key={number.label} className="stat-card-num"><span className="v">{number.value}</span><span className="l">{number.label}</span></div>)}</div>
      <div className="stat-card-extra">
        {card.favourite && <div>❤️ Любимая категория: <b>{card.favourite.name}</b> ({card.favourite.events} меро)</div>}
        {card.fastest != null && <div>⚡ Самая быстрая заявка: <b>{card.fastest} мин</b> после поста</div>}
      </div>
    </>}
  </div>;
}

export function ProfileStats({ title, profileUrl, minecraft, season, months }) {
  return <>
    <PageHeader title={title} subtitle="Итоги по периодам — можно поделиться" icon={<AppearanceIcon minecraft={minecraft} name="chart" fallback="📊" />}>
      <Action href={profileUrl} secondary>← В профиль</Action>
    </PageHeader>
    {season && <><h3 className="stats-section-title">Текущий сезон</h3><div className="stats-grid"><PeriodStatCard card={season} /></div></>}
    <h3 className="stats-section-title">По месяцам</h3><div className="stats-grid">{months.map((card, index) => <PeriodStatCard key={index} card={card} />)}</div>
  </>;
}

export function AccountLink({ knownAccount, botUsername, chosenLogin, webLoginUrl, registerUrl, dashboardUrl, verifyUrl, csrfToken }) {
  return <div className="card account-link">
    {knownAccount ? <>
      <p className="landing-kicker">Вы уже есть в нашей базе</p><h1>Войдите через Telegram-бота</h1>
      <p className="landing-lead">Этот Telegram уже привязан к профилю волонтёра — с историей мероприятий, часами и достижениями. Чтобы не заводить второй аккаунт, войдите в свой: бот узнает вас по Telegram и пришлёт ссылку для входа на сайт.</p>
      <ol className="account-link-steps">
        <li>Нажмите «Войти через бота»{botUsername && ' — откроется @' + botUsername}.</li>
        <li>Нажмите «Старт» — бот сохранит {chosenLogin ? <>логин <b>{chosenLogin}</b> и пароль, которые вы только что ввели</> : 'логин и пароль'}, и пришлёт ссылку входа.</li>
        <li>Откройте ссылку — вы на сайте в своём профиле. Дальше входите по этому логину и паролю.</li>
      </ol>
      <div className="landing-actions">{webLoginUrl && <Action href={webLoginUrl} external>Войти через бота</Action>}<Action href={registerUrl} secondary>Это не мой Telegram</Action></div>
    </> : <>
      <p className="landing-kicker">Почти готово</p><h1>Похоже, вы уже волонтёрили с нами</h1>
      <p className="landing-lead">Ваш Telegram или номер телефона уже есть в нашей базе — вместе с историей мероприятий, часами и достижениями. Подтвердите через бота, что это вы, и мы объединим профили: история появится в этом аккаунте, а входить на сайт можно будет с только что заданным логином и паролем.</p>
      <ol className="account-link-steps">
        <li>Нажмите «Подтвердить через Telegram» — откроется бот{botUsername && ' @' + botUsername}.</li>
        <li>В боте нажмите «Старт», затем «Да, это я».</li><li>Вернитесь сюда и обновите страницу — профиль уже будет объединён.</li>
      </ol>
      <div className="landing-actions"><PostAction url={verifyUrl} csrfToken={csrfToken}>Подтвердить через Telegram</PostAction><Action href={dashboardUrl} secondary>Позже</Action></div>
      <p className="landing-muted account-link-note">Ссылка в бота действует 5 минут. Подтвердить можно и позже: «Профиль → Редактировать → Подтвердить телеграм».</p>
    </>}
  </div>;
}
