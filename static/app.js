const responseEl = document.getElementById('response')

function show(obj){
    if(responseEl) responseEl.textContent = JSON.stringify(obj, null, 2)
}

// Helper: escape HTML for safe insertion
function escapeHtml(str){
    return String(str).replace(/[&<>"']/g, function(s){
        return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":"&#39;"}[s]
    })
}

// USERS
const createUserForm = document.getElementById('create-user-form')
if(createUserForm){
    createUserForm.addEventListener('submit', async (e)=>{
        e.preventDefault()
        const data = Object.fromEntries(new FormData(createUserForm))
        data.email = data.email.trim()
        const res = await fetch('/users', {
            method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(data)
        })
        const json = await res.json()
        show(json)
        if(document.getElementById('users-list')) fetchUsers()
    })
}

const listUsersBtn = document.getElementById('list-users')
if(listUsersBtn) listUsersBtn.addEventListener('click', ()=>fetchUsers())

async function fetchUsers(){
    const res = await fetch('/users')
    const json = await res.json()
    show(json)
    const container = document.getElementById('users-list')
    if(container){
        if(!json || json.length === 0){ container.innerHTML = '<em>No users</em>'; return }
        container.innerHTML = '<ul>' + json.map(u => `<li> 👤${u.id} — ${escapeHtml(u.name)} (${escapeHtml(u.email)})</li>`).join('') + '</ul>'
    }
}

// BOOKS
const createBookForm = document.getElementById('create-book-form')
if(createBookForm){
    createBookForm.addEventListener('submit', async (e)=>{
        e.preventDefault()
        const data = Object.fromEntries(new FormData(createBookForm))
        data.total_copies = Number(data.total_copies)
        const res = await fetch('/books', {
            method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(data)
        })
        const json = await res.json()
        show(json)
        if(document.getElementById('books-list')) fetchBooks()
    })
}

const listBooksBtn = document.getElementById('list-books')
if(listBooksBtn) listBooksBtn.addEventListener('click', ()=>fetchBooks())

async function fetchBooks(){
    const res = await fetch('/books')
    const json = await res.json()
    show(json)
    const container = document.getElementById('books-list')
    if(container){
        if(!json || json.length === 0){ container.innerHTML = '<em>No books</em>'; return }
        container.innerHTML = '<ul>' + json.map(b => `<li> 📚${b.id} — ${escapeHtml(b.title)} by ${escapeHtml(b.author)} (avail ${b.available_copies}/${b.total_copies})</li>`).join('') + '</ul>'
    }
}

// BORROW
const borrowForm = document.getElementById('borrow-form')
if(borrowForm){
    borrowForm.addEventListener('submit', async (e)=>{
        e.preventDefault()
        const data = Object.fromEntries(new FormData(borrowForm))
        const res = await fetch('/borrow?user_id=' + encodeURIComponent(data.user_id) + '&book_id=' + encodeURIComponent(data.book_id), {
            method: 'POST'
        })
        const json = await res.json()
        show(json)
        if(document.getElementById('books-list')) fetchBooks()
    })
}

// RETURN
const returnForm = document.getElementById('return-form')
if(returnForm){
    returnForm.addEventListener('submit', async (e)=>{
        e.preventDefault()
        const data = Object.fromEntries(new FormData(returnForm))
        const res = await fetch('/return?user_id=' + encodeURIComponent(data.user_id) + '&book_id=' + encodeURIComponent(data.book_id), {
            method: 'POST'
        })
        const json = await res.json()
        show(json)
        if(document.getElementById('books-list')) fetchBooks()
    })
}

// STATS
const statsBtn = document.getElementById('get-stats')
if(statsBtn) statsBtn.addEventListener('click', async ()=>{
    const res = await fetch('/stats')
    show(await res.json())
})

// Auto-fetch lists on pages that have containers
document.addEventListener('DOMContentLoaded', ()=>{
    if(document.getElementById('books-list')) fetchBooks()
    if(document.getElementById('users-list')) fetchUsers()
})
