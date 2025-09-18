// script.js
class Expense {
    constructor(description, amount, category, date) {
        this.id = Date.now().toString();
        this.description = description;
        this.amount = parseFloat(amount);
        this.category = category;
        this.date = date;
    }
}

class ExpenseManager {
    constructor() {
        this.expenses = this.loadExpenses();
    }

    loadExpenses() {
        const expensesJson = localStorage.getItem('expenses');
        return expensesJson ? JSON.parse(expensesJson) : [];
    }

    saveExpenses() {
        localStorage.setItem('expenses', JSON.stringify(this.expenses));
    }

    addExpense(expense) {
        this.expenses.push(expense);
        this.saveExpenses();
    }

    getExpenses() {
        return this.expenses;
    }

    getExpensesByCategory(category) {
        return category 
            ? this.expenses.filter(expense => expense.category === category)
            : this.expenses;
    }

    deleteExpense(id) {
        this.expenses = this.expenses.filter(expense => expense.id !== id);
        this.saveExpenses();
    }

    updateExpense(id, updatedData) {
        const index = this.expenses.findIndex(expense => expense.id === id);
        if (index !== -1) {
            this.expenses[index] = { ...this.expenses[index], ...updatedData };
            this.saveExpenses();
        }
    }
}

// UI Controller
class App {
    constructor() {
        this.expenseManager = new ExpenseManager();
        this.initElements();
        this.initEventListeners();
        this.renderExpenses();
        this.populateCategoryFilter();
    }

    initElements() {
        this.expenseForm = document.getElementById('expenseForm');
        this.descriptionInput = document.getElementById('description');
        this.amountInput = document.getElementById('amount');
        this.categoryInput = document.getElementById('category');
        this.dateInput = document.getElementById('date');
        this.expensesTableBody = document.getElementById('expensesTableBody');
        this.categoryFilter = document.getElementById('categoryFilter');
    }

    initEventListeners() {
        this.expenseForm.addEventListener('submit', (e) => this.handleAddExpense(e));
        this.categoryFilter.addEventListener('change', () => this.renderExpenses());
    }

    handleAddExpense(e) {
        e.preventDefault();
        
        const description = this.descriptionInput.value.trim();
        const amount = this.amountInput.value;
        const category = this.categoryInput.value;
        const date = this.dateInput.value;

        if (!description || !amount || !category || !date) {
            alert('Please fill in all fields');
            return;
        }

        const expense = new Expense(description, amount, category, date);
        this.expenseManager.addExpense(expense);
        this.renderExpenses();
        this.expenseForm.reset();
    }

    renderExpenses() {
        const selectedCategory = this.categoryFilter.value;
        const expenses = this.expenseManager.getExpensesByCategory(selectedCategory);
        
        this.expensesTableBody.innerHTML = expenses.map(expense => `
            <tr>
                <td>${expense.description}</td>
                <td>$${expense.amount.toFixed(2)}</td>
                <td>${expense.category}</td>
                <td>${new Date(expense.date).toLocaleDateString()}</td>
                <td class="actions">
                    <button class="edit-btn" data-id="${expense.id}">Edit</button>
                    <button class="delete-btn" data-id="${expense.id}">Delete</button>
                </td>
            </tr>
        `).join('');

        // Add event listeners to delete buttons
        document.querySelectorAll('.delete-btn').forEach(button => {
            button.addEventListener('click', (e) => {
                const id = e.target.getAttribute('data-id');
                this.expenseManager.deleteExpense(id);
                this.renderExpenses();
            });
        });
    }

    populateCategoryFilter() {
        const categories = ['Food', 'Transportation', 'Housing', 'Entertainment', 'Other'];
        this.categoryFilter.innerHTML = `
            <option value="">All Categories</option>
            ${categories.map(category => `
                <option value="${category}">${category}</option>
            `).join('')}
        `;
    }
}

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    new App();
});