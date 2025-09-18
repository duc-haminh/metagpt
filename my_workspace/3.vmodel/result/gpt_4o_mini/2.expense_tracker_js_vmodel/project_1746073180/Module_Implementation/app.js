const apiUrl = '/api';

document.getElementById('show-dashboard').addEventListener('click', loadDashboard);
document.getElementById('show-add-expense').addEventListener('click', showAddExpenseForm);
document.getElementById('show-reports').addEventListener('click', showReportsView);
document.getElementById('expense-form').addEventListener('submit', handleExpenseFormSubmit);
document.getElementById('generate-report').addEventListener('click', generateReport);

async function loadDashboard() {
    const response = await fetch(`${apiUrl}/expenses`);
    const expenses = await response.json();
    const dashboardView = document.getElementById('dashboard-view');
    dashboardView.innerHTML = `<h2>Recent Expenses</h2>${renderExpenses(expenses)}`;
    showView('dashboard-view');
}

function renderExpenses(expenses) {
    return expenses.map(expense => `
        <div>
            <p>${expense.date}: $${expense.amount} - ${expense.description}</p>
            <button onclick="editExpense(${expense.id})">Edit</button>
            <button onclick="deleteExpense(${expense.id})">Delete</button>
        </div>
    `).join('');
}

function showAddExpenseForm() {
    loadCategories();
    showView('add-edit-expense-view');
}

async function loadCategories() {
    const response = await fetch(`${apiUrl}/categories`);
    const categories = await response.json();
    const categorySelect = document.getElementById('category');
    categorySelect.innerHTML = categories.map(cat => `<option value="${cat.id}">${cat.name}</option>`).join('');
}

function showReportsView() {
    showView('report-view');
}

function showView(viewId) {
    document.querySelectorAll('.view').forEach(view => view.classList.add('hidden'));
    document.getElementById(viewId).classList.remove('hidden');
}

async function handleExpenseFormSubmit(event) {
    event.preventDefault();
    const id = document.getElementById('expense-id').value;
    const expense = {
        amount: parseFloat(document.getElementById('amount').value),
        category_id: parseInt(document.getElementById('category').value),
        date: document.getElementById('date').value,
        description: document.getElementById('description').value
    };

    if (id) {
        await fetch(`${apiUrl}/expenses/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(expense)
        });
    } else {
        await fetch(`${apiUrl}/expenses`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(expense)
        });
    }
    loadDashboard();
    showView('dashboard-view');
}

async function editExpense(id) {
    const response = await fetch(`${apiUrl}/expenses/${id}`);
    const expense = await response.json();
    document.getElementById('expense-id').value = expense.id;
    document.getElementById('amount').value = expense.amount;
    document.getElementById('category').value = expense.category_id;
    document.getElementById('date').value = expense.date;
    document.getElementById('description').value = expense.description;
    showAddExpenseForm();
}

async function deleteExpense(id) {
    await fetch(`${apiUrl}/expenses/${id}`, { method: 'DELETE' });
    loadDashboard();
}

async function generateReport() {
    const response = await fetch(`${apiUrl}/reports`);
    const reportData = await response.json();
    document.getElementById('report-results').innerHTML = renderReport(reportData);
}

function renderReport(reportData) {
    return `
        <h3>Total Expenses: $${reportData.total_expenses}</h3>
        <h4>Category Summary:</h4>
        <ul>
            ${reportData.category_summary.map(cat => `<li>Category ID ${cat.category_id}: $${cat.total_amount}</li>`).join('')}
        </ul>
    `;
}