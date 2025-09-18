// script.js
class Expense {
    constructor(amount, date, category, notes = '') {
        this.id = Date.now().toString();
        this.amount = parseFloat(amount);
        this.date = new Date(date).toISOString();
        this.category = category;
        this.notes = notes;
        this.tags = [];
    }
}

class ExpenseModel {
    constructor() {
        this.expenses = this.loadFromLocalStorage();
    }

    addExpense(expense) {
        this.expenses.push(expense);
        this.saveToLocalStorage();
    }

    deleteExpense(id) {
        this.expenses = this.expenses.filter(exp => exp.id !== id);
        this.saveToLocalStorage();
    }

    getRecentExpenses(limit = 5) {
        return [...this.expenses]
            .sort((a, b) => new Date(b.date) - new Date(a.date))
            .slice(0, limit);
    }

    saveToLocalStorage() {
        localStorage.setItem('expenses', JSON.stringify(this.expenses));
    }

    loadFromLocalStorage() {
        const data = localStorage.getItem('expenses');
        return data ? JSON.parse(data) : [];
    }
}

// UI Controller
const expenseModel = new ExpenseModel();
const modalOverlay = document.getElementById('modalOverlay');
const expenseForm = document.getElementById('expenseForm');

function toggleModal() {
    modalOverlay.classList.toggle('show-modal');
}

function renderExpenses() {
    const expensesList = document.getElementById('expensesList');
    expensesList.innerHTML = '';
    
    expenseModel.getRecentExpenses().forEach(expense => {
        const li = document.createElement('li');
        li.className = 'expense-item';
        li.innerHTML = `
            <div>
                <span class="category">${expense.category}</span>
                <small>${new Date(expense.date).toDateString()}</small>
            </div>
            <div class="amount">$${expense.amount.toFixed(2)}</div>
        `;
        expensesList.appendChild(li);
    });
}

// Event Listeners
document.getElementById('fab').addEventListener('click', toggleModal);
document.getElementById('btnCancel').addEventListener('click', toggleModal);

expenseForm.addEventListener('submit', e => {
    e.preventDefault();
    const newExpense = new Expense(
        document.getElementById('amount').value,
        document.getElementById('date').value,
        document.getElementById('category').value,
        document.getElementById('notes').value
    );
    
    expenseModel.addExpense(newExpense);
    toggleModal();
    expenseForm.reset();
    renderExpenses();
});

// Initial Load
renderExpenses();