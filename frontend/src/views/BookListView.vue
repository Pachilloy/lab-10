<script setup>
import { computed, onMounted, ref } from 'vue'
import { deleteBook, fetchBooks, fetchSchedulerStatus, fetchStats, runCleanupNow } from '../api'
import StatsCards from '../components/StatsCards.vue'
import BookTable from '../components/BookTable.vue'

const books = ref([])
const stats = ref({ total_books: 0, average_price: 0, temporary_books: 0 })
const schedulerStatus = ref({ running: false, cleanup_interval_seconds: 0, retention_seconds: 0, last_run: null, last_deleted_count: 0 })
const loading = ref(true)
const errorMessage = ref('')
const query = ref('')
const cleanupMessage = ref('')

const formatDate = (value) => (value ? new Date(value).toLocaleString('ru-RU') : '—')

const loadData = async () => {
  loading.value = true
  errorMessage.value = ''
  try {
    const [booksResponse, statsResponse, schedulerResponse] = await Promise.all([
      fetchBooks(),
      fetchStats(),
      fetchSchedulerStatus()
    ])
    books.value = booksResponse.data
    stats.value = statsResponse.data
    schedulerStatus.value = schedulerResponse.data
  } catch (error) {
    errorMessage.value = 'Не удалось загрузить данные с backend.'
  } finally {
    loading.value = false
  }
}

const filteredBooks = computed(() => {
  const value = query.value.trim().toLowerCase()
  if (!value) return books.value
  return books.value.filter((book) => [book.title, book.author, book.genre].some((field) => field.toLowerCase().includes(value)))
})

const handleDelete = async (id) => {
  const confirmDelete = window.confirm('Удалить выбранную книгу?')
  if (!confirmDelete) return
  try {
    await deleteBook(id)
    await loadData()
  } catch (error) {
    errorMessage.value = 'Ошибка при удалении записи.'
  }
}

const handleCleanupNow = async () => {
  cleanupMessage.value = ''
  try {
    const response = await runCleanupNow()
    cleanupMessage.value = `Плановая задача выполнена вручную. Удалено записей: ${response.data.deleted_count}.`
    await loadData()
  } catch (error) {
    errorMessage.value = 'Не удалось выполнить плановую задачу.'
  }
}

onMounted(loadData)
</script>

<template>
  <section class="stack-lg">
    <StatsCards :stats="stats" />

    <section class="card stack-md scheduler-card">
      <div class="toolbar">
        <div>
          <h2>Плановая задача</h2>
          <p class="muted">
            Новые записи с включённой автоочисткой удаляются автоматически.
            Интервал запуска: {{ schedulerStatus.cleanup_interval_seconds }} сек., срок хранения: {{ schedulerStatus.retention_seconds }} сек.
          </p>
        </div>
        <button class="button button--primary" @click="handleCleanupNow">Запустить очистку сейчас</button>
      </div>
      <div class="scheduler-grid">
        <p><strong>Статус:</strong> {{ schedulerStatus.running ? 'активен' : 'остановлен' }}</p>
        <p><strong>Последний запуск:</strong> {{ formatDate(schedulerStatus.last_run) }}</p>
        <p><strong>Удалено за последний запуск:</strong> {{ schedulerStatus.last_deleted_count }}</p>
        <p><strong>Следующий запуск:</strong> {{ formatDate(schedulerStatus.next_run) }}</p>
      </div>
      <p v-if="cleanupMessage" class="alert">{{ cleanupMessage }}</p>
    </section>

    <section class="card stack-md">
      <div class="toolbar">
        <div>
          <h2>Каталог книг</h2>
          <p class="muted">Список записей получен из FastAPI backend. Для временных записей включается автоматическая очистка.</p>
        </div>
        <input v-model="query" class="search" type="text" placeholder="Поиск по названию, автору, жанру" />
      </div>
      <p v-if="errorMessage" class="alert alert--error">{{ errorMessage }}</p>
      <p v-if="loading" class="alert">Загрузка данных...</p>
      <p v-else-if="filteredBooks.length === 0" class="alert">Записи не найдены.</p>
      <BookTable v-else :books="filteredBooks" @remove="handleDelete" />
    </section>
  </section>
</template>
