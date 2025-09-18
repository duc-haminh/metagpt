// script.js

// Data Model and State Management
const state = {
    expenses: [],
    categories: []
};

// Utility functions for localStorage
function loadData() {
    const expensesData = localStorage.getItem('expenses');
    const categoriesData = localStorage.getItem('categories');
    state.expenses = expensesData ? JSON.parse(expensesData) : [];
    state.categories = categoriesData ? JSON.parse(categoriesData) : [];
}

function saveData() {
    localStorage.setItem('expenses', JSON.stringify(state.expenses));
    localStorage.setItem('categories', JSON.stringify(state.categories));
}

// Generate unique IDs
function generateId() {
    return '_' + Math.random().toString(36).substr(2, 9);
}

// Initialize default categories if none exist
function initializeDefaultCategories() {
    if (state.categories.length === 0) {
        state.categories = [
            { id: generateId(), name: 'Food', color: '#ff9999', tags: [] },
            { id: generateId(), name: 'Transport', color: '#99ccff', tags: [] },
            { id: generateId(), name: 'Utilities', color: '#ffff99', tags: [] }
        ];
        saveData();
    }
}

// UI Components

// Populate category select options
function populateCategoryOptions() {
    const select = document.getElementById('expense-category');
    select.innerHTML = '';
    state.categories.forEach(cat => {
        const option = document.createElement('option');
        option.value = cat.id;
        option.textContent = cat.name;
        select.appendChild(option);
    });
}

// Render expense list
function renderExpenseList() {
    const list = document.getElementById('expense-list');
    list.innerHTML = '';
    state.expenses.forEach(exp => {
        const li = document.createElement('li');
        const category = state.categories.find(c => c.id === exp.categoryId);
        li.innerHTML = `
            <strong>${category ? category.name : 'Uncategorized'}</strong> - $${exp.amount.toFixed(2)} on ${exp.date}
            <br/>Tags: ${exp.tags.join(', ')}
            <br/>Description: ${exp.description}
            <button data-id="${exp.id}" class="edit-btn">Edit</button>
            <button data-id="${exp.id}" class="delete-btn">Delete</button>
        `;
        list.appendChild(li);
    });
}

// Handle form submission for adding new expense
function handleExpenseFormSubmit(e) {
    e.preventDefault();
    const amount = parseFloat(document.getElementById('expense-amount').value);
    const date = document.getElementById('expense-date').value;
    const categoryId = document.getElementById('expense-category').value;
    const tagsInput = document.getElementById('expense-tags').value;
    const description = document.getElementById('expense-description').value;

    const tags = tagsInput ? tagsInput.split(',').map(t => t.trim()).filter(t => t) : [];

    const newExpense = {
        id: generateId(),
        amount,
        date,
        categoryId,
        tags,
        description
    };

    state.expenses.push(newExpense);
    saveData();
    renderExpenseList();
    document.getElementById('expense-form').reset();
}

// Handle delete expense
function handleExpenseDelete(id) {
    state.expenses = state.expenses.filter(exp => exp.id !== id);
    saveData();
    renderExpenseList();
}

// Handle edit expense (simple implementation: populate form for editing)
let editingExpenseId = null;
function handleExpenseEdit(id) {
    const expense = state.expenses.find(exp => exp.id === id);
    if (expense) {
        document.getElementById('expense-amount').value = expense.amount;
        document.getElementById('expense-date').value = expense.date;
        document.getElementById('expense-category').value = expense.categoryId;
        document.getElementById('expense-tags').value = expense.tags.join(', ');
        document.getElementById('expense-description').value = expense.description;
        editingExpenseId = id;
        // Change submit button to update
        document.querySelector('#expense-form button').textContent = 'Update Expense';
    }
}

// Handle form submission for updating expense
function handleExpenseUpdate() {
    if (editingExpenseId) {
        const amount = parseFloat(document.getElementById('expense-amount').value);
        const date = document.getElementById('expense-date').value;
        const categoryId = document.getElementById('expense-category').value;
        const tagsInput = document.getElementById('expense-tags').value;
        const description = document.getElementById('expense-description').value;
        const tags = tagsInput ? tagsInput.split(',').map(t => t.trim()).filter(t => t) : [];

        const expense = state.expenses.find(exp => exp.id === editingExpenseId);
        if (expense) {
            expense.amount = amount;
            expense.date = date;
            expense.categoryId = categoryId;
            expense.tags = tags;
            expense.description = description;
            saveData();
            renderExpenseList();
            document.getElementById('expense-form').reset();
            // Reset editing state
            editingExpenseId = null;
            document.querySelector('#expense-form button').textContent = 'Add Expense';
        }
    }
}

// Event Listeners
function setupEventListeners() {
    document.getElementById('expense-form').addEventListener('submit', (e) => {
        e.preventDefault();
        if (editingExpenseId) {
            handleExpenseUpdate();
        } else {
            handleExpenseFormSubmit(e);
        }
    });

    document.getElementById('expense-list').addEventListener('click', (e) => {
        if (e.target.classList.contains('delete-btn')) {
            const id = e.target.getAttribute('data-id');
            handleExpenseDelete(id);
        } else if (e.target.classList.contains('edit-btn')) {
            const id = e.target.getAttribute('data-id');
            handleExpenseEdit(id);
        }
    });

    // Navigation buttons (simple toggle)
    document.getElementById('nav-dashboard').addEventListener('click', () => {
        document.getElementById('dashboard-section').style.display = 'block';
        document.getElementById('expense-section').style.display = 'none';
        document.getElementById('expense-list-section').style.display = 'none';
    });
    document.getElementById('nav-expenses').addEventListener('click', () => {
        document.getElementById('dashboard-section').style.display = 'none';
        document.getElementById('expense-section').style.display = 'block';
        document.getElementById('expense-list-section').style.display = 'block';
    });
    document.getElementById('nav-categories').addEventListener('click', () => {
        alert('Category management coming soon...');
    });
}

// Initialization
function init() {
    loadData();
    initializeDefaultCategories();
    populateCategoryOptions();
    renderExpenseList();
    setupEventListeners();
}

// Run init on page load
window.onload = init;