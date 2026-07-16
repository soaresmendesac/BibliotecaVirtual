import streamlit as st
import sqlite3
from datetime import datetime

# Função para inicializar o banco de dados
def init_db():
    conn = sqlite3.connect('library.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            location TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Disponível',
            borrower TEXT,
            due_date TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Função para adicionar um novo livro
def add_book(title, author, location):
    conn = sqlite3.connect('library.db')
    c = conn.cursor()
    c.execute('INSERT INTO books (title, author, location) VALUES (?, ?, ?)', (title, author, location))
    conn.commit()
    conn.close()

# Função para obter todos os livros
def get_all_books():
    conn = sqlite3.connect('library.db')
    c = conn.cursor()
    c.execute('SELECT * FROM books')
    books = c.fetchall()
    conn.close()
    return books

# Função para atualizar o status do livro (emprestar)
def borrow_book(book_id, borrower, due_date):
    conn = sqlite3.connect('library.db')
    c = conn.cursor()
    c.execute('UPDATE books SET status = ?, borrower = ?, due_date = ? WHERE id = ?', ('Emprestado', borrower, due_date, book_id))
    conn.commit()
    conn.close()

# Função para atualizar o status do livro (devolver)
def return_book(book_id):
    conn = sqlite3.connect('library.db')
    c = conn.cursor()
    c.execute('UPDATE books SET status = ?, borrower = ?, due_date = ? WHERE id = ?', ('Disponível', None, None, book_id))
    conn.commit()
    conn.close()

# Inicializa o banco de dados ao iniciar o aplicativo
init_db()

st.set_page_config(page_title="Biblioteca Virtual", layout="wide")
st.title("📚 Biblioteca Virtual")

# Barra lateral para navegação
menu = st.sidebar.radio("Menu", ["Visualizar Acervo", "Cadastrar Novo Livro", "Controle de Empréstimos"])

if menu == "Visualizar Acervo":
    st.header("Acervo de Livros")
    search_term = st.text_input("🔍 Buscar por Título ou Autor")
    books = get_all_books()
    if search_term:
        books = [book for book in books if search_term.lower() in book[1].lower() or search_term.lower() in book[2].lower()]
    if books:
        import pandas as pd
        df = pd.DataFrame(books, columns=["ID", "Título", "Autor", "Localização", "Status", "Emprestado para", "Devolução"])
        df = df[["Título", "Autor", "Localização", "Status"]]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Nenhum livro encontrado.")

elif menu == "Cadastrar Novo Livro":
    st.header("Cadastrar Novo Livro")
    with st.form("cadastro_livro"):
        title = st.text_input("Título")
        author = st.text_input("Autor")
        location = st.text_input("Localização Física (Ex: Estante do Corredor - Prateleira 2)")
        submitted = st.form_submit_button("Salvar Livro")
        if submitted:
            if title and author and location:
                add_book(title, author, location)
                st.success(f"✅ Livro '{title}' cadastrado com sucesso!")
            else:
                st.error("Por favor, preencha todos os campos.")

elif menu == "Controle de Empréstimos":
    st.header("Controle de Empréstimos")

    st.subheader("📤 Emprestar Livro")
    available_books = [book for book in get_all_books() if book[4] == 'Disponível']
    if available_books:
        book_options = {f"{book[1]} - {book[2]}": book[0] for book in available_books}
        selected_book_label = st.selectbox("Selecione o livro para emprestar", list(book_options.keys()))
        borrower_name = st.text_input("Nome de quem pegou")
        due_date = st.date_input("Previsão de Devolução")
        if st.button("Confirmar Empréstimo"):
            if selected_book_label and borrower_name and due_date:
                book_id = book_options[selected_book_label]
                borrow_book(book_id, borrower_name, due_date.strftime('%Y-%m-%d'))
                st.success(f"✅ Livro emprestado para {borrower_name}!")
                st.rerun()
            else:
                st.error("Por favor, preencha todos os campos para o empréstimo.")
    else:
        st.info("Não há livros disponíveis para empréstimo.")

    st.divider()
    st.subheader("📥 Devolver Livro")
    borrowed_books = [book for book in get_all_books() if book[4] == 'Emprestado']
    if borrowed_books:
        for book in borrowed_books:
            col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
            with col1:
                st.write(f"**{book[1]}**")
            with col2:
                st.write(f"👤 {book[5]}")
            with col3:
                st.write(f"📅 {book[6]}")
            with col4:
                if st.button("Devolver", key=f"return_{book[0]}"):
                    return_book(book[0])
                    st.success(f"✅ Livro '{book[1]}' devolvido!")
                    st.rerun()
    else:
        st.info("Não há livros emprestados no momento.")
