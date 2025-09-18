// script.js

// Expense class
class Expense {
    constructor(id, amount, category, date, description='') {
        this.id = id;
        this.amount = amount;
        this.category = category;
        this.date = date;
        this.description = description;
    }
}

// Storage module
const Storage = {
    key: 'expensesData',
    saveToStorage: function(expenses) {
        localStorage.setItem(this.key, JSON.stringify(expenses));
    },
    loadFromStorage: function() {
        const data = localStorage.getItem(this.key);
        if (data) {
            try {
                const parsed = JSON.parse(data);
                // Validate data
                if (Array.isArray(parsed)) {
                    return parsed.map(item => new Expense(item.id, item.amount, item.category, item.date, item.description));
                }
            } catch(e) {
                console.error('Error parsing storage data:', e);
            }
        }
        return [];
    }
};

// ExpenseManager module
const ExpenseManager = {
    expenses: [],
    loadExpenses: function() {
        this.expenses = Storage.loadFromStorage();
    },
    addExpense: function(expense) {
        this.expenses.push(expense);
        this.saveExpenses();
    },
    updateExpense: function(id, updatedData) {
        const index = this.expenses.findIndex(e => e.id === id);
        if (index !== -1) {
            this.expenses[index] = {...this.expenses[index], ...updatedData};
            this.saveExpenses();
        }
    },
    deleteExpense: function(id) {
        this.expenses = this.expenses.filter(e => e.id !== id);
        this.saveExpenses();
    },
    getExpenses: function() {
        return this.expenses;
    },
    saveExpenses: function() {
        Storage.saveToStorage(this.expenses);
    }
};

// UIController module
const UIController = {
    init: function() {
        this.cacheDOM();
        this.bindEvents();
        ExpenseManager.loadExpenses();
        this.renderExpenses();
        this.renderSummary();
        this.hideForm();
    },
    cacheDOM: function() {
        this.addExpenseBtn = document.getElementById('addExpenseBtn');
        this.expenseFormContainer = document.getElementById('expenseFormContainer');
        this.expenseForm = document.getElementById('expenseForm');
        this.formTitle = document.getElementById('formTitle');
        this.expenseIdInput = document.getElementById('expenseId');
        this.amountInput = document.getElementById('amount');
        this.categorySelect = document.getElementById('category');
        this.dateInput = document.getElementById('date');
        this.descriptionInput = document.getElementById('description');
        this.cancelBtn = document.getElementById('cancelBtn');
        this.expenseList = document.getElementById('expenseList');
        this.totalExpensesSpan = document.getElementById('totalExpenses');
        this.categoryTotalsDiv = document.getElementById('categoryTotals');
    },
    bindEvents: function() {
        this.addExpenseBtn.addEventListener('click', () => this.showForm());
        this.cancelBtn.addEventListener('click', () => this.hideForm());
        this.expenseForm.addEventListener('submit', (e) => this.handleFormSubmit(e));
        // Delegate edit and delete buttons
        this.expenseList.addEventListener('click', (e) => {
            if (e.target.classList.contains('edit-btn')) {
                const id = e.target.dataset.id;
                this.populateFormForEdit(id);
            } else if (e.target.classList.contains('delete-btn')) {
                const id = e.target.dataset.id;
                ExpenseManager.deleteExpense(id);
                this.renderExpenses();
                this.renderSummary();
            }
        });
    },
    showForm: (isEdit=false, expense=null) => {
        this.expenseFormContainer.style.display = 'block';
        if (isEdit && expense) {
            this.formTitle.textContent = 'Edit Expense';
            this.expenseIdInput.value = expense.id;
            this.amountInput.value = expense.amount;
            this.categorySelect.value = expense.category;
            this.dateInput.value = expense.date;
            this.descriptionInput.value = expense.description;
        } else {
            this.formTitle.textContent = 'Add Expense';
            this.expenseForm.reset();
            this.expenseIdInput.value = '';
        }
    },
    hideForm: () => {
        this.expenseFormContainer.style.display = 'none';
        this.expenseForm.reset();
        this.expenseIdInput.value = '';
    },
    handleFormSubmit: function(e) {
        e.preventDefault();
        const id = this.expenseIdInput.value;
        const amount = parseFloat(this.amountInput.value);
        const category = this.categorySelect.value;
        const date = this.dateInput.value;
        const description = this.descriptionInput.value.trim();

        // Validate input
        if (isNaN(amount) || amount <= 0) {
            alert('Please enter a valid amount greater than zero.');
            return;
        }
        if (!category) {
            alert('Please select a category.');
            return;
        }
        if (!date) {
            alert('Please select a date.');
            return;
        }

        if (id) {
            // Edit existing
            ExpenseManager.updateExpense(id, {amount, category, date, description});
        } else {
            // Add new
            const newId = Date.now().toString();
            const newExpense = new Expense(newId, amount, category, date, description);
            ExpenseManager.addExpense(newExpense);
        }
        this.hideForm();
        this.renderExpenses();
        this.renderSummary();
    },
    renderExpenses: function() {
        const expenses = ExpenseManager.getExpenses();
        this.expenseList.innerHTML = '';
        if (expenses.length === 0) {
            this.expenseList.innerHTML = '<li>No expenses added yet.</li>';
            return;
        }
        expenses.forEach(exp => {
            const li = document.createElement('li');
            li.className = 'expense-item';
            li.innerHTML = `
                <div class="expense-details">
                    <strong>$${exp.amount.toFixed(2)}</strong> | ${exp.category} | ${exp.date} <br/>
                    ${exp.description}
                </div>
                <div class="expense-actions">
                    <button class="edit-btn" data-id="${exp.id}">Edit</button>
                    <button class="delete-btn" data-id="${exp.id}">Delete</button>
                </div>
            `;
            this.expenseList.appendChild(li);
        });
    },
    populateFormForEdit: function(id) {
        const expense = ExpenseManager.getExpenses().find(e => e.id === id);
        if (expense) {
            this.showForm(true, expense);
        }
    },
    renderSummary: function() {
        const expenses = ExpenseManager.getExpenses();
        let total = 0;
        const categoryTotals = {
            'Food': 0,
            'Transportation': 0,
            'Hotel': 0
        };
        expenses.forEach(e => {
            total += e.amount;
            if (categoryTotals.hasOwnProperty(e.category)) {
                categoryTotals[e.category] += e.amount;
            }
        });
        this.totalExpensesSpan.textContent = total.toFixed(2);
        // Render category totals
        this.categoryTotalsDiv.innerHTML = `
            <p>Food: $${categoryTotals['Food'].toFixed(2)}</p>
            <p>Transportation: $${categoryTotals['Transportation'].toFixed(2)}</p>
            <p>Hotel: $${categoryTotals['Hotel'].toFixed(2)}</p>
        `;
    }
};

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    UIController.init();
});