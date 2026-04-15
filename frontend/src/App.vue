<template>
  <div class="app-shell">
    <header class="topbar">
      <div>
        <p class="eyebrow">Лабораторная работа №10</p>
        <h1>Плановые задачи в FastAPI-приложении</h1>
        <p class="subtitle">Vue 3 + FastAPI приложение с автоматической очисткой устаревших временных записей по расписанию.</p>
      </div>
      <nav class="nav-actions">
        <RouterLink to="/" class="nav-link">Каталог</RouterLink>
        <RouterLink to="/create" class="nav-link nav-link--primary">Добавить книгу</RouterLink>
      </nav>
    </header>

    <main class="page-container">
      <RouterView />
    </main>
  </div>
</template>
