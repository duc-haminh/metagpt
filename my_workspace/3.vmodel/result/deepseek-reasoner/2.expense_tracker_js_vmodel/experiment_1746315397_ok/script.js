// script.js
class StorageService {
    static KEY = 'expense-tracker-data-v1';
    static memoryFallback = null;

    static save(expenses) {
        try {
            const data = {
                expenses: expenses,
                meta: { lastUpdated: new Date().toISOString() }
            };
            localStorage.setItem(this.KEY, JSON.stringify(data));
        } catch (error) {
            this.memoryFallback = expenses;
        }
    }

    static load() {
        try {
            const data = JSON.parse(localStorage.getItem(this.KEY));
            return data?.expenses || [];
        } catch {
            return this.memoryFallback || [];
        }
    }
}

class ExpenseTracker {
    constructor() {
        this.expenses = StorageService.load();
        this.currentEditId = null;
        this.chart = this.initializeChart();
        this.initEventListeners();
        this.updateUI();
    }

    initializeChart() {
        const ctx = document.getElementById('chart').getContext('2d');
        return new Chart(ctx, {
            type: 'doughnut',
            data: { labels: [], datasets: [{ data: [], backgroundColor: [] }] },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: { duration: 400 }
            }
        });
    }

    initEventListeners() {
        document.getElementById('expenseForm').addEventListener('submit', this.handleSubmit.bind(this));
        document.getElementById('cancelEdit').addEventListener('click', this.cancelEdit.bind(this));
    }

    handleSubmit(e) {
        e.preventDefault();
        const formData = this.getFormData();
        
        if (this.validateInputs(formData)) {
            if (this.currentEditId) {
                this.updateExpense(this.currentEditId, formData);
            } else {
                this.addExpense(formData);
            }
            this.resetForm();
        }
    }

    getFormData() {
        return {
            amount: parseFloat(document.getElementById('amount').value),
            category: document.getElementById('category').value,
            date: document.getElementById('date').value,
            description: document.getElementById('description').value
        };
    }

    validateInputs({ amount, category, date }) {
        let isValid = true;
        
        if (!amount || amount <= 0) {
            this.showError('amountError', 'Amount must be positive');
            isValid = false;
        }
        
        if (!category) {
            this.showError('categoryError', 'Category is required');
            isValid = false;
        }
        
        if (!date || new Date(date) > new Date()) {
            this.showError('dateError', 'Date cannot be in future');
            isValid = false;
        }
        
        return isValid;
    }

    showError(elementId, message) {
        document.getElementById(elementId).textContent = message;
    }

    addExpense(data) {
        const expense = {
            id: crypto.randomUUID(),
            ...data,
            date: new Date(data.date).toISOString()
        };
        this.expenses = [...this.expenses, expense];
        this.persistAndUpdate();
    }

    updateExpense(id, patch) {
        this.expenses = this.expenses.map(exp => 
            exp.id === id ? { ...exp, ...patch } : exp
        );
        this.persistAndUpdate();
        this.currentEditId = null;
        document.getElementById('cancelEdit').style.display = 'none';
        document.getElementById('submitBtn').textContent = 'Add Expense';
    }

    deleteExpense(id) {
        this.expenses = this.expenses.filter(exp => exp.id !== id);
        this.persistAndUpdate();
    }

    persistAndUpdate() {
        StorageService.save(this.expenses);
        this.updateUI();
    }

    updateUI() {
        this.renderExpenseList();
        this.updateChart();
    }

    renderExpenseList() {
        const list = document.getElementById('expenseList');
        const fragment = document.createDocumentFragment();
        
        this.expenses.forEach(expense => {
            const card = document.createElement('div');
            card.className = 'expense-card';
            card.innerHTML = `
                <div data-label="Date">${new Date(expense.date).toLocaleDateString()}</div>
                <div data-label="Category">${expense.category}</div>
                <div data-label="Amount">$${expense.amount.toFixed(2)}</div>
                <div class="actions" data-label="Actions">
                    <button class="editBtn" data-id="${expense.id}">Edit</button>
                    <button class="deleteBtn" data-id="${expense.id}">Delete</button>
                </div>
            `;
            
            fragment.appendChild(card);
        });

        list.innerHTML = '';
        list.appendChild(fragment);
        
        document.querySelectorAll('.deleteBtn').forEach(btn => 
            btn.addEventListener('click', () => this.deleteExpense(btn.dataset.id))
        );
        
        document.querySelectorAll('.editBtn').forEach(btn => 
            btn.addEventListener('click', () => this.prepareEdit(btn.dataset.id))
        );
    }

    prepareEdit(id) {
        const expense = this.expenses.find(exp => exp.id === id);
        document.getElementById('amount').value = expense.amount;
        document.getElementById('category').value = expense.category;
        document.getElementById('date').value = expense.date.split('T')[0];
        document.getElementById('description').value = expense.description;
        this.currentEditId = id;
        document.getElementById('submitBtn').textContent = 'Update Expense';
        document.getElementById('cancelEdit').style.display = 'inline-block';
    }

    cancelEdit() {
        this.resetForm();
        this.currentEditId = null;
        document.getElementById('cancelEdit').style.display = 'none';
        document.getElementById('submitBtn').textContent = 'Add Expense';
    }

    resetForm() {
        document.getElementById('expenseForm').reset();
        document.querySelectorAll('.error-message').forEach(el => el.textContent = '');
    }

    updateChart() {
        const categories = ['Food', 'Transport', 'Housing'];
        const totals = categories.map(cat => 
            this.expenses.reduce((sum, exp) => exp.category === cat ? sum + exp.amount : sum, 0)
        );
        
        this.chart.data.labels = categories;
        this.chart.data.datasets[0].data = totals;
        this.chart.data.datasets[0].backgroundColor = ['#FF6384', '#36A2EB', '#FFCE56'];
        this.chart.update();
    }
}

// Initialize the app
new ExpenseTracker();